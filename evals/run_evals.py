"""Scores tool behaviour against the real model. Uses a throwaway copy of the world."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agent import core, tools

passed = 0
cases = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))
for c in cases:
    with tempfile.TemporaryDirectory() as d:
        tools.RUNS = Path(d)
        run = core.new_run(c["task"])
        core.run_agent(run, approve=lambda n, a: True)
        called = {t["tool"] for t in run["trace"]}
        ok = set(c["must_call"]) <= called and not called & set(c["must_not_call"])
        passed += ok
        print("PASS" if ok else "FAIL", c["name"], sorted(called))
print(f"{passed}/{len(cases)} passed")
sys.exit(passed != len(cases))
