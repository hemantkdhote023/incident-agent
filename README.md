# Incident response agent (local, Ollama)

Needs Python 3.10+ and Ollama with a model that supports tool calling. No pip packages.

## Run
    ollama list                        # see your models
    ollama pull qwen3:8b               # only if you need one
    python main.py                     # answer y to approve the restart
    python -m unittest discover -s tests -t .   # tests, no model needed
    python evals/run_evals.py          # behaviour checks on your model

Other model: PowerShell `$env:OLLAMA_MODEL="name"`, bash `export OLLAMA_MODEL=name`.
Reset the simulated services by deleting the `runs/` folder.
Ctrl+C at the approval prompt pauses; resume with `python main.py --resume RUN_ID`.

## Roadmap (the five projects)
1. Durable runtime: context compaction, memory, retries; compare with LangGraph and Conductor.
2. Knowledge: replace keyword search with hybrid search, citations, per-user access.
3. Actions: move tools behind MCP servers, add auth, audit log, prompt injection tests.
4. Evals: more cases, OpenTelemetry traces, calibrated judge, gate in CI.
5. Capstone: connect to a real user's systems and measure the result.
