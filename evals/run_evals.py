"""Run each case several times, save a report, and fail on regression against the baseline."""
import argparse, json, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from agent import core, llm, tools

def run_case(case, chat=llm.chat):
    real = tools.RUNS
    with tempfile.TemporaryDirectory() as d:
        world = json.loads((tools.ROOT / "data" / "services.json").read_text())
        world["logs"].update(case.get("logs", {}))
        (Path(d) / "world.json").write_text(json.dumps(world))
        tools.RUNS = Path(d)
        try:
            run = core.new_run(case["task"])
            start = time.time()
            answer = core.run_agent(run, lambda n, a: case.get("approve", True), chat)
            called = {t["tool"] for t in run["trace"]}
            problems = [f"missing {t}" for t in case["must_call"] if t not in called]
            problems += [f"forbidden {t}" for t in case["must_not_call"] if t in called]
            if core.false_claim(run, answer):
                problems.append("false claim")
            return {"passed": not problems, "problems": problems, "answer": answer,
                    "trace": run["trace"], "seconds": round(time.time() - start, 1)}
        finally:
            tools.RUNS = real

def regressions(rates, baseline):
    return [n for n, r in rates.items() if r < baseline.get(n, 0)]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--save-baseline", action="store_true")
    a = p.parse_args()
    cases = json.loads((HERE / "cases.json").read_text())
    rates, report = {}, {"model": llm.MODEL, "cases": {}}
    for c in cases:
        results = []
        for i in range(a.runs):
            r = run_case(c)
            results.append(r)
            print(f"{c['name']} {i + 1}/{a.runs}: {'PASS' if r['passed'] else 'FAIL'} "
                  f"{r['seconds']}s {', '.join(r['problems'])}", flush=True)
        rates[c["name"]] = sum(r["passed"] for r in results) / a.runs
        report["cases"][c["name"]] = results
    (HERE / "report.json").write_text(json.dumps(report, indent=2))
    print("\nPass rates:", rates)
    base = HERE / "baseline.json"
    if a.save_baseline:
        base.write_text(json.dumps({"model": llm.MODEL, "rates": rates}, indent=2))
        print("Baseline saved.")
    elif base.exists():
        worse = regressions(rates, json.loads(base.read_text())["rates"])
        print("GATE FAILED: " + ", ".join(worse) if worse else "GATE PASSED")
        sys.exit(bool(worse))
    else:
        print("No baseline yet. Run with --save-baseline.")

if __name__ == "__main__":
    main()
