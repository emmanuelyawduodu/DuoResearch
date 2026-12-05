"""Web session helper for the Streamlit app. No Streamlit imports, so it is unit-tested without a browser.
Each visitor gets a private in-memory index: nothing is written to disk and nothing is shared between visitors.

Limits (change them with environment variables or Streamlit Secrets):
  DUO_MAX_FILE_MB   largest single document, default 50
  DUO_MAX_TOTAL_MB  all documents together in one visit, default 100
Memory use is roughly 13 times the size of the text, and Streamlit Community Cloud apps share a small memory budget,
so raise these limits only on your own computer or a bigger host."""
import os
from pathlib import Path
from .index import Index
from .rag import answer


def _mb(name, default):
    try:
        v = int(os.environ.get(name, default)); return v if v > 0 else default
    except ValueError:
        return default


MAX_FILE_MB = _mb("DUO_MAX_FILE_MB", 50)
MAX_TOTAL_MB = _mb("DUO_MAX_TOTAL_MB", 100)
MAX_DOCS = 15
ALLOWED = (".pdf", ".txt", ".md")
MB = 1024 * 1024


class Session:
    def __init__(self, llm=None):
        self.index, self.llm, self.sizes = Index(), llm, {}

    def add_file(self, name, data):
        """Add one uploaded document. Returns the number of passages. Raises ValueError with a friendly message."""
        name = Path(str(name)).name
        if not name.lower().endswith(ALLOWED): raise ValueError(f"'{name}' is not supported. Use PDF, TXT or MD.")
        if len(data) > MAX_FILE_MB * MB: raise ValueError(f"'{name}' is larger than {MAX_FILE_MB} MB. Run DuoResearch on your own computer for bigger files.")
        others = sum(v for k, v in self.sizes.items() if k != name)
        if others + len(data) > MAX_TOTAL_MB * MB:
            raise ValueError(f"Adding '{name}' would pass the {MAX_TOTAL_MB} MB total for one visit. Remove a document first.")
        if len(self.index.docs()) >= MAX_DOCS and name not in {d["name"] for d in self.index.docs()}:
            raise ValueError(f"This web version keeps at most {MAX_DOCS} documents. Remove one first.")
        try:
            n = self.index.add(name, data)
        except Exception as e:
            raise ValueError(f"Could not read '{name}': {e}")
        if n == 0: raise ValueError(f"'{name}' has no readable text (a scanned PDF needs OCR first).")
        self.sizes[name] = len(data)
        return n

    def add_folder(self, folder):
        added, skipped = 0, []
        for p in sorted(Path(folder).glob("*")):
            if p.suffix.lower() in ALLOWED:
                try:
                    self.add_file(p.name, p.read_bytes()); added += 1
                except ValueError as e:
                    skipped.append((p.name, str(e)))
        return added, skipped

    def remove(self, name):
        self.index.remove(name); self.sizes.pop(name, None)

    def docs(self): return self.index.docs()

    def used_mb(self): return sum(self.sizes.values()) / MB

    def ask(self, question): return answer(self.index, question, llm=self.llm)
