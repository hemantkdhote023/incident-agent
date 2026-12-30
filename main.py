import argparse
from agent import core, llm

def approve(name, args):
    return input(f"APPROVE {name} {args}? [y/N] ").strip().lower() == "y"

p = argparse.ArgumentParser(description="Local incident response agent")
p.add_argument("task", nargs="?", default="The payments service is throwing errors. Investigate and fix it.")
p.add_argument("--resume", metavar="RUN_ID")
a = p.parse_args()

run = core.load(a.resume) if a.resume else core.new_run(a.task)
print(f"model={llm.MODEL} run={run['id']}")
try:
    print(core.run_agent(run, approve))
except KeyboardInterrupt:
    print(f"\nPaused. Resume with: python main.py --resume {run['id']}")
    raise SystemExit(130)
answer = run["messages"][-1]["content"]
if core.false_claim(run, answer):
    print("\nWARNING: the answer claims a restart that never happened.")
print("Verified actions:", core.verified_actions(run) or "NONE")
for t in run["trace"]:
    print(f"  {t['tool']} ({t['seconds']}s)")
