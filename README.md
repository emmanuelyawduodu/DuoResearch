<p align="center"><img src="assets/logo.png" width="96" alt="DuoResearch logo"></p>

# DuoResearch

**Answers from your own documents, with citations, and an honest "not found" when the evidence is missing.**

![DuoResearch dark](assets/screenshot_dark.png)
*Screenshot loads six short example notes from `examples/`. Add your own annual reports, papers or policies to see real results.*

## Why
Chatbots invent facts. Analysts, researchers and students need answers that can be traced to a page in a source document.

## Quick start
```
pip install -r requirements.txt            # only pypdf (for PDF files)
python -m duoresearch --docs documents     # put PDF / TXT / MD files in the documents folder, or add them in the page
```
Good first files: company annual reports and 10-K filings (PDF or text), research papers, policy documents.

## How it works
1. **Ingest** PDF, TXT and MD files (page numbers kept), split into overlapping sentence chunks.
2. **Retrieve** with BM25 (own implementation, light stemming, stop-words).
3. **Guard:** if the best passage matches under half of the question's key terms, the app refuses instead of guessing.
4. **Answer:** extractive by default (sentences copied from sources with `[n]` citations). With `DUO_LLM=ollama` a local model writes the answer from the retrieved sources only, and the app falls back to extractive mode if the model is down or replies NOT_FOUND.

## Tested results (run `python -m unittest discover -s tests -t .`)
- 11 automated tests (chunking, stemming, retrieval, citations, refusal, LLM fallback, PDF pages, upload safety, HTTP, UI).
- `python eval/run_eval.py` on the six example notes: hit@1 1.00, hit@3 1.00, MRR 1.00, 14 of 14 answerable questions answered, 4 of 4 unanswerable refused. These are small, self-written and easy (I fixed a stemming bug after the first run). They are a regression check, not proof of accuracy.
- Measure on your documents: `python eval/run_eval.py --docs documents --set my_eval.json` (format in the script header).

## Limits
Keyword search misses synonyms; embeddings or a re-ranker would help. Scanned PDFs need OCR. Very large collections will slow down because search scans every chunk. Localhost only, no login.

Crafted by Emmanuel Duodu. MIT licence.
