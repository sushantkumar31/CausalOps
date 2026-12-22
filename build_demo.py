"""Create a self-contained read-only explorer from recorded multi-fault trials."""
import json
from pathlib import Path
from api_contract import openapi

root=Path(__file__).parent
dest=root/'docs'
records=[json.loads(line) for line in (root/'multi_runs/1797948080522166800/predictions.jsonl').read_text().splitlines()]
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>CausalOps | Recorded trials</title>
<style>body{background:#09121e;color:#edf4ff;font:16px/1.6 system-ui;max-width:1000px;margin:auto;padding:5%}small{color:#77dcc9}h1{font-size:clamp(30px,5vw,48px);letter-spacing:-1px;margin:8px 0}section{background:#132034;border:1px solid #2b4058;padding:22px;border-radius:14px;margin:18px 0}select,button{font:inherit;background:#243754;color:white;border:1px solid #6784a8;padding:8px;border-radius:7px;max-width:100%}label{display:inline-grid;margin-right:14px}progress{accent-color:#78e3cd;width:100%}b{color:#adcfff}pre{overflow:auto;white-space:pre-wrap}summary{cursor:pointer}</style>
<small>CAUSALOPS &nbsp; / &nbsp; RECORDED DATA &nbsp; / &nbsp; READ ONLY</small>
<h1>Two faults, five evidence conditions</h1>
<p>Explore 30 synthetic HTTP trials. Each trial was replayed five ways. An exact match requires both injected services and no extra guesses.</p>
<label>Evidence<select id=condition></select></label><label>Service pair and seed<select id=trial></select></label>
<section id=score></section><section id=result></section><details><summary>Inspect raw diagnosis</summary><pre id=raw></pre></details>
<script>
const rows=RECORDS, el=id=>document.getElementById(id), c=el('condition'),t=el('trial')
for(const name of new Set(rows.map(r=>r.condition))) c.add(new Option(name.replaceAll('_',' '),name))
for(const r of rows.filter(r=>r.condition==='complete')) t.add(new Option(r.truth.join(' + ')+' / '+r.seed))
function draw(){
const subset=rows.filter(r=>r.condition===c.value), r=subset[t.selectedIndex]
el('score').replaceChildren();el('result').replaceChildren()
function add(id,tag,text){const n=document.createElement(tag);n.textContent=text;el(id).append(n);return n}
for(const [name,k] of [['Evidence filter','roots'],['Top two baseline','top_two']]){
const n=subset.filter(x=>x[k].length===2&&x.truth.every(s=>x[k].includes(s))).length
add('score','b',name+' · '+n+' / 30 exact matches')
let bar=add('score','progress','');bar.max=30;bar.value=n
}
add('result','small',r.state.toUpperCase())
add('result','h2','Likely causes · '+(r.roots.join(' + ')||'Insufficient evidence'))
add('result','p','Injected services · '+r.truth.join(' + '))
add('result','p','Top two · '+(r.top_two.join(' + ')||'None'))
add('result','p','Missing spans · '+(r.gaps.join(', ')||'None'))
for(const [service,evidence] of Object.entries(r.evidence))add('result','p',service+' — '+[...new Set(Object.values(evidence))].join(' / '))
el('raw').textContent=JSON.stringify(r,null,2)
}
c.onchange=t.onchange=draw;draw()
</script></html>"""
(dest/'recorded.html').write_text(page.replace("RECORDS",json.dumps(records).replace("<",r"\u003c")),encoding="utf8")
(dest/'openapi.json').write_text(json.dumps(openapi(),indent=2))
