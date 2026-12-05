"""Animated HTML snippets for the Streamlit app (pipeline, cited answer, evidence meter). Pure Python, unit-tested."""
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
@media(prefers-reduced-motion:reduce){*{animation:none!important}.meter i{transition:none}}
"""

_JS = r"""
const RM=matchMedia("(prefers-reduced-motion:reduce)").matches,sleep=ms=>new Promise(r=>setTimeout(r,ms));
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const cite=s=>esc(s).replace(/\[(\d+)\]/g,'<span class="cite">[$1]</span>');
async function typ(el,t,wc,ms){if(RM){el.innerHTML=wc?cite(t):esc(t);return}const k=Math.max(1,Math.ceil(t.length/(ms||1000)*16));
 for(let i=0;i<=t.length;i+=k){const s=t.slice(0,Math.min(i,t.length));el.innerHTML=(wc?cite(s):esc(s))+'<i class="caret"></i>';await sleep(16)}el.innerHTML=wc?cite(t):esc(t)}
const STEPS=["Question","Search documents","Rank passages","Evidence check","Write cited answer","Done"];
const pipe=document.getElementById("pipe");pipe.innerHTML=STEPS.map((s,i)=>(i?'<span class="arr">&#9656;</span>':"")+`<span class="st"><i></i>${s}</span>`).join("");
const setp=(n,bad)=>[...pipe.querySelectorAll(".st")].forEach((s,i)=>{s.className="st"+(bad===i?" bad":i<n?" done":i===n?" on":"")});
"""

_HERO = r"""
<div class="box"><div class="pipe" id="pipe"></div><div class="q" id="q"></div><div class="a" id="a"></div></div>
<script>""" + _JS + r"""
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
<script>""" + _JS + r"""
const R=__DATA__;
(async()=>{const a=document.getElementById("a"),lab=document.getElementById("lab"),mt=document.getElementById("mt");const cov=Math.round((R.coverage||0)*100);
 lab.textContent=R.grounded?"Evidence coverage "+cov+"% | "+R.mode:"Evidence check failed | nothing reliable found";
 if(RM){a.className="a"+(R.grounded?"":" err");a.innerHTML=R.grounded?cite(R.answer):esc(R.answer);mt.firstChild.style.width=(R.grounded?cov:0)+"%";setp(R.grounded?6:3,R.grounded?undefined:3);return}
 for(let i=0;i<=2;i++){setp(i);await sleep(220)}
 if(!R.grounded){setp(3,3);a.className="a err shake";await typ(a,R.answer,false,800);return}
 setp(3);mt.firstChild.style.width=cov+"%";await sleep(600);setp(4);await typ(a,R.answer,true,1100);setp(6)})();
</script>
"""


def _page(body):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{_CSS}</style></head><body>{body}</body></html>"


def hero_html():
    """Looping animation: one question that is answered with a citation, one that is refused."""
    return _page(_HERO)


def answer_html(result):
    """Animates one answer: pipeline, evidence meter, typed text with citation chips, or a red refusal."""
    data = {"answer": str(result.get("answer", "")), "grounded": bool(result.get("grounded")),
            "coverage": float(result.get("coverage") or 0), "mode": str(result.get("mode", ""))}
    safe = json.dumps(data).replace("</", "<\\/").replace("<!--", "<\\!--")
    return _page(_ANSWER.replace("__DATA__", safe))


def answer_height(result):
    n = len(str(result.get("answer", "")))
    return 150 + 22 * max(1, n // 80 + 1)
