"""Animated HTML for the Streamlit app: header, hero loop, cited-answer animation and the References footer.
Pure Python, no Streamlit import, so it is unit-tested."""
import json

_CSS = """
*{box-sizing:border-box}body{margin:0;font:14px/1.55 Inter,'Segoe UI',system-ui,sans-serif;color:#e9eefc;background:transparent}
.box{border:1px solid #1c2845;border-radius:14px;padding:14px 16px;background:linear-gradient(135deg,#0d1426,#101a33)}
.pipe{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:10px}
.st{padding:4px 10px;border-radius:99px;border:1px solid #1c2845;color:#8b98b8;font-size:12px;display:flex;gap:6px;align-items:center;transition:.3s}
.st i{width:7px;height:7px;border-radius:50%;background:#1c2845;transition:.3s}
.st.on{color:#5eead4;border-color:#5eead4;box-shadow:0 0 14px #5eead433}.st.on i{background:#5eead4;animation:p .7s ease-in-out infinite}
.st.done{color:#22c55e;border-color:#22c55e66}.st.done i{background:#22c55e}.st.bad{color:#f87171;border-color:#f8717166}.st.bad i{background:#f87171}
.arr{color:#1c2845;font-size:12px}@keyframes p{50%{transform:scale(1.8)}}
.q{min-height:1.5em}.q b{color:#818cf8}.a{margin-top:6px;min-height:2.6em}.err{color:#f87171}.cite{color:#818cf8;font-weight:700}
.meter{height:6px;border-radius:99px;background:#1c2845;overflow:hidden;margin:6px 0 10px;max-width:320px}.meter i{display:block;height:100%;width:0;background:linear-gradient(90deg,#5eead4,#818cf8);transition:width 1s cubic-bezier(.2,.8,.2,1)}
.lab{font-size:12px;color:#8b98b8}.shake{animation:sh .45s}@keyframes sh{20%{transform:translateX(-6px)}40%{transform:translateX(6px)}60%{transform:translateX(-4px)}80%{transform:translateX(3px)}}
.caret{display:inline-block;width:2px;height:1.05em;background:#5eead4;vertical-align:-2px;margin-left:1px;animation:c 1s step-end infinite}@keyframes c{50%{opacity:0}}
.hd{position:relative;overflow:hidden;display:flex;align-items:center;gap:14px;padding:12px 16px;border:1px solid #1c2845;border-radius:14px;background:linear-gradient(135deg,#0d1426,#101a33)}
.hd::after{content:"";position:absolute;left:0;bottom:0;height:2px;width:28%;background:linear-gradient(90deg,transparent,#5eead4,#818cf8,transparent);animation:beam 4.6s linear infinite}@keyframes beam{from{transform:translateX(-100%)}to{transform:translateX(360%)}}
.hd svg{width:42px;height:42px;filter:drop-shadow(0 0 8px #5eead455)}.hd b.n{font-size:22px;letter-spacing:.02em}.hd b.n span{background:linear-gradient(90deg,#5eead4,#818cf8);-webkit-background-clip:text;background-clip:text;color:transparent}
.tg{font:12.5px/1.4 Consolas,'Courier New',monospace;color:#8b98b8;min-height:1.4em}.tg .scr{color:#818cf8;opacity:.85}.tg .kw{color:#5eead4;font-weight:700}.tg .sg{color:#f9a8d4}
.tg.fin{background:linear-gradient(100deg,#8b98b8 15%,#5eead4 40%,#818cf8 60%,#8b98b8 85%);background-size:250% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:shine 5s linear infinite}@keyframes shine{to{background-position:-250% 0}}
.sp{flex:1}.ro{display:flex;align-items:center;gap:6px;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;color:#22c55e;border:1px solid #22c55e55;border-radius:99px;padding:4px 10px}.ro i{width:7px;height:7px;border-radius:50%;background:#22c55e;box-shadow:0 0 8px #22c55e;animation:c 2s ease-in-out infinite}
footer{border:1px solid #1c2845;border-radius:14px;padding:12px 16px;background:linear-gradient(135deg,#0d1426,#101a33)}
.refs{font-size:12.5px;line-height:1.55;color:#8b98b8}.refs .hd2{display:flex;align-items:baseline;gap:10px;border-bottom:1px solid #1c2845;padding-bottom:5px;margin-bottom:6px}.refs .rt{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#e9eefc;font-weight:700}.refs .by{margin-left:auto;color:#5eead4;font-weight:700}
.refs .en{display:flex;gap:8px;padding:2px 6px;border-radius:8px;opacity:0;transform:translateY(6px);transition:opacity .5s,transform .5s,background .3s}.refs .en.in{opacity:1;transform:none}.refs .en.hit{background:#5eead41a}.refs .n{color:#818cf8;font-weight:700;min-width:2.2em}.refs .ck{color:#22c55e;margin-left:auto;font-weight:700;opacity:0;transition:opacity .4s}.refs .en.ok .ck{opacity:1}.refs b{color:#e9eefc}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.hd::after{display:none}.refs .en{transition:none;opacity:1;transform:none}.refs .ck{opacity:1}.meter i{transition:none}}
"""

