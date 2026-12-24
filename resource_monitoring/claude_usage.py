"""Measure what Claude Code did on this project, for the Status pages.

Claude Code keeps a log of every session on this computer. From those logs this
module adds up, for this project only:
  active time    from each request to the end of Claude's reply. Time spent
                 running commands or waiting for the investigator is left out.
  thinking time  the part of it that Claude spent thinking before answering
  tokens, and what they would cost at Anthropic's published API prices
Message text is never copied.

The shares of the 5-hour and weekly limits are not in those logs. Claude Code
gives them only to a "status line" program while a session is open. To record
them, run this once (it also shows them at the bottom of the terminal):

  python3 resource_monitoring/claude_usage.py --install

It adds one setting to ~/.claude/settings.json and keeps a copy of the old file:

  "statusLine": {"type": "command", "command": "python3 PATH/claude_usage.py"}

Readings start then; earlier use cannot be recovered. Claude Code runs the
program after each reply, so the hours count working time, not nights with an
open window. The limits belong to the whole Claude account: the percentages
include work on other projects, but the hours are only this project's.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import csv
import json
from pathlib import Path
import shlex
import shutil
import sys
import time
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
PROJECT = REPO.parent
LOGS = Path.home() / ".claude/projects"
READINGS = PROJECT / ".status/claude-limits.tsv"
WORK = Path(__file__).with_name("claude_work.tsv")
# US dollars per million tokens: input, output, cache read, cache write for
# 5 minutes and for 1 hour. Fast mode costs twice as much.
# Source: platform.claude.com/docs/en/about-claude/pricing, read on December 24, 2026.
PRICES = {"claude-opus-5-5": (4.0, 20.0, 0.20, 5.0, 8.0),
          "claude-opus-5-6": (4.0, 20.0, 0.20, 5.0, 8.0)}
MAIN_MODELS = tuple(PRICES)  # the models that did the work of this project
HIGH = {"five_hour": 80.0, "seven_day": 50.0}
GAP = 900.0  # a longer silence between two readings is not counted


def seconds(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()


def in_project(folder, project=PROJECT):
    try:
        return Path(folder).resolve().is_relative_to(project)
    except (OSError, TypeError, ValueError):
        return False


def price(model, use):
    """API list price of one reply in dollars, or None for a model without a price here."""
    if model not in PRICES:
        return None
    plain, out, read, five, hour = PRICES[model]
    stored = use.get("cache_creation") or {}
    hour_tokens = stored.get("ephemeral_1h_input_tokens", 0)
    five_tokens = use.get("cache_creation_input_tokens", 0) - hour_tokens
    total = (plain * use.get("input_tokens", 0) + out * use.get("output_tokens", 0)
             + read * use.get("cache_read_input_tokens", 0) + five * five_tokens + hour * hour_tokens)
    return total * (2 if use.get("speed") == "fast" else 1) / 1e6


def usage(logs=LOGS, project=PROJECT):
    """Totals by model and effort, or None when there is no Claude Code log."""
    replies, thinking, commands = {}, Counter(), 0
    for path in sorted(Path(logs).glob("*/**/*.jsonl")):
        asked = None
        with path.open(errors="replace") as stream:
            for line in stream:
                if '"assistant"' not in line and '"user"' not in line:
                    continue
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue  # the last line may still be being written
                stamp = entry.get("timestamp")
                if not stamp or not in_project(entry.get("cwd"), project):
                    continue
                if entry.get("type") == "user":
                    asked = seconds(stamp)
                elif entry.get("type") == "assistant" and "usage" in entry.get("message", {}):
                    message = entry["message"]
                    # One reply is logged in several parts that repeat its usage.
                    part = replies.setdefault(message["id"], dict(
                        start=asked or seconds(stamp), end=0.0, model=message.get("model", ""),
                        effort=entry.get("effort") or "not recorded"))
                    part["end"] = max(part["end"], seconds(stamp))
                    part["use"] = message["usage"]
                    thinking[message["id"]] += (entry.get("thinkingDurationMs") or 0) / 1000
                    commands += sum(b.get("type") == "tool_use" and b.get("name") == "Bash"
                                    for b in message.get("content", []) if isinstance(b, dict))
    replies = {k: r for k, r in replies.items() if r["model"].startswith("claude")}
    if not replies:
        return None
    groups = defaultdict(lambda: dict(active_h=0.0, thinking_h=0.0, dollars=0.0, replies=0, unpriced=0))
    tokens = Counter()                  # input, output, cache read, cache write, all replies
    for key, r in replies.items():
        g = groups[r["model"], r["effort"]]
        g["active_h"] += max(0.0, r["end"] - r["start"]) / 3600
        g["thinking_h"] += thinking[key] / 3600
        g["replies"] += 1
        cost = price(r["model"], r["use"])
        g["unpriced"] += cost is None
        g["dollars"] += cost or 0.0
        u = r["use"]
        tokens["input"] += u.get("input_tokens", 0)
        tokens["output"] += u.get("output_tokens", 0)
        tokens["cache read"] += u.get("cache_read_input_tokens", 0)
        tokens["cache write"] += u.get("cache_creation_input_tokens", 0)
    return dict(groups=dict(groups), commands=commands,
                first=min(r["start"] for r in replies.values()),
                last=max(r["end"] for r in replies.values()),
                dollars=sum(g["dollars"] for g in groups.values()), tokens=dict(tokens))


def label(model):
    """claude-opus-5-5 -> Opus 5.5"""
    name, _, version = model.removeprefix("claude-").partition("-")
    return f"{name.capitalize()} {'.'.join(version.split('-')[:2])}".strip()


def local_time(t):
    """Local time of this computer. The timer that refreshes the Status runs with its clock set to UTC."""
    with open("/etc/localtime", "rb") as zone:
        return datetime.fromtimestamp(t, ZoneInfo.from_file(zone))


def limit_summary(path=READINGS, models=MAIN_MODELS):
    """For each limit: latest and highest reading, and the hours of the main models above the mark, by effort."""
    if not Path(path).is_file():
        return None
    with Path(path).open() as stream:
        rows = [r for r in csv.DictReader(stream, delimiter="\t") if r["this_project"] == "1"]
    result = {}
    for name, mark in HIGH.items():
        mine = [(float(r["time"]), float(r["used_percent"]), r["model"], r["effort"])
                for r in rows if r["limit"] == name]
        if not mine:
            continue
        # Only this project's sessions are used. A session in another folder reported 64% for the week on
        # 17 December while this project's sessions reported 88% at the same minute.
        newest = mine[-1][:2]
        above = Counter()
        for a, b in zip(mine, mine[1:]):
            if a[2] in models and a[1] > mark and b[0] - a[0] <= GAP:
                above[a[3]] += (b[0] - a[0]) / 3600
        result[name] = dict(latest=newest[1], highest=max(m[1] for m in mine), since=mine[0][0],
                            read=newest[0], above_h=sum(above.values()), above=dict(above), mark=mark)
    return result or None


def top_lines(logs=LOGS, readings=READINGS):
    """Cost, hours by reasoning level, and hours near the limits, for the top of the Status page."""
    total = usage(logs)
    if not total:
        return []

    def day(t):
        return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d")

    groups = sorted(total["groups"].items(), key=lambda x: -x[1]["active_h"])
    used = sorted({model for (model, _), _ in groups})
    main = " and ".join(label(m) for m in used if m in MAIN_MODELS) or label(used[0])
    # Name the model beside its hours as soon as there is more than one.
    parts = [f"{effort}{'' if len(used) == 1 else ' (' + label(model) + ')'} {g['active_h']:.2f} h"
             for (model, effort), g in groups]
    unpriced = sum(g["unpriced"] for _, g in groups)
    out = [f"Claude, at API prices  ${total['dollars']:.2f} cumulative for {sum(total['tokens'].values()) / 1e6:.1f} M tokens | since {day(total['first'])} | {main}"
           + (f" | {unpriced:,} replies without a known price are left out" if unpriced else ""),
           "Claude time, est.      " + " | ".join(parts)]
    limits = limit_summary(readings) or {}
    now = [f"{words} {limits[name]['latest']:.0f}%" for name, words in (("five_hour", "5-hour"), ("seven_day", "weekly"))
           if name in limits]
    if now:
        read = datetime.fromtimestamp(max(v["read"] for v in limits.values()), timezone.utc)
        now.append(f"read {read:%Y-%m-%d %H:%M UTC} ({local_time(read.timestamp()):%H:%M %Z})")
    out.append("Claude current limits: " +(" | ".join(now) or "not recorded yet"))
    for name, words in (("five_hour", "80% of 5-hour limit"), ("seven_day", "50% of weekly limit")):
        start = f"{main}, time above {words}"
        if name in limits:
            v = limits[name]
            levels = " | ".join(f"{e} {h:.2f} h" for e, h in sorted(v["above"].items())) or "0.00 h"
            out.append(f"{start}: {levels} | recorded since {day(v['since'])}")
        else:
            out.append(f"{start}: not recorded yet")
    return out


def lines(logs=LOGS, readings=READINGS, work=WORK):
    """Text of the Claude section."""
    total = usage(logs)
    if not total:
        return []

    def day(t, form="%Y-%m-%d %H:%M UTC"):
        return datetime.fromtimestamp(t, timezone.utc).strftime(form)

    groups = total["groups"]
    active = sum(g["active_h"] for g in groups.values())
    think = sum(g["thinking_h"] for g in groups.values())
    out = [
        "WORK BY CLAUDE (Claude Code, Anthropic)",
        "",
        f"Period                 {day(total['first'])} to {day(total['last'])}",
        f"Active time            {active:.2f} h, of which {think:.2f} h thinking (running commands not included)",
        f"Cost at API prices     ${total['dollars']:.2f} for {sum(total['tokens'].values()) / 1e6:.1f} million tokens (" + ", ".join(f"{k} {v / 1e6:.2f} M" for k, v in total['tokens'].items()) + "), at published prices",
    ]
    out.append(f"Commands run           {total['commands']:,}")
    limits = limit_summary(readings)
    names = {"five_hour": "5-hour limit ", "seven_day": "Weekly limit "}
    if limits:
        for key, v in limits.items():
            out.append(f"{names[key]:<23}{v['latest']:.0f}% used now | highest {v['highest']:.0f}% | "
                       f"{v['above_h']:.1f} h above {v['mark']:.0f}% since {day(v['since'], '%Y-%m-%d')}")
    else:
        out.append("5-hour, weekly limits  Not recorded: Claude Code does not log these percentages")
    out += ["", "Model and effort      Active hours  Thinking hours  Cost at API prices  Replies"]
    for (model, effort), g in sorted(groups.items(), key=lambda x: -x[1]["active_h"]):
        cost = "no price" if g["unpriced"] == g["replies"] else f"${g['dollars']:.2f}"
        out.append(f"{model.removeprefix('claude-') + ' / ' + effort:<22}{g['active_h']:>12.2f}"
                   f"{g['thinking_h']:>16.2f}{cost:>20}{g['replies']:>9,}")
    if Path(work).is_file():
        out += ["", "What Claude did (newest first)"]
        with Path(work).open() as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        # The file keeps the order in which the work was done; the page shows the newest first.
        for r in reversed(rows):
            out.append(f"{r['date']:<12}{r['work']}")
    return out


def record(text, path=READINGS, project=PROJECT):
    """Status-line program: save the limits Claude Code reports and print them."""
    session = json.loads(text)
    limits = session.get("rate_limits") or {}
    model = (session.get("model") or {}).get("id", "")
    effort = (session.get("effort") or {}).get("level", "not recorded")
    folder = (session.get("workspace") or {}).get("project_dir") or session.get("cwd")
    here = int(in_project(folder, project))
    now, rows, shown = time.time(), [], []
    for name, title in (("five_hour", "5-hour"), ("seven_day", "week")):
        used = (limits.get(name) or {}).get("used_percentage")
        if used is not None:
            rows.append(f"{now:.0f}\t{name}\t{used:g}\t{limits[name].get('resets_at') or ''}\t{model}\t{effort}\t{here}\n")
            shown.append(f"{title} {used:.0f}%")
    last = path.stat().st_mtime if path.is_file() else 0
    if rows and now - last >= 60:
        new = not path.is_file()
        with path.open("a") as stream:
            stream.write(("time\tlimit\tused_percent\tresets_at\tmodel\teffort\tthis_project\n" if new else "") + "".join(rows))
        path.chmod(0o600)
    return "Claude limits used: " + " · ".join(shown) if shown else ""


def install(path=Path.home() / ".claude/settings.json"):
    """Add the status-line setting. Keep every other setting and a copy of the old file."""
    path = Path(path)
    old = path.read_text() if path.is_file() else "{}"
    settings = json.loads(old)
    entry = {"type": "command", "command": f"python3 {shlex.quote(str(Path(__file__).resolve()))}"}
    if settings.get("statusLine") == entry:
        return "Already installed. Nothing changed."
    if "statusLine" in settings:
        return f"{path} already has another status line. Nothing changed."
    path.parent.mkdir(exist_ok=True)
    if path.is_file():
        shutil.copy2(path, path.with_name(path.name + ".before-claude-usage"))
    settings["statusLine"] = entry
    path.write_text(json.dumps(settings, indent=2) + "\n")
    return f"Added the status line to {path}. To undo, remove the \"statusLine\" entry."


if __name__ == "__main__":
    print(install() if sys.argv[1:] == ["--install"] else record(sys.stdin.read()))
