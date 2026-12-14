import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from qnx_log_triage import triage
text = open(os.path.join(os.path.dirname(__file__), "..", "samples", "sample_slog.txt")).read()
sev, proc, crashes = triage(text)
assert sev == {"INFO":3,"DEBUG":2,"WARN":1,"ERROR":1,"CRITICAL":1}, sev
assert proc.most_common(1) == [("init",4)], proc
assert len(crashes) == 2, crashes
print("ALL TESTS PASSED", dict(sev), proc.most_common(3), len(crashes))
