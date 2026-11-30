#!/usr/bin/env python3
"""Query tools for the CCAR-F learning vault.

Stdlib only (matplotlib is optional, used just for the chart image).

  python scripts/vault_tools.py stats [--days 14] [--no-write]
  python scripts/vault_tools.py search "stop_reason" [--limit 15]
  python scripts/vault_tools.py weak

`stats` reads Daily Logs/*.md, prints a markdown report, and (unless --no-write)
saves it to Insights/<date>-insights.md, with a chart if matplotlib is installed.
"""
import argparse
import datetime as dt
import re
import sys
from collections import defaultdict
from pathlib import Path

VAULT = Path(__file__).resolve().parent.parent
LOGS = VAULT / "Daily Logs"
INSIGHTS = VAULT / "Insights"
FIELD = re.compile(r"\[(\w+)::\s*([^\]]*)\]")
DATE_FILE = re.compile(r"^\d{4}-\d{2}-\d{2}\.md$")

# Exam weights (%) for CCAR-F.
WEIGHTS = {"D1": 27.0, "D2": 18.0, "D3": 20.0, "D4": 20.0, "D5": 15.0}
EXAM = "ccar-f"  # log lines without [exam:: ...] are treated as old CCDV-F logs and ignored


def to_int(value, default=None):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def parse_logs(since=None):
    sessions, captures = [], []
    if not LOGS.exists():
        return sessions, captures
    for f in sorted(LOGS.glob("*.md")):
        if not DATE_FILE.match(f.name):
            continue
        day = dt.date.fromisoformat(f.stem)
        if since and day < since:
            continue
        for lineno, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            fields = dict(FIELD.findall(line))
            if fields.get("exam", "ccdv-f").lower() != EXAM:
                continue
            if "minutes" in fields:
                minutes = to_int(fields["minutes"])
                if minutes is None:
                    continue
                start = fields.get("start", "")
                hour = to_int(start.split(":")[0]) if ":" in start else None
                sessions.append({
                    "date": day, "minutes": minutes, "hour": hour,
                    "kind": fields.get("kind", "study"),
                    "step": fields.get("step", "?"),
                    "domain": fields.get("domain", "?"),
                    "topic": fields.get("topic", "-"),
                    "focus": to_int(fields.get("focus")),
                    "interrupts": to_int(fields.get("interrupts"), 0),
                })
            elif "capture" in fields:
                text = FIELD.sub("", line).lstrip("- ").strip()
                captures.append({
                    "date": day, "kind": fields["capture"],
                    "domain": fields.get("domain", "?"), "step": fields.get("step", "?"),
                    "text": text, "file": f"Daily Logs/{f.name}", "line": lineno,
                })
    return sessions, captures


def bar(value, maximum, width=24):
    if maximum <= 0:
        return ""
    return "█" * max(1 if value else 0, round(width * value / maximum))


def streak(active_days, today):
    day = today if today in active_days else today - dt.timedelta(days=1)
    n = 0
    while day in active_days:
        n += 1
        day -= dt.timedelta(days=1)
    return n


