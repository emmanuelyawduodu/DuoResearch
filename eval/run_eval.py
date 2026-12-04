"""Retrieval and refusal evaluation. Point it at YOUR documents and questions:
   python eval/run_eval.py --docs documents --set my_eval.json
eval_set.json format: {"answerable": [["question", "expected_file.pdf"], ...], "unanswerable": ["question", ...]}"""
import argparse, json, sys
from pathlib import Path
root = Path(__file__).parents[1]; sys.path.insert(0, str(root))
from duoresearch.index import Index
from duoresearch.rag import answer
from duoresearch.server import load_folder


def evaluate(folder=None, ev_path=None):
    ix = Index(); load_folder(ix, folder or root / "examples")
    ev = json.loads(Path(ev_path or root / "eval" / "eval_set.json").read_text())
    h1 = h3 = rr = 0
    for q, doc in ev["answerable"]:
        docs = [r["doc"] for r in ix.search(q, 5)[0]]
        h1 += bool(docs and docs[0] == doc); h3 += doc in docs[:3]; rr += 1 / (docs.index(doc) + 1) if doc in docs else 0
    n, un = len(ev["answerable"]), ev.get("unanswerable", [])
    answered = sum(1 for q, _ in ev["answerable"] if answer(ix, q)["grounded"])
    refused = sum(1 for q in un if not answer(ix, q)["grounded"])
    return {"answerable_questions": n, "hit@1": round(h1 / n, 3), "hit@3": round(h3 / n, 3), "MRR": round(rr / n, 3),
            "answer_rate": round(answered / n, 3), "unanswerable_questions": len(un), "refusal_rate": round(refused / len(un), 3) if un else None}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--docs"); ap.add_argument("--set"); a = ap.parse_args()
    print(json.dumps(evaluate(a.docs, a.set), indent=2))
