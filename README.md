# Incident response agent with an eval gate

A local AI operations agent on Ollama. It investigates a failing (simulated) service, reads logs
and runbooks, and restarts it only with human approval. Python 3.10+, no pip packages.

## Setup
    ollama pull qwen3:4b
    export OLLAMA_MODEL=qwen3:4b      # this is also the default

## Use
    python3 main.py                                  # type y to approve
    python3 main.py "Is the orders service OK?"
    python3 main.py --resume RUN_ID                  # after Ctrl+C
    rm -rf runs                                      # reset the simulated services

## Test
    python3 -m unittest discover -s tests -t .       # no model needed
    python3 evals/run_evals.py --runs 5 --save-baseline
    python3 evals/run_evals.py --runs 5              # fails if any pass rate drops

Details of every eval run are written to `evals/report.json`. Commit `evals/baseline.json`.
CI runs the unit tests only, because GitHub's runners have no Ollama. Run the eval gate locally.
`OLLAMA_THINK=1` turns model thinking on (slower).

## Layout
    agent/    loop, tools, Ollama client
    data/     simulated services and runbooks
    evals/    cases, runner, release gate
    tests/    offline unit tests

## Limits
- The claim check only detects false "restarted" statements, by pattern matching.
- Tool checks do not grade whether the root cause is right.

## Next
- [ ] OpenTelemetry traces
- [ ] LLM judge calibrated against your own labels
- [ ] Canary comparison of two models
- [ ] Durable runtime, MCP actions, permission-aware retrieval, real deployment
