import base64, json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .index import Index
from .rag import answer

UI = (Path(__file__).parent / "ui.html").read_text(encoding="utf-8")


def _mb(name, default):
    try:
        v = int(os.environ.get(name, default)); return v if v > 0 else default
    except ValueError:
        return default


MAX_FILE_MB = _mb("DUO_MAX_FILE_MB", 100)   # largest document the local app accepts; raise it with the DUO_MAX_FILE_MB environment variable


def max_body():
    return int(MAX_FILE_MB * 1024 * 1024 * 4 / 3) + 1_000_000   # uploads travel as base64, which is 4/3 larger


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, obj, ctype="application/json"):
        b = obj.encode() if isinstance(obj, str) else json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", ctype + "; charset=utf-8"); self.send_header("Content-Length", str(len(b)))
        self.send_header("X-Content-Type-Options", "nosniff"); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path == "/": return self._send(200, UI, "text/html")
        if self.path == "/api/docs": return self._send(200, self.server.index.docs())
        self._send(404, {"error": "not found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        if n > max_body():
            left = min(n, 400_000_000)   # read and discard the upload so the browser receives the message instead of a broken connection
            while left > 0:
                got = len(self.rfile.read(min(1_000_000, left)))
                if not got: break
                left -= got
            self.close_connection = True
            return self._send(413, {"error": f"File too large. The limit is {MAX_FILE_MB} MB per document (set DUO_MAX_FILE_MB to change it)."})
        try: d = json.loads(self.rfile.read(n) or b"{}")
        except ValueError: return self._send(400, {"error": "bad json"})
        ix = self.server.index
        if self.path == "/api/ask":
            q = str(d.get("question", "")).strip()
            if not q: return self._send(400, {"error": "empty question"})
            return self._send(200, answer(ix, q, llm=self.server.llm))
        if self.path == "/api/upload":
            try:
                name = Path(str(d["name"])).name
                return self._send(200, {"name": name, "chunks": ix.add(name, base64.b64decode(d["data"]))})
            except Exception as e:
                return self._send(400, {"error": str(e)})
        if self.path == "/api/remove":
            ix.remove(str(d.get("name", ""))); return self._send(200, {"ok": True})
        self._send(404, {"error": "not found"})


def load_folder(index, folder):
    skipped = []
    for p in sorted(Path(folder).glob("*")):
        if p.suffix.lower() in (".txt", ".md", ".pdf"):
            try: index.add(p.name, p.read_bytes())
            except Exception as e: skipped.append((p.name, str(e)))
    return skipped


def make_server(port=8780, folder=None, llm=None):
    s = ThreadingHTTPServer(("127.0.0.1", port), Handler)  # localhost only
    s.index, s.llm = Index(), llm
    if folder and Path(folder).is_dir(): load_folder(s.index, folder)
    return s
