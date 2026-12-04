import json, os, urllib.request


def ollama_generate(prompt, model=None, host=None, timeout=90):
    host = host or os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    model = model or os.environ.get("DUO_MODEL", "llama3.2")
    body = json.dumps({"model": model, "prompt": prompt, "stream": False, "options": {"temperature": 0}}).encode()
    req = urllib.request.Request(host + "/api/generate", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)["response"].strip()


def get_llm():
    """generate(prompt)->str when DUO_LLM=ollama, otherwise None (extractive mode)."""
    return ollama_generate if os.environ.get("DUO_LLM", "").lower() == "ollama" else None
