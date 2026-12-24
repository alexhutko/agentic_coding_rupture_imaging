"""Claude's hours and cost count each reply once and leave out other projects."""

import json

from resource_monitoring import claude_usage as c


def entry(kind, at, folder, **more):
    return json.dumps(dict(type=kind, timestamp=f"2026-12-09T00:{at}Z", cwd=str(folder), **more)) + "\n"


def reply(at, folder, name, out, **more):
    use = dict(input_tokens=1000, output_tokens=out, cache_read_input_tokens=1_000_000,
               cache_creation_input_tokens=30_000, cache_creation=dict(ephemeral_1h_input_tokens=10_000))
    message = dict(id=name, model="claude-opus-5-5", usage=use, content=[dict(type="tool_use", name="Bash")])
    return entry("assistant", at, folder, message=message, effort="high", **more)


def test_replies_count_once_and_only_for_this_project(tmp_path):
    project, other = tmp_path / "project", tmp_path / "other"
    project.mkdir(), other.mkdir()
    logs = tmp_path / "logs/a"
    logs.mkdir(parents=True)
    (logs / "s.jsonl").write_text(
        entry("user", "00:00", project)
        + reply("00:30", project, "m1", 100, thinkingDurationMs=12_000)
        + reply("01:00", project, "m1", 10_000)  # the same reply, logged in two parts
        + entry("user", "09:00", project)  # an eight-minute command ran in between
        + reply("09:30", project, "m2", 0)
        + entry("user", "10:00", other) + reply("11:00", other, "m3", 10_000)
        + '{"type": "assistant", "unfin')
    total = c.usage(tmp_path / "logs", project)
    group = total["groups"]["claude-opus-5-5", "high"]
    assert group["replies"] == 2 and total["commands"] == 3
    assert abs(group["active_h"] * 3600 - 90) < 1e-6
    assert abs(group["thinking_h"] * 3600 - 12) < 1e-6
    each = (4 * 1000 + 0.2 * 1e6 + 5 * 20_000 + 8 * 10_000) / 1e6
    assert abs(total["dollars"] - (2 * each + 20 * 10_000 / 1e6)) < 1e-9
    # Every model that worked on this project has a price. Another model is counted as left out.
    assert c.price("claude-opus-5-6", dict(output_tokens=1_000_000)) == 20.0
    assert c.price("claude-unknown", dict(output_tokens=1_000_000)) is None
    assert c.usage(tmp_path / "none", project) is None


def test_limits_are_recorded_and_summed_by_effort(tmp_path):
    path = tmp_path / "limits.tsv"
    session = dict(model=dict(id="claude-opus-5-5"), effort=dict(level="high"), cwd=str(tmp_path),
                   rate_limits=dict(five_hour=dict(used_percentage=85.2, resets_at=1),
                                    seven_day=dict(used_percentage=40, resets_at=2)))
    assert c.record(json.dumps(session), path, tmp_path) == "Claude limits used: 5-hour 85% · week 40%"
    assert path.read_text().splitlines()[1].endswith("\t1\tclaude-opus-5-5\thigh\t1")
    assert c.record("{}", path) == ""
    rows = [(0, 70, "opus-5-5", "high", 1), (600, 85, "opus-5-5", "high", 1), (1200, 90, "opus-5-5", "xhigh", 1),
            (1500, 91, "haiku-5-5", "high", 1), (1600, 91, "opus-5-5", "high", 0), (1700, 92, "opus-5-5", "high", 1),
            (9000, 95, "opus-5-5", "high", 1), (9600, 5, "opus-5-5", "high", 1)]
    path.write_text("time\tlimit\tused_percent\tresets_at\tmodel\teffort\tthis_project\n" + "".join(
        f"{t}\tfive_hour\t{u}\t\tclaude-{m}\t{e}\t{here}\n" for t, u, m, e, here in rows))
    used = c.limit_summary(path)["five_hour"]
    # high: 600-1200 and 9000-9600 s. xhigh: 1200-1500 s. The silence from 1700 to
    # 9000 s, the other model and the other project are not counted.
    assert {k: round(v * 3600) for k, v in used["above"].items()} == {"high": 1200, "xhigh": 300}
    assert used["highest"] == 95 and used["latest"] == 5
    # A newer reading from a session in another folder is not used: on 17 December one said 64% for
    # the week while this project's sessions said 88%.
    with path.open("a") as stream:
        stream.write("9900\tfive_hour\t7\t\tclaude-opus-5-5\thigh\t0\n")
    used = c.limit_summary(path)["five_hour"]
    assert used["latest"] == 5 and used["read"] == 9600 and used["highest"] == 95


def test_top_lines_give_reasoning_levels(tmp_path):
    logs = tmp_path / "logs/a"
    logs.mkdir(parents=True)
    (logs / "s.jsonl").write_text(entry("user", "00:00", c.PROJECT) + reply("36:00", c.PROJECT, "m", 1))
    top = c.top_lines(tmp_path / "logs", tmp_path / "none.tsv")
    assert top[1] == "Claude time, est.      high 0.60 h"
    assert top[2] == "Claude current limits: not recorded yet"
    assert top[3] == "Opus 5.5, time above 80% of 5-hour limit: not recorded yet"
    assert top[4] == "Opus 5.5, time above 50% of weekly limit: not recorded yet"
    readings = tmp_path / "limits.tsv"
    readings.write_text("time\tlimit\tused_percent\tresets_at\tmodel\teffort\tthis_project\n"
                        "0\tfive_hour\t29.6\t\tclaude-opus-5-5\thigh\t1\n60\tseven_day\t25\t\tclaude-opus-5-5\thigh\t1\n")
    top = c.top_lines(tmp_path / "logs", readings)
    assert top[2].startswith("Claude current limits: 5-hour 30% | weekly 25% | read 1970-01-01 00:01 UTC (")


def test_install_keeps_other_settings(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"theme": "dark"}')
    assert c.install(path).startswith("Added")
    settings = json.loads(path.read_text())
    assert settings["theme"] == "dark" and settings["statusLine"]["command"].endswith("claude_usage.py")
    assert (tmp_path / "settings.json.before-claude-usage").read_text() == '{"theme": "dark"}'
    assert c.install(path).startswith("Already")
    path.write_text('{"statusLine": {"type": "command", "command": "mine"}}')
    assert c.install(path).endswith("Nothing changed.") and "mine" in path.read_text()
