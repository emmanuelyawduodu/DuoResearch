<p align="center"><img src="assets/logo.png" width="96" alt="DuoResearch logo"></p>

# DuoResearch

**Answers from your own documents, with citations, and an honest "not found" when the evidence is missing.**

![DuoResearch animation](assets/duoresearch-animation.gif)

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
- 27 automated tests (chunking, stemming, retrieval, citations, refusal, LLM fallback, PDF pages, upload safety, HTTP, UI, upload limits, web sessions, animation code).
- `python eval/run_eval.py` on the six example notes: hit@1 1.00, hit@3 1.00, MRR 1.00, 14 of 14 answerable questions answered, 4 of 4 unanswerable refused. These are small, self-written and easy (I fixed a stemming bug after the first run). They are a regression check, not proof of accuracy.
- Measure on your documents: `python eval/run_eval.py --docs documents --set my_eval.json` (format in the script header).

## Live animation, header and footer
- **Pipeline:** Question, Search documents, Rank passages, Evidence check, Write cited answer. An evidence meter fills to the measured coverage, the answer types itself with citation chips, and the source passages slide in. When the evidence is missing the Evidence check step turns red and the app refuses.
- **Animated header:** a command line is typed, then scrambles into the tagline "Answers from your documents. Cited. Honest. Built by Emmanuel Duodu". A light beam sweeps the header border.
- **References footer:** laid out like the reference list of a paper. It cites the project, the method and the no-guessing rule, then lists every document you have loaded as a numbered reference (name and passage count, read live). A highlight steps down the list and ticks each entry.
- Everything switches off for visitors who prefer reduced motion.

## File size limits
| Where | Per file | Per visit | How to change |
|---|---|---|---|
| Local app (`python -m duoresearch`) | 100 MB | no limit | environment variable `DUO_MAX_FILE_MB` |
| Streamlit web app | 50 MB | 100 MB, 15 documents | Secrets `DUO_MAX_FILE_MB`, `DUO_MAX_TOTAL_MB`, and `maxUploadSize` in `.streamlit/config.toml` |

Measured on a 50 MB plain-text file (local app): about 11 seconds to read and index (about 90,000 passages), 0.35 seconds to answer a question afterwards. Memory use is roughly 13 times the text size. Streamlit Community Cloud lists about 690 MB minimum and 2.7 GB maximum memory per app, so several visitors uploading 50 MB files at once can exhaust it. For big collections run the app on your own computer. PDFs were not timed at this size.

## Web version (Streamlit)
`streamlit_app.py` is the entry file for Streamlit.
```
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```
**Deploy free on Streamlit Community Cloud:** push this folder to GitHub, open share.streamlit.io, choose **Create app**, pick your repository and branch, and set the main file path to `streamlit_app.py`. Keep `requirements.txt` in the repository root.
- Each visitor gets a private in-memory index. Nothing is written to disk. Do not upload confidential documents to a public site.
- The web version answers in extractive mode. A local Ollama model cannot run on Community Cloud.
- The web app was checked with automated tests of the session and animation code, with a browser check of the animated pages, and with a stand-in for Streamlit. It was not run inside a real Streamlit server or deployed.

## Limits
Keyword search misses synonyms; embeddings or a re-ranker would help. Scanned PDFs need OCR. Very large collections will slow down because search scans every chunk. Localhost only, no login.

Crafted by Emmanuel Duodu. MIT licence.
