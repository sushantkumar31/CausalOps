"""Create a self-contained read-only explorer from recorded multi-fault trials."""
import json
from pathlib import Path
from api_contract import openapi

root=Path(__file__).parent
dest=root/'docs'
records=[json.loads(line) for line in (root/'multi_runs/1797948080522166800/predictions.jsonl').read_text().splitlines()]
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>CausalOps | Recorded trials</title>
<style>
 :root{color-scheme:dark;--bg:#151613;--surface:#1d201a;--line:#3e4637;--ink:#f1eee4;--muted:#b6b9a8;--accent:#f0bc79}
 *{box-sizing:border-box}body{background:var(--bg);color:var(--ink);font:15px/1.55 system-ui;max-width:1080px;margin:auto;padding:clamp(14px,4vw,42px)}
 header{border-bottom:1px solid var(--line);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;padding-bottom:14px;margin-bottom:24px}
 small,label{color:var(--muted)}a,b{color:var(--accent)}h1,h2{letter-spacing:-.025em}h1{font-size:clamp(24px,4vw,34px)}h2{font-size:17px}
 section{background:var(--surface);border:1px solid var(--line);padding:16px;border-radius:5px;margin:12px 0}
 select,button{font:inherit;background:var(--bg);color:var(--ink);border:1px solid var(--line);padding:8px;border-radius:5px;max-width:100%}
 label{display:inline-grid;gap:4px;margin:0 12px 10px 0}progress{accent-color:var(--accent);width:100%}
 pre{overflow-wrap:anywhere;white-space:pre-wrap}summary{cursor:pointer}
 a:focus-visible,select:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
 table{border-collapse:collapse;width:100%;text-align:left;font-variant-numeric:tabular-nums}th,td{border-bottom:1px solid var(--line);padding:7px}
 caption{text-align:left;color:var(--muted)}.scroll{overflow:auto}
 </style>
<header><b>CausalOps</b><small>RECORDED DATA / READ ONLY</small></header>
<h1>Two faults, five evidence conditions</h1>
<p>Explore 30 synthetic HTTP trials. Each trial was replayed five ways. An exact match requires both injected services and no extra guesses.</p>
<label>Evidence<select id=condition></select></label><label>Service pair and seed<select id=trial></select></label>
<section id=score></section><section id=result></section><details><summary>Inspect raw diagnosis</summary><pre id=raw></pre></details>
<section><h2>Service topology</h2><p>Gateway → orders → inventory → storage<br>Gateway → users → storage</p><p>The live local workspace records traces and requires approval before probing recovery. This page contains recorded synthetic evidence.</p></section>
<section><h2>Recorded detector comparison</h2><div class="scroll"><table><caption>Mean F1 across three held-out seeds</caption><thead><tr><th>Telemetry</th><th>Statistical</th><th>Forest</th><th>CPU autoencoder</th></tr></thead><tbody><tr><th>Clean</th><td>1.0000</td><td>0.6642</td><td>0.9697</td></tr><tr><th>Noisy</th><td>0.6667</td><td>0.6340</td><td>0.6944</td></tr><tr><th>Missing spans</th><td>0.9855</td><td>0.6081</td><td>0.9552</td></tr><tr><th>No event tags</th><td>1.0000</td><td>0.6642</td><td>0.9697</td></tr></tbody></table></div><p>In the separate synthetic drift trial, the moving baseline reached F1 0.930 with 35 false positives. The static baseline reached 0.745 with 28.</p></section>
<p><a href="https://github.com/sushantkumar31/CausalOps/releases/latest">Stable download</a> · <a href="https://github.com/sushantkumar31/CausalOps">Repository</a> · <a href="https://github.com/sushantkumar31/CausalOps/blob/main/docs/EXPERIMENTS.md">Experimental methods and limitations</a></p>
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
