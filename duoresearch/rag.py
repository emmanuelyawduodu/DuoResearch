import re
from .index import Index, split_sentences, terms

MIN_COVERAGE = 0.5  # refuse when the best passage matches under half of the question's key terms


def build_prompt(question, passages):
    ctx = "\n\n".join(f"[{i+1}] ({p['doc']} {p['page']}) {p['text']}" for i, p in enumerate(passages))
    return ("Answer the question using ONLY the numbered sources. Cite sources like [1]. "
            "If the sources do not contain the answer, reply exactly: NOT_FOUND.\n\n"
            f"Sources:\n{ctx}\n\nQuestion: {question}\nAnswer:")


def extractive(question, passages, n=3):
    q = set(terms(question)); cands = []
    for i, p in enumerate(passages):
        for s in split_sentences(p["text"]):
            t = set(terms(s))
            if t & q: cands.append((len(t & q) / (len(q) or 1) + 0.01 * (len(passages) - i), i, s))
    cands.sort(key=lambda x: -x[0]); seen, out = set(), []
    for _, i, s in cands:
        if s not in seen:
            seen.add(s); out.append(f"{s} [{i+1}]")
        if len(out) >= n: break
    return " ".join(out)


def answer(index: Index, question, k=4, llm=None):
    passages, cov = index.search(question, k)
    if not passages or cov < MIN_COVERAGE:
        return {"answer": "I could not find this in the loaded documents, so I won't guess.", "grounded": False, "mode": "refusal", "sources": [], "coverage": cov}
    mode, text = "extractive", None
    if llm:
        try:
            text = llm(build_prompt(question, passages)); mode = "llm"
            if "NOT_FOUND" in text: text = None
        except Exception:
            text = None
    if not text: text, mode = extractive(question, passages), "extractive"
    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text) if 0 < int(n) <= len(passages)})
    return {"answer": text, "grounded": True, "mode": mode, "coverage": cov,
            "sources": [dict(passages[i - 1], n=i) for i in (cited or range(1, len(passages) + 1))]}
