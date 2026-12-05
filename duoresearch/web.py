"""Web session helper for the Streamlit app. No Streamlit imports, so it is unit-tested without a browser.
Each visitor gets a private in-memory index: nothing is written to disk and nothing is shared between visitors."""
from pathlib import Path
from .index import Index
from .rag import answer
from .server import load_folder

MAX_FILE_MB = 25
MAX_DOCS = 15
ALLOWED = (".pdf", ".txt", ".md")


class Session:
    def __init__(self, llm=None):
        self.index, self.llm = Index(), llm

    def add_file(self, name, data):
        """Add one uploaded document. Returns the number of passages. Raises ValueError with a friendly message."""
        name = Path(str(name)).name
        if not name.lower().endswith(ALLOWED): raise ValueError(f"'{name}' is not supported. Use PDF, TXT or MD.")
        if len(data) > MAX_FILE_MB * 1024 * 1024: raise ValueError(f"'{name}' is larger than {MAX_FILE_MB} MB. Run DuoResearch on your own computer for bigger files.")
        if len(self.index.docs()) >= MAX_DOCS and name not in {d["name"] for d in self.index.docs()}:
            raise ValueError(f"This web version keeps at most {MAX_DOCS} documents. Remove one first.")
        try:
            n = self.index.add(name, data)
        except Exception as e:
            raise ValueError(f"Could not read '{name}': {e}")
        if n == 0: raise ValueError(f"'{name}' has no readable text (a scanned PDF needs OCR first).")
        return n

    def add_folder(self, folder):
        before = len(self.index.docs()); skipped = load_folder(self.index, folder)
        return len(self.index.docs()) - before, skipped

    def remove(self, name): self.index.remove(name)

    def docs(self): return self.index.docs()

    def ask(self, question): return answer(self.index, question, llm=self.llm)
