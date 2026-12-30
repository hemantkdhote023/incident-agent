import json, os, urllib.request, urllib.error

HOST = os.getenv("OLLAMA_HOST_URL", "http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")

def chat(messages, tools):
    body = {"model": MODEL, "messages": messages, "tools": tools,
            "stream": False, "think": os.getenv("OLLAMA_THINK") == "1", "options": {"temperature": 0, "num_ctx": 8192}}
    req = urllib.request.Request(f"{HOST}/api/chat", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)["message"]
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Ollama error {e.code}: {e.read().decode()}")
    except urllib.error.URLError as e:
        raise SystemExit(f"Cannot reach Ollama at {HOST} ({e.reason}). Is it running?")