def build_stats(days):
    today = dt.date.today()
    since = today - dt.timedelta(days=days - 1)
    sessions, captures = parse_logs(since)
    out, tips = [], []

    if not sessions:
        return None, ["No sessions logged in this window yet. Start a Pomodoro in the tracker."], sessions, captures

    total = sum(s["minutes"] for s in sessions)
    active = {s["date"] for s in sessions}
    rated = [s["focus"] for s in sessions if s["focus"]]
    avg_focus = sum(rated) / len(rated) if rated else None
    avg_len = total / len(sessions)
    ints = sum(s["interrupts"] for s in sessions) / len(sessions)

    out.append(f"## Summary (last {days} days)")
    out.append(f"- Focus time: **{total / 60:.1f} h** across **{len(sessions)}** sessions on **{len(active)}** days")
    out.append(f"- Average session: {avg_len:.0f} min · interruptions per session: {ints:.1f}")
    if avg_focus is not None:
        out.append(f"- Average self-rated focus: {avg_focus:.1f} / 5")
    out.append(f"- Current streak: {streak(active, today)} day(s)")

    # per day
    by_day = defaultdict(int)
    for s in sessions:
        by_day[s["date"]] += s["minutes"]
    out.append("\n## Focus minutes per day")
    peak = max(by_day.values())
    for i in range(days):
        d = since + dt.timedelta(days=i)
        out.append(f"- {d} {bar(by_day.get(d, 0), peak):<24} {by_day.get(d, 0)}")

    # domain balance vs exam weight
    by_dom = defaultdict(int)
    for s in sessions:
        by_dom[s["domain"]] += s["minutes"]
    exam_total = sum(m for d, m in by_dom.items() if d in WEIGHTS)
    out.append("\n## Domain balance vs exam weight")
    out.append("| Domain | Minutes | Your share | Exam weight | Gap |")
    out.append("|---|---:|---:|---:|---:|")
    for dom, w in sorted(WEIGHTS.items(), key=lambda kv: -kv[1]):
        m = by_dom.get(dom, 0)
        share = 100 * m / exam_total if exam_total else 0
        out.append(f"| {dom} | {m} | {share:.0f}% | {w:.0f}% | {share - w:+.0f} |")
        if w >= 10 and share < w * 0.5:
            tips.append(f"{dom} is {w:.0f}% of the exam but only {share:.0f}% of your focus time. Shift sessions there.")
        if w < 10 and share > w * 2 + 5:
            tips.append(f"{dom} is only {w:.0f}% of the exam but takes {share:.0f}% of your time. Timebox it.")
    for dom in by_dom:
        if dom not in WEIGHTS:
            out.append(f"| {dom} | {by_dom[dom]} | - | - | - |")

    # study vs build
    kinds = defaultdict(int)
    for s in sessions:
        kinds[s["kind"]] += s["minutes"]
    out.append("\n## Study vs build")
    for k, m in kinds.items():
        out.append(f"- {k}: {m / 60:.1f} h ({100 * m / total:.0f}%)")
    if kinds.get("build", 0) == 0 and total >= 120:
        tips.append("You've logged no build sessions. Applying each step in the app helps retention.")

    # time of day
    buckets = {"morning (<12)": [], "afternoon (12-17)": [], "evening (18+)": []}
    for s in sessions:
        if s["focus"] and s["hour"] is not None:
            key = "morning (<12)" if s["hour"] < 12 else "afternoon (12-17)" if s["hour"] < 18 else "evening (18+)"
            buckets[key].append(s["focus"])
    scored = {k: sum(v) / len(v) for k, v in buckets.items() if len(v) >= 2}
    if scored:
        out.append("\n## Focus by time of day (avg rating)")
        for k, v in scored.items():
            out.append(f"- {k}: {v:.1f} ({len(buckets[k])} sessions)")
        best = max(scored, key=scored.get)
        tips.append(f"Your best focus is {best}. Put the hardest domain there.")

    # topics
    by_topic = defaultdict(int)
    for s in sessions:
        if s["topic"] not in ("-", ""):
            by_topic[s["topic"]] += s["minutes"]
    if by_topic:
        out.append("\n## Top topics")
        for t, m in sorted(by_topic.items(), key=lambda kv: -kv[1])[:8]:
            out.append(f"- {t}: {m} min")

    # habits
    if avg_focus is not None and avg_focus < 3.5:
        tips.append(f"Average focus is {avg_focus:.1f}/5. Try shorter blocks (20 min) or remove the top distraction.")
    if ints > 1:
        tips.append(f"{ints:.1f} interruptions per session. Silence notifications and batch messages for breaks.")
    if avg_len < 15:
        tips.append("Sessions are short on average. Protect full-length focus blocks.")
    if today not in active:
        tips.append("No session logged today yet. One Pomodoro keeps the streak alive.")
    open_weak = [c for c in captures if c["kind"] == "weak"]
    if open_weak:
        tips.append(f"{len(open_weak)} weak spot(s) captured. Review them before your next mock exam (run: weak).")

    return out, tips, sessions, captures