_BASE = r"""
const RM=matchMedia("(prefers-reduced-motion:reduce)").matches,sleep=ms=>new Promise(r=>setTimeout(r,ms));
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const cite=s=>esc(s).replace(/\[(\d+)\]/g,'<span class="cite">[$1]</span>');
async function typ(el,t,wc,ms){if(RM){el.innerHTML=wc?cite(t):esc(t);return}const k=Math.max(1,Math.ceil(t.length/(ms||1000)*16));
 for(let i=0;i<=t.length;i+=k){const s=t.slice(0,Math.min(i,t.length));el.innerHTML=(wc?cite(s):esc(s))+'<i class="caret"></i>';await sleep(16)}el.innerHTML=wc?cite(t):esc(t)}
"""

_PIPE = r"""
const STEPS=["Question","Search documents","Rank passages","Evidence check","Write cited answer","Done"];
const pipe=document.getElementById("pipe");pipe.innerHTML=STEPS.map((s,i)=>(i?'<span class="arr">&#9656;</span>':"")+`<span class="st"><i></i>${s}</span>`).join("");
const setp=(n,bad)=>[...pipe.querySelectorAll(".st")].forEach((s,i)=>{s.className="st"+(bad===i?" bad":i<n?" done":i===n?" on":"")});
"""

_COMMON = r"""
const XRE=/("(?:[^"]|"")*")|(--[a-z-]+)|(\b(?:ask|cite|docs)\b)/gi;
function xhl(s){let o="",l=0;s.replace(XRE,(m,a,b,c,off)=>{o+=esc(s.slice(l,off))+`<span class="${a?"sg":"kw"}">${esc(m)}</span>`;l=off+m.length;return m});return o+esc(s.slice(l))}
const TAG="Answers from your documents. Cited. Honest. Built by Emmanuel Duodu",CMD='$ duoresearch ask "what do my documents say?" --docs ./documents --cite --no-guess',GL="[]0123456789#<>/_.-";
async function runTag(el){if(!el)return;el.textContent=TAG;if(RM)return;
 for(;;){el.classList.remove("fin");for(let i=0;i<=CMD.length;i++){el.innerHTML=xhl(CMD.slice(0,i))+'<i class="caret"></i>';await sleep(20)}await sleep(900);
  for(let r=0;r<=TAG.length;r++){let rest="";for(let k=r;k<TAG.length;k++)rest+=TAG[k]===" "?" ":GL[Math.random()*GL.length|0];el.innerHTML=esc(TAG.slice(0,r))+'<span class="scr">'+esc(rest)+'</span>';await sleep(26)}
  el.textContent=TAG;el.classList.add("fin");await sleep(15000)}}
async function refsInit(getDocs,ver){const box=document.getElementById("rl"),cnt=document.getElementById("rc");if(!box)return;
 let tok=0;async function build(){const my=++tok;let docs=[];try{docs=await getDocs()}catch(e){}
  const E=[["Duodu, E. (2027). <b>DuoResearch</b>: grounded answers from your own documents. Version "+esc(ver)+". MIT licence."],["Method: BM25 retrieval over overlapping sentence passages. Answers are copied from sources with [n] citations."],["Guard: if the best passage matches under half of the question's key terms, the app refuses instead of guessing."]];
  docs.slice(0,6).forEach(d=>E.push(["Your document: <b>"+esc(d.name)+"</b> ("+esc(d.chunks)+" passages)"]));
  if(docs.length>6)E.push(["... and "+(docs.length-6)+" more documents"]);if(!docs.length)E.push(["No documents loaded yet. Add a PDF, TXT or MD file to cite it here."]);
  cnt.textContent=E.length+" references";box.innerHTML=E.map((e,i)=>`<div class="en"><span class="n">[${i+1}]</span><span>${e[0]}</span><span class="ck">&#10003;</span></div>`).join("");
  const rows=[...box.children];
  if(RM){rows.forEach(r=>r.classList.add("in","ok"));return}
  for(let i=0;i<rows.length;i++){if(my!==tok)return;rows[i].classList.add("in");await sleep(170)}
  for(;;){for(let i=0;i<rows.length;i++){if(my!==tok)return;rows.forEach(r=>r.classList.remove("hit"));rows[i].classList.add("hit","ok");await sleep(650)}rows.forEach(r=>r.classList.remove("hit"));for(let t=0;t<60;t++){if(my!==tok)return;await sleep(100)}}}
 window.refsReload=build;build()}
"""

_LOGO = ("<svg viewBox='0 0 64 64' aria-label='DuoResearch logo'><defs><linearGradient id='lg' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#5eead4'/><stop offset='1' stop-color='#818cf8'/></linearGradient></defs>"
         "<circle cx='32' cy='32' r='29' fill='#080c1a' stroke='url(#lg)' stroke-width='4'/><path d='M18 42 32 22 46 42Z' fill='none' stroke='url(#lg)' stroke-width='3' stroke-linejoin='round'/>"
         "<g fill='url(#lg)'><circle cx='18' cy='42' r='4.2'/><circle cx='32' cy='22' r='4.2'/><circle cx='46' cy='42' r='4.2'/></g></svg>")

