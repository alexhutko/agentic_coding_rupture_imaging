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
    assert c.usage(tmp_path / "none", project) is None


def test_limits_are_recorded_and_summed(tmp_path):
    path = tmp_path / "limits.tsv"
    text = json.dumps(dict(rate_limits=dict(five_hour=dict(used_percentage=85.2, resets_at=1),
                                            seven_day=dict(used_percentage=40, resets_at=2))))
    assert c.record(text, path) == "Claude limits used: 5-hour 85% · week 40%"
    assert c.record("{}", path) == ""
    path.write_text("time\tlimit\tused_percent\tresets_at\n"
                    "0\tfive_hour\t70\t\n600\tfive_hour\t85\t\n1200\tfive_hour\t90\t\n"
                    "9000\tfive_hour\t95\t\n9600\tfive_hour\t5\t\n")
    used = c.limit_summary(path)["five_hour"]
    # 600–1200 s and 9000–9600 s. The long silence between them is not counted.
    assert abs(used["above_h"] * 3600 - 1200) < 1e-6
    assert used["highest"] == 95 and used["latest"] == 5