def save_chart(sessions, days, path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        return False
    today = dt.date.today()
    since = today - dt.timedelta(days=days - 1)
    day_list = [since + dt.timedelta(days=i) for i in range(days)]
    per_day = defaultdict(int)
    per_dom = defaultdict(int)
    for s in sessions:
        per_day[s["date"]] += s["minutes"]
        if s["domain"] in WEIGHTS:
            per_dom[s["domain"]] += s["minutes"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6))
    a1.bar([d.strftime("%m-%d") for d in day_list], [per_day.get(d, 0) for d in day_list], color="#a78bfa")
    a1.set_title("Focus minutes per day")
    a1.tick_params(axis="x", rotation=60, labelsize=7)
    doms = list(WEIGHTS)
    tot = sum(per_dom.values()) or 1
    x = range(len(doms))
    a2.bar([i - 0.2 for i in x], [100 * per_dom.get(d, 0) / tot for d in doms], 0.4, label="your share", color="#5eead4")
    a2.bar([i + 0.2 for i in x], [WEIGHTS[d] for d in doms], 0.4, label="exam weight", color="#fbbf24")
    a2.set_xticks(list(x))
    a2.set_xticklabels(doms, fontsize=8)
    a2.set_title("Domain share vs exam weight (%)")
    a2.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return True


def cmd_stats(args):
    out, tips, sessions, _ = build_stats(args.days)
    if out is None:
        print("\n".join(tips))
        return
    today = dt.date.today().isoformat()
    chart_name = f"{today}-focus.png"
    chart_ok = False
    if not args.no_write:
        INSIGHTS.mkdir(exist_ok=True)
        chart_ok = save_chart(sessions, args.days, INSIGHTS / chart_name)
    body = ["# Learning insights — " + today, ""]
    if chart_ok:
        body += [f"![[{chart_name}]]", ""]
    body += out
    body += ["", "## Suggested adjustments"] + [f"- {t}" for t in tips]
    text = "\n".join(body) + "\n"
    print(text)
    if not args.no_write:
        front = f"---\ntype: insights\ndate: {today}\nwindow_days: {args.days}\ntags: [ccarf, insights]\n---\n"
        (INSIGHTS / f"{today}-insights.md").write_text(front + text, encoding="utf-8")
        print(f"(saved to Insights/{today}-insights.md)", file=sys.stderr)


def cmd_search(args):
    terms = [t.lower() for t in args.query]
    hits = []
    for f in VAULT.rglob("*.md"):
        rel = f.relative_to(VAULT)
        if rel.parts[0] in ("_templates", "scripts", "Insights") or "_sources" in rel.parts:
            continue
        for lineno, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            low = line.lower()
            score = sum(1 for t in terms if t in low)
            if score:
                hits.append((score, str(rel), lineno, line.strip()))
    full = [h for h in hits if h[0] == len(terms)]
    chosen = full or hits
    chosen.sort(key=lambda h: (-h[0], h[1], h[2]))
    if not chosen:
        print("No matches.")
        return
    for _, rel, lineno, text in chosen[: args.limit]:
        print(f"{rel}:{lineno}: {text[:220]}")


def cmd_weak(_args):
    _, captures = parse_logs()
    weak = [c for c in captures if c["kind"] == "weak"]
    misses = VAULT / "Notes" / "Quiz Misses.md"  # appended by the study agent
    if misses.exists():
        for lineno, line in enumerate(misses.read_text(encoding="utf-8").splitlines(), 1):
            fields = dict(FIELD.findall(line))
            if fields.get("capture") == "weak":
                try:
                    day = dt.date.fromisoformat(fields.get("date", ""))
                except ValueError:
                    day = dt.date.min
                weak.append({"date": day, "step": fields.get("step", "?"), "domain": fields.get("domain", "?"),
                             "text": FIELD.sub("", line).lstrip("- ").strip(), "file": "Notes/Quiz Misses.md", "line": lineno})
    if not weak:
        print("No weak spots captured yet.")
        return
    for c in sorted(weak, key=lambda c: c["date"]):
        print(f"{c['date']} · step {c['step']} · {c['domain']}: {c['text']}  ({c['file']}:{c['line']})")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stats")
    s.add_argument("--days", type=int, default=14)
    s.add_argument("--no-write", action="store_true")
    s.set_defaults(fn=cmd_stats)
    q = sub.add_parser("search")
    q.add_argument("query", nargs="+")
    q.add_argument("--limit", type=int, default=15)
    q.set_defaults(fn=cmd_search)
    w = sub.add_parser("weak")
    w.set_defaults(fn=cmd_weak)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
