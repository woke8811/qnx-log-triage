#!/usr/bin/env python3
"""Host tool for QNX 8.0 developers: triage slog2info-style logs.

Parses timestamped severity lines, counts by severity/process, flags
crash signatures (SIGSEGV/SIGABRT/watchdog/core dumps), and prints a
summary a developer (or CI job) can act on. Runs on a Linux/macOS/
Windows host; no QNX target is needed to analyze logs captured from a
QNX 8.0 target (QEMU, Raspberry Pi 5, or hardware).

Examples:
    python3 qnx_log_triage.py samples/sample_slog.txt
    slog2info | python3 qnx_log_triage.py --json
    python3 qnx_log_triage.py capture.log --fail-on-crash   # CI gate

Exit codes: 0 = ok, 2 = crash signatures found with --fail-on-crash,
1 = usage / IO error.
"""
import argparse
import collections
import json
import re
import sys

LINE = re.compile(
    r"(?P<sev>DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL|FATAL)\b"
    r"\s*(?:\[(?P<proc>[\w.\-]+)\])?",
    re.I,
)
CRASH = re.compile(
    r"SIGSEGV|SIGABRT|SIGBUS|SIGILL|watchdog|core dumped|fatal signal",
    re.I,
)
TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:\.\d+)?")
SEVERITY_ORDER = ["DEBUG", "INFO", "WARN", "WARNING", "ERROR", "CRITICAL", "FATAL"]


def triage(text):
    """Return (severity Counter, process Counter, [(lineno, line), ...])."""
    sev, proc, crashes = collections.Counter(), collections.Counter(), []
    for i, line in enumerate(text.splitlines(), 1):
        m = LINE.search(line)
        if m:
            sev[m.group("sev").upper()] += 1
            if m.group("proc"):
                proc[m.group("proc")] += 1
        if CRASH.search(line):
            crashes.append((i, line.strip()[:160]))
    return sev, proc, crashes


def summarize(text, top=5):
    sev, proc, crashes = triage(text)
    lines = [ln for ln in text.splitlines() if ln.strip()]
    stamps = [m.group(0) for ln in lines for m in [TIMESTAMP.search(ln)] if m]
    errors = sum(sev.get(s, 0) for s in ("ERROR", "CRITICAL", "FATAL"))
    parsed = sum(sev.values())
    return {
        "total_lines": len(lines),
        "parsed_lines": parsed,
        "unparsed_lines": len(lines) - parsed,
        "time_range": [stamps[0], stamps[-1]] if stamps else None,
        "severity": {s: sev[s] for s in SEVERITY_ORDER if sev.get(s)},
        "error_lines": errors,
        "error_rate": round(errors / parsed, 4) if parsed else 0.0,
        "top_processes": proc.most_common(top),
        "crash_signatures": [
            {"line": n, "text": l} for n, l in crashes
        ],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", nargs="?", help="log file (default: stdin)")
    ap.add_argument("--json", action="store_true", help="emit JSON summary")
    ap.add_argument("--top", type=int, default=5,
                    help="how many top processes to show (default 5)")
    ap.add_argument("--fail-on-crash", action="store_true",
                    help="exit 2 if any crash signature is found (CI gate)")
    args = ap.parse_args(argv)

    try:
        text = open(args.file).read() if args.file else sys.stdin.read()
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    s = summarize(text, top=args.top)
    if args.json:
        print(json.dumps(s, indent=2))
    else:
        print(f"Lines: {s['total_lines']} "
              f"(parsed {s['parsed_lines']}, unparsed {s['unparsed_lines']})")
        if s["time_range"]:
            print(f"Time range: {s['time_range'][0]} .. {s['time_range'][1]}")
        print("Severity:", s["severity"])
        print(f"Error lines: {s['error_lines']} "
              f"({s['error_rate']:.1%} of parsed)")
        print("Top processes:", s["top_processes"])
        print(f"Crash signatures: {len(s['crash_signatures'])}")
        for c in s["crash_signatures"]:
            print(f"  line {c['line']}: {c['text']}")

    if args.fail_on_crash and s["crash_signatures"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
