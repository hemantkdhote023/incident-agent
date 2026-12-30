"""Tools the agent may call. The 'infrastructure' is simulated in runs/world.json."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"

def _world():
    f = RUNS / "world.json"
    src = f if f.exists() else ROOT / "data" / "services.json"
    return json.loads(src.read_text(encoding="utf-8"))

def get_service_status(service):
    return _world()["services"].get(service) or {"error": f"unknown service {service}",
                                                "known": list(_world()["services"])}

def get_logs(service):
    return _world()["logs"].get(service, [])

def search_runbooks(query):
    words = set(re.findall(r"\w+", query.lower()))
    scored = []
    for p in (ROOT / "data" / "runbooks").glob("*.md"):
        text = p.read_text(encoding="utf-8")
        score = len(words & set(re.findall(r"\w+", text.lower())))
        if score:
            scored.append((score, p.name, text))
    return [{"source": n, "text": t} for _, n, t in sorted(scored, reverse=True)[:2]]

def restart_service(service, key):
    world = _world()
    if key in world.setdefault("applied", []):
        return {"result": "already applied"}
    if service not in world["services"]:
        return {"error": f"unknown service {service}"}
    world["services"][service] = {"status": "healthy", "error_rate": 0.0}
    world["applied"].append(key)
    RUNS.mkdir(exist_ok=True)
    (RUNS / "world.json").write_text(json.dumps(world, indent=2), encoding="utf-8")
    return {"result": f"{service} restarted"}

FUNCS = {f.__name__: f for f in (get_service_status, get_logs, search_runbooks, restart_service)}
NEEDS_APPROVAL = {"restart_service"}

def _schema(name, desc, arg):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": {arg: {"type": "string"}}, "required": [arg]}}}

SCHEMAS = [
    _schema("get_service_status", "Current health of a service", "service"),
    _schema("get_logs", "Recent log lines of a service", "service"),
    _schema("search_runbooks", "Search operational runbooks", "query"),
    _schema("restart_service", "Restart a service. A human must approve.", "service"),
]
