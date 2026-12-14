<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css">
<style>
.frame{width:960px;height:600px;padding:28px}
.win{height:100%;display:flex;flex-direction:column;overflow:hidden}
.bar{height:38px;display:flex;align-items:center;gap:8px;padding:0 14px;border-bottom:1px solid var(--line)}
.bar i{width:12px;height:12px;border-radius:50%;background:#3a3a3a}
.bar span{margin-left:10px;font:500 12px 'JetBrains Mono';color:var(--text-tertiary)}
.scr{flex:1;display:flex;flex-direction:column;justify-content:flex-end;overflow:hidden}
pre{padding:18px 20px;font:400 12.5px/1.55 'JetBrains Mono';color:#cfcfcf;white-space:pre}
.p{color:var(--haiku)} .c{color:var(--text-primary)} .o{color:var(--sonnet);font-weight:700}
.cur{display:inline-block;width:8px;height:15px;background:#cfcfcf;vertical-align:-3px}
</style></head><body><div class="frame"><div class="card win">
<div class="bar"><i></i><i></i><i></i><span>design-tokens-check — bash</span></div><div class="scr"><pre id="t"></pre></div></div></div>
<script>
const L=__LINES__;
const CPS=40, PAUSE=1.2;
const plan=[];let t0=0.5;
for(const [k,s] of L){ if(k=="cmd"){plan.push([k,s,t0]);t0+=s.length/CPS+0.4;} else {plan.push([k,s,t0]);t0+=PAUSE+s.split("\n").length*0.12;} }
function esc(x){return x.replace(/&/g,"&amp;").replace(/</g,"&lt;")}
function render(t){
  let h="",typing=false;
  for(const [k,s,a] of plan){
    if(t<a) break;
    if(k=="cmd"){const n=Math.min(s.length,Math.floor((t-a)*CPS)); h+=`<span class='p'>$</span> <span class='c'>${esc(s.slice(0,n))}</span>`; if(n<s.length){typing=true;break;} h+="\n";}
    else h+=s+"\n";
  }
  if(!typing) h+=`<span class='p'>$</span> `;
  h+=`<span class="cur" style="opacity:${typing||Math.floor(t*2)%2==0?1:0}"></span>`;
  document.getElementById('t').innerHTML=h;
}
render(0);
</script></body></html>
