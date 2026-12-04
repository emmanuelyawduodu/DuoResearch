import io, math, re
from collections import Counter
from pathlib import Path

STOP = set("a an and are as at be by can do does for from has have how i in is it of on or that the this to was what when where which who why will with you your about into than then there their they them these those not no".split())
TOKEN = re.compile(r"[a-z0-9]+")


def tokens(text):
    return [t for t in TOKEN.findall(text.lower()) if t not in STOP]


def stem(t):
    if t.endswith("ies") and len(t) > 4: return t[:-3] + "y"
    for suf in ("ing", "ed", "s"):
        if t.endswith(suf) and not t.endswith("ss") and len(t) - len(suf) >= 3:
            return t[: -len(suf)]
    return t


def terms(text):
    return [stem(t) for t in tokens(text)]


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n{2,}", text) if s.strip()]


def chunk(text, max_words=110, overlap=1):
    out, cur = [], []
    for s in split_sentences(text):
        if cur and sum(len(x.split()) for x in cur) + len(s.split()) > max_words:
            out.append(" ".join(cur)); cur = cur[-overlap:] if overlap else []
        cur.append(s)
    if cur: out.append(" ".join(cur))
    return out


def read_document(name, data: bytes):
    """Return a list of (page_label, text). Supports .txt .md .pdf."""
    ext = Path(name).suffix.lower()
    if ext == ".pdf":
        from pypdf import PdfReader
        return [(f"p.{i+1}", (p.extract_text() or "")) for i, p in enumerate(PdfReader(io.BytesIO(data)).pages)]
    if ext in (".txt", ".md"):
        return [("", data.decode("utf-8", "ignore"))]
    raise ValueError(f"Unsupported file type: {ext or name}")


class Index:
    """BM25 index over chunks. No dependencies, deterministic, explainable."""
    def __init__(self, k1=1.5, b=0.75):
        self.k1, self.b, self.chunks = k1, b, []
        self._build()

    def add(self, doc, data=None, pages=None):
        pages = pages if pages is not None else read_document(doc, data)
        self.chunks = [c for c in self.chunks if c["doc"] != doc]; n = 0
        for label, text in pages:
            for c in chunk(text):
                t = terms(c)
                if t:
                    self.chunks.append({"doc": doc, "page": label, "text": c, "tf": Counter(t), "len": len(t)}); n += 1
        self._build(); return n

    def remove(self, doc):
        self.chunks = [c for c in self.chunks if c["doc"] != doc]; self._build()

    def _build(self):
        self.df = Counter()
        for c in self.chunks: self.df.update(c["tf"].keys())
        self.N = len(self.chunks)
        self.avg = (sum(c["len"] for c in self.chunks) / self.N) if self.N else 0

    def docs(self):
        d = Counter(c["doc"] for c in self.chunks); return [{"name": k, "chunks": v} for k, v in sorted(d.items())]

    def search(self, query, k=4):
        q = list(dict.fromkeys(terms(query)))
        if not q or not self.N: return [], 0.0
        scored = []
        for c in self.chunks:
            s = 0.0
            for t in q:
                f = c["tf"].get(t, 0)
                if f:
                    idf = math.log(1 + (self.N - self.df[t] + .5) / (self.df[t] + .5))
                    s += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * c["len"] / self.avg))
            if s > 0: scored.append((s, c))
        scored.sort(key=lambda x: -x[0]); res = []
        for s, c in scored[:k]:
            cov = sum(1 for t in q if t in c["tf"]) / len(q)
            res.append({"doc": c["doc"], "page": c["page"], "text": c["text"], "score": round(s, 3), "coverage": round(cov, 2)})
        return res, (res[0]["coverage"] if res else 0.0)
