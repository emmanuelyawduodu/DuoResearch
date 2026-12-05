"""DuoResearch (web): answers from your own documents, with citations and an honest "not found".
Upload PDF, TXT or MD files, ask a question, and watch the evidence check. Run locally:  python -m streamlit run streamlit_app.py
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from duoresearch import __version__
from duoresearch.anim import answer_height, answer_html, hero_html
from duoresearch.web import MAX_DOCS, MAX_FILE_MB, Session

HERE = Path(__file__).parent
EXAMPLES = HERE / "examples"

st.set_page_config(page_title="DuoResearch | Emmanuel Duodu", page_icon=str(HERE / "assets" / "favicon.ico") if (HERE / "assets" / "favicon.ico").exists() else None, layout="wide")
st.markdown("""<style>.block-container{padding-top:1.6rem;max-width:1150px}h1{letter-spacing:-.02em}
.tag{color:#5eead4;font-family:monospace;font-size:.85rem}.small{color:#8b98b8;font-size:.85rem}</style>""", unsafe_allow_html=True)

if "sess" not in st.session_state:
    st.session_state.sess = Session()
    st.session_state.seen, st.session_state.history = set(), []
sess = st.session_state.sess

st.title("DuoResearch")
st.markdown("<span class='tag'>Answers only from your documents, with citations. Built by Emmanuel Duodu</span>", unsafe_allow_html=True)
if not st.session_state.history:
    components.html(hero_html(), height=250)

with st.sidebar:
    st.header("1. Add documents")
    files = st.file_uploader("PDF, TXT or MD", type=["pdf", "txt", "md"], accept_multiple_files=True)
    for f in files or []:
        key = (f.name, f.size)
        if key in st.session_state.seen: continue
        try:
            n = sess.add_file(f.name, f.getvalue()); st.success(f"{f.name}: {n} passages")
        except Exception as e:
            st.error(str(e))
        st.session_state.seen.add(key)
    if EXAMPLES.is_dir() and st.button("Load the six example notes"):
        sess.add_folder(EXAMPLES); st.rerun()
    st.caption(f"Up to {MAX_FILE_MB} MB per file and {MAX_DOCS} documents. Files are kept in memory for this visit only. Do not upload confidential documents to a public site; run DuoResearch on your own computer instead.")
    docs = sess.docs()
    if docs:
        st.header("Documents")
        for d in docs:
            c1, c2 = st.columns([4, 1]); c1.write(f"{d['name']} ({d['chunks']})")
            if c2.button("x", key=f"rm_{d['name']}", help="Remove"):
                sess.remove(d["name"]); st.rerun()
    st.caption(f"DuoResearch {__version__} | mode: extractive")

st.header("2. Ask a question")
if not docs:
    st.info("Add a document in the sidebar (or load the example notes) to start.")
else:
    with st.form("ask", clear_on_submit=False):
        q = st.text_input("Your question", placeholder="e.g. What temperature range do most vaccines need?")
        go = st.form_submit_button("Ask", type="primary")
    fresh = bool(go and q.strip())
    if fresh:
        st.session_state.history.insert(0, (q.strip(), sess.ask(q.strip())))
    for i, (qq, res) in enumerate(st.session_state.history[:5]):
        st.markdown(f"**{qq}**")
        if i == 0 and fresh:
            components.html(answer_html(res), height=answer_height(res))
        elif res["grounded"]:
            st.write(res["answer"])
        else:
            st.warning(res["answer"])
        if res["grounded"]:
            for s in res["sources"]:
                with st.expander(f"[{s['n']}] {s['doc']} {s['page']}".strip()):
                    st.write(s["text"])
            st.caption(f"evidence coverage {int(res['coverage'] * 100)}% | mode: {res['mode']}")

st.markdown("<p class='small'>Answers are copied from your documents, not invented. Always check the cited passage. &copy; 2027 Emmanuel Duodu</p>", unsafe_allow_html=True)