_HERO = r"""
<div class="box"><div class="pipe" id="pipe"></div><div class="q" id="q"></div><div class="a" id="a"></div></div>
<script>@@BASE@@@@PIPE@@
const EX=[["What temperature range do most vaccines need?","Most vaccines must be stored between 2 and 8 degrees Celsius in a refrigerator. [1]",true],["Who won the football world cup?","I could not find this in the loaded documents, so I won't guess.",false]];
(async()=>{const q=document.getElementById("q"),a=document.getElementById("a");
 if(RM){q.innerHTML="<b>You:</b> "+esc(EX[0][0]);a.innerHTML=cite(EX[0][1]);setp(6);return}
 for(let k=0;;k=(k+1)%EX.length){const [qq,aa,ok]=EX[k];q.innerHTML="";a.innerHTML="";a.className="a";setp(0);const s=document.createElement("span");q.append(Object.assign(document.createElement("b"),{textContent:"You: "}),s);
  await typ(s,qq,false,700);for(let i=1;i<=3;i++){setp(i);await sleep(420)}
  if(ok){setp(4);await typ(a,aa,true,1100);setp(6)}else{setp(3,3);a.className="a err shake";await typ(a,aa,false,900)}await sleep(2600)}})();
</script>
"""

_ANSWER = r"""
<div class="box"><div class="pipe" id="pipe"></div><div class="lab" id="lab"></div><div class="meter" id="mt"><i></i></div><div class="a" id="a"></div></div>
<script>@@BASE@@@@PIPE@@
const R=@@DATA@@;
(async()=>{const a=document.getElementById("a"),lab=document.getElementById("lab"),mt=document.getElementById("mt");const cov=Math.round((R.coverage||0)*100);
 lab.textContent=R.grounded?"Evidence coverage "+cov+"% | "+R.mode:"Evidence check failed | nothing reliable found";
 if(RM){a.className="a"+(R.grounded?"":" err");a.innerHTML=R.grounded?cite(R.answer):esc(R.answer);mt.firstChild.style.width=(R.grounded?cov:0)+"%";setp(R.grounded?6:3,R.grounded?undefined:3);return}
 for(let i=0;i<=2;i++){setp(i);await sleep(220)}
 if(!R.grounded){setp(3,3);a.className="a err shake";await typ(a,R.answer,false,800);return}
 setp(3);mt.firstChild.style.width=cov+"%";await sleep(600);setp(4);await typ(a,R.answer,true,1100);setp(6)})();
</script>
"""

_HEADER = r"""
<div class="hd">@@LOGO@@<div><b class="n">Duo<span>Research</span></b><div class="tg" id="tg" role="text" aria-label="Answers from your documents. Cited. Honest. Built by Emmanuel Duodu">Answers from your documents. Cited. Honest. Built by Emmanuel Duodu</div></div><div class="sp"></div><span class="ro"><i></i>evidence only</span></div>
<script>@@BASE@@@@COMMON@@
runTag(document.getElementById("tg"));
</script>
"""

_FOOTER = r"""
<footer><div class="refs"><div class="hd2"><span class="rt">References</span><small id="rc"></small><span class="by">Crafted by Emmanuel Duodu</span></div><div id="rl"></div></div></footer>
<script>@@BASE@@@@COMMON@@
const DOCS=@@DOCS@@;refsInit(async()=>DOCS,@@VER@@);
</script>
"""


def _safe(obj):
    return json.dumps(obj).replace("</", "<\\/").replace("<!--", "<\\!--")


def _page(body):
    body = body.replace("@@BASE@@", _BASE).replace("@@PIPE@@", _PIPE).replace("@@COMMON@@", _COMMON).replace("@@LOGO@@", _LOGO)
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{_CSS}</style></head><body>{body}</body></html>"


def hero_html():
    """Looping animation: one question is answered with a citation, one is refused."""
    return _page(_HERO)


def answer_html(result):
    """Animates one answer: pipeline, evidence meter, typed text with citation chips, or a red refusal."""
    data = {"answer": str(result.get("answer", "")), "grounded": bool(result.get("grounded")),
            "coverage": float(result.get("coverage") or 0), "mode": str(result.get("mode", ""))}
    return _page(_ANSWER.replace("@@DATA@@", _safe(data)))


def answer_height(result):
    n = len(str(result.get("answer", "")))
    return 150 + 22 * max(1, n // 80 + 1)


def header_html():
    """Animated header: a command is typed, then scrambles into the tagline. A light beam sweeps the border."""
    return _page(_HEADER)


def footer_html(docs, version="1.1.0"):
    """The References footer. `docs` is Session.docs(): each loaded document becomes a numbered reference."""
    clean = [{"name": str(d["name"]), "chunks": int(d["chunks"])} for d in docs]
    return _page(_FOOTER.replace("@@DOCS@@", _safe(clean)).replace("@@VER@@", _safe(str(version))))
