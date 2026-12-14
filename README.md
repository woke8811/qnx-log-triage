# QNX Log Triage

A zero-dependency host tool for QNX 8.0 developers: it triages
`slog`/`slog2info`-style log captures from a QNX 8.0 target
(QEMU, Raspberry Pi 5, or hardware) on your Linux/macOS/Windows host.

## Problem
Field debugging on QNX often means eyeballing huge unstructured log
dumps to find severity distribution, noisy processes, and crash
signatures (SIGSEGV, watchdog timeouts, core dumps).

## What it does
- Counts log lines by severity (DEBUG/INFO/WARN/ERROR/CRITICAL/FATAL)
- Aggregates lines per process and shows the top contributors
- Extracts crash signatures: SIGSEGV, SIGABRT, SIGBUS, watchdog,
  core dumped, fatal signal — with line numbers
- Pure Python 3 standard library, no installs

## Build & run instructions
- QNX version targeted: QNX 8.0 (QNX Everywhere) log output
- Target: host tool (Linux/macOS/Windows); analyzes logs captured
  from QEMU / Raspberry Pi 5 / QNX hardware targets
- Toolchain: Python 3.6+ (no build step)

```bash
python3 qnx_log_triage.py samples/sample_slog.txt
# or pipe a capture:
slog2info | python3 qnx_log_triage.py
python3 tests/test_triage.py
```

Sample input in `samples/` is synthetic, constructed for testing —
not captured from real hardware.

## Category
Developer Tooling & Host Tools — QNX Global Hackathon 2026.
Created during the submission period (Nov 2 – Dec 15, 2026).

## License
MIT

## Options
- `--json` — machine-readable summary (severity, error rate, top
  processes, crash signatures with line numbers)
- `--top N` — how many top processes to show
- `--fail-on-crash` — exit code 2 when a crash signature is found,
  so a CI job can gate on QNX target logs
