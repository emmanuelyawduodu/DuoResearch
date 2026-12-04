import argparse, webbrowser
from pathlib import Path
from .server import make_server
from .llm import get_llm

ap = argparse.ArgumentParser(prog="duoresearch", description="Grounded Q&A over your own documents.")
ap.add_argument("--port", type=int, default=8780)
ap.add_argument("--docs", default="documents", help="folder of .txt/.md/.pdf files to load (default: ./documents)")
ap.add_argument("--no-browser", action="store_true")
a = ap.parse_args()
Path(a.docs).mkdir(exist_ok=True)
s = make_server(a.port, a.docs, get_llm())
print(f"DuoResearch at http://127.0.0.1:{a.port}/  ({len(s.index.docs())} documents, {len(s.index.chunks)} chunks, mode={'LLM' if s.llm else 'extractive'})")
if not a.no_browser: webbrowser.open(f"http://127.0.0.1:{a.port}/")
try: s.serve_forever()
except KeyboardInterrupt: pass
