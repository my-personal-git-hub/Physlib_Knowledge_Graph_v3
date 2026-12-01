"""Generate an offline UX on top of the mathematical GraphML/RDF model.

The UI is *only* a projection. See src/physkg/model.py and
outputs/physlib.graphml / outputs/physlib_ontology_data.ttl for the graph.
"""
from __future__ import annotations
from pathlib import Path
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from physkg import PhyslibGraph

TARGET='Physlib.ClassicalMechanics.HarmonicOscillator.Basic::ClassicalMechanics.HarmonicOscillator.energy_conservation_of_equationOfMotion@554'
HTML=r'''<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PhysKG — интерактивный граф Physlib</title>
<style>
:root{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:#1b2b46;background:#f4f6fa}
*{box-sizing:border-box}body{margin:0}header{padding:19px 28px;background:#fff;border-bottom:1px solid #d7e0e9;display:flex;justify-content:space-between;gap:20px;align-items:center}
h1{margin:3px 0;font-size:25px}small,.muted{color:#6b7d91}.eyebrow{font-size:11px;font-weight:800;color:#ae7036;letter-spacing:.1em}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 400px;gap:14px;padding:14px;height:calc(100vh - 105px);min-height:730px}
.card{background:#fff;border:1px solid #d9e1eb;border-radius:14px;overflow:hidden}.left{display:flex;flex-direction:column}
.kpis{display:flex;gap:18px;flex-wrap:wrap;background:#f9fafc;padding:12px 17px;border-bottom:1px solid #d8e0ea}.kpis strong{font-size:18px;color:#233752}.kpis span{font-size:12px;color:#748297}
.tools{display:flex;align-items:center;gap:13px;flex-wrap:wrap;padding:11px 17px;border-bottom:1px solid #d8e0ea}
input[type=search]{min-width:240px;width:360px;max-width:100%;padding:10px 12px;border:1px solid #bfccd9;border-radius:8px;font-size:13px}
select,button{border:1px solid #bfccd9;border-radius:8px;padding:9px 11px;background:#fff;color:#243c60;cursor:pointer;font-size:13px}
label{font-size:13px}label input{vertical-align:middle}
svg{width:100%;height:100%;min-height:480px;background:#fbfcfe;cursor:grab}.svgarea{flex:1;min-height:0;overflow:hidden;position:relative}.svgarea svg:active{cursor:grabbing}
.tip{position:absolute;left:17px;bottom:14px;font-size:12px;color:#72839b;background:#fff;border:1px solid #dde5ef;padding:7px 10px;border-radius:8px}
aside{padding:19px;overflow:auto}aside h2{font-size:20px;overflow-wrap:anywhere;margin:0 0 8px}.section{border-top:1px solid #dce3ee;margin-top:15px;padding-top:12px}
h3{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:#75849b;margin:0 0 9px}.line{font-size:13px;line-height:1.5;margin:7px 0;overflow-wrap:anywhere}
.badge{display:inline-block;border-radius:8px;padding:3px 7px;font-size:11px;color:#fff;background:#2e6f9f;margin:0 5px 0 0}.orange{background:#c4773c}.green{background:#327c67}
a{color:#28649d}a:hover{text-decoration:underline}code{font-size:12px;overflow-wrap:anywhere}
.hint{background:#fff8ed;border:1px solid #efd8bf;padding:11px;border-radius:9px;color:#6d522b;font-size:12px;line-height:1.5}
.result{display:block;padding:7px;border:0;border-bottom:1px solid #ebeff4;background:#fff;text-align:left;width:100%;font-size:12px}
.result:hover{background:#f0f6ff}.scroll{max-height:180px;overflow:auto}.row{padding:7px 0;border-bottom:1px solid #eef2f5;font-size:12px}
@media(max-width:950px){.layout{height:auto;grid-template-columns:1fr}.left{height:70vh}aside{height:60vh}}
</style></head><body>
<header><div><div class="eyebrow">PHYSLIB · ОПЕРАЦИОНАЛЬНЫЙ ГРАФ</div><h1>PhysKG / исследовательский просмотр</h1><small>Источник: 11 258 объявлений Physlib, 27 413 типизированных связей, commit 89365c87</small></div><div><button id="reset">Сброс вида</button><button id="export">Сохранить текущий подграф JSON</button></div></header>
<div class="layout"><section class="card left"><div class="kpis">
<div><strong id="nCount">11 258</strong><br><span>вершин в модели</span></div><div><strong id="eCount">27 413</strong><br><span>рёбер в модели</span></div><div><strong id="visible">—</strong><br><span>видно в окрестности</span></div></div>
<div class="tools"><input type="search" id="search" placeholder="Имя или модуль: energy_deriv">
<select id="direction"><option value="out">Какие зависимости использует?</option><option value="in">Кто использует это объявление?</option></select>
<select id="hops"><option value="1">1 шаг</option><option value="2">2 шага</option></select>
<label><input type="checkbox" id="type" checked> usesInType</label><label><input type="checkbox" id="value" checked> usesInValue</label></div>
<div class="svgarea"><svg viewBox="0 0 1100 820" id="network" role="img" aria-label="Типизированный граф зависимостей"><defs><marker id="arrowType" markerWidth="8" markerHeight="8" refX="24" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8Z" fill="#2e6f9f"/></marker><marker id="arrowValue" markerWidth="8" markerHeight="8" refX="24" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8Z" fill="#c4773c"/></marker></defs><g id="viewport"><g id="lines"></g><g id="labels"></g></g></svg><div class="tip">Выбрать узел: нажать на подпись · масштаб: колесо · перемещение: перетащить фон</div></div>
</section><aside class="card" id="inspector"><h2>Выбранное объявление</h2><p class="muted">Найди утверждение и выбери узел, чтобы увидеть его роль и зависимости.</p><div id="searchResults" class="scroll"></div><div id="details"></div></aside></div>
<script>
const db=__GRAPH_DATA__;const focusDefault=__FOCUS__;
const nodeById=new Map(db.nodes.map(n=>[n.id,n]));const out=new Map(),incoming=new Map();
for(const e of db.edges){if(!out.has(e.s))out.set(e.s,[]);if(!incoming.has(e.t))incoming.set(e.t,[]);out.get(e.s).push(e);incoming.get(e.t).push(e)}
const S=document.getElementById('network'),VP=document.getElementById('viewport'),lineLayer=document.getElementById('lines'),labelLayer=document.getElementById('labels');
const typebox=document.getElementById('type'),valuebox=document.getElementById('value'),directionbox=document.getElementById('direction'),hopsbox=document.getElementById('hops');
const sourceURL='https://github.com/leanprover-community/physlib/blob/89365c87643c000fa95262a07a9cf8498afef719/';
let focus=focusDefault, visibleGraph=null;
let transform={x:0,y:0,k:1};function updateTransform(){VP.setAttribute('transform',`translate(${transform.x},${transform.y}) scale(${transform.k})`)}
const SVG_NS='http://www.w3.org/2000/svg';
function svg(n,props){const a=document.createElementNS(SVG_NS,n);for(const[k,v]of Object.entries(props))a.setAttribute(k,v);return a}
function enabled(e){return e.r==='usesInType'?typebox.checked:valuebox.checked}
function extract(center,maxNodes=75){let dist=new Map([[center,0]]),queue=[center],head=0,trunc=false;
 while(head<queue.length){const v=queue[head++],d=dist.get(v);if(d>=Number(hopsbox.value))continue;
 let edges=(directionbox.value==='out'?out:incoming).get(v)||[];
 edges=edges.filter(enabled).slice().sort((a,b)=>a.r.localeCompare(b.r)||String(nodeById.get(directionbox.value==='out'?a.t:a.s).uid).localeCompare(String(nodeById.get(directionbox.value==='out'?b.t:b.s).uid)));
 for(const e of edges){const to=directionbox.value==='out'?e.t:e.s;if(dist.has(to))continue;if(dist.size>=maxNodes){trunc=true;continue}dist.set(to,d+1);queue.push(to)} }
 const ids=new Set(dist.keys());const links=db.edges.filter(e=>ids.has(e.s)&&ids.has(e.t)&&enabled(e));
 return {dist,ids,links,trunc,nodes:[...ids].map(id=>nodeById.get(id))}}
function cut(s,n=30){return s.length>n?s.slice(0,n-1)+'…':s}
function makePositions(dist){const positions=new Map([[focus,[540,400]]]);
 for(const d of [1,2]){const group=[...dist].filter(([id,depth])=>depth===d).map(([id])=>id).sort((a,b)=>nodeById.get(a).name.localeCompare(nodeById.get(b).name));
 for(let i=0;i<group.length;i++){const a=2*Math.PI*i/Math.max(1,group.length)-Math.PI/2+(d===2?.12:0);
 const r=d===1?225:350; positions.set(group[i],[540+Math.cos(a)*r,400+Math.sin(a)*r])}}
 return positions}
function update(){visibleGraph=extract(focus);const {dist,links,trunc,nodes}=visibleGraph;const position=makePositions(dist);
 lineLayer.replaceChildren();labelLayer.replaceChildren();
 for(const e of links){const a=position.get(e.s),b=position.get(e.t);if(!a||!b)continue;
 const t=svg('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:e.r==='usesInType'?'#2e6f9f':'#c4773c','stroke-width':dist.get(e.s)===0?3:1.8,'stroke-opacity':dist.get(e.s)===0?.9:.35,'marker-end':e.r==='usesInType'?'url(#arrowType)':'url(#arrowValue)'});
 lineLayer.appendChild(t)}
 for(const [id,[x,y]] of position){const n=nodeById.get(id);const isFocus=id===focus,fill=isFocus?'#1b2c48':dist.get(id)===1?'#e5eef8':'#f2f5f8';const fg=isFocus?'#fff':'#1e3a5a';
 const w=isFocus?380:Math.min(245,Math.max(105,cut(n.name).length*7.5+22));const h=isFocus?60:40;
 const g=svg('g',{'data-id':id,role:'button',tabindex:'0'});g.style.cursor='pointer';
 const r=svg('rect',{x:x-w/2,y:y-h/2,width:w,height:h,rx:8,fill,stroke:isFocus?'#c4773c':'#98aec8','stroke-width':isFocus?2.8:1.5});g.appendChild(r);
 const text=svg('text',{x,y:y+5,'text-anchor':'middle','font-size':isFocus?15:12,'font-family':'system-ui',fill:fg,'font-weight':isFocus?700:500});text.textContent=cut(n.name,isFocus?45:30);g.appendChild(text);
 const title=svg('title',{});title.textContent=n.uid;g.appendChild(title);g.addEventListener('click',()=>{focus=id;update();resetView()});
 labelLayer.appendChild(g)}
 document.getElementById('visible').textContent=`${nodes.length} / ${links.length}`;
 const n=nodeById.get(focus);let directOut=(out.get(focus)||[]).filter(enabled);let directIn=(incoming.get(focus)||[]).filter(enabled);
 const link=e=>`<div class="row"><span class="badge ${e.r==='usesInValue'?'orange':''}">${e.r}</span>${nodeById.get(e.s===focus?e.t:e.s).name} <span class="muted">· ${nodeById.get(e.s===focus?e.t:e.s).module}</span></div>`;
 document.getElementById('details').innerHTML=`
 <div class="section"><h2>${n.name}</h2><div class="line"><b>Lean:</b> <code>${n.uid}</code></div><div class="line"><b>Тип:</b> ${n.kind} &nbsp; <b>Раздел:</b> ${n.area}</div>
 <div class="line"><b>Модуль:</b> ${n.module}</div><div class="line"><b>Строка объявления:</b> ${n.line}</div><div class="line"><a target="_blank" href="${sourceURL+n.module.replaceAll('.','/')+'.lean#L'+n.line}">Открыть исходный Lean-файл ↗</a></div>
 ${n.doc?`<div class="line"><b>Документация:</b> ${n.doc}</div>`:''}</div>
 <div class="section"><h3>Операция: запрос подграфа</h3><div class="line">Достижимо на ${hopsbox.value} шаг(а): <b>${nodes.length} вершин, ${links.length} индуцированных рёбер</b>. ${trunc?'<b>Объём обрезан лимитом 75 узлов.</b>':''}</div>
 <div class="hint">Это только визуальный просмотр модельного графа. Граф в коде — NetworkX MultiDiGraph; экспортирован в GraphML и RDF. Связи получены лексическим методом, их правильность через Lean здесь ещё не доказана.</div></div>
 <div class="section"><h3>Исходящие (${directOut.length}): какие зависимости используются</h3>${directOut.length?directOut.slice(0,30).map(link).join(''):'<div class="muted">Не обнаружены</div>'}</div>
 <div class="section"><h3>Входящие (${directIn.length}): кто ссылается на эту вершину</h3>${directIn.length?directIn.slice(0,30).map(link).join(''):'<div class="muted">Не обнаружены</div>'}</div>`;
}
function resetView(){transform={x:0,y:0,k:1};updateTransform()}
document.getElementById('reset').addEventListener('click',resetView);
document.getElementById('export').addEventListener('click',()=>{let g=visibleGraph;let content={source:'Physlib graph',commit:'89365c87',focus:nodeById.get(focus).uid,hop:Number(hopsbox.value),direction:directionbox.value,query_truncated:g.trunc,extraction_status:'lexical_candidates',nodes:g.nodes,edges:g.links};
 let blob=new Blob([JSON.stringify(content,null,2)],{type:'application/json'});let url=URL.createObjectURL(blob);let a=document.createElement('a');a.href=url;a.download='physkg_subgraph.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),3000)});
function showSearch(){const txt=document.getElementById('search').value.trim().toLowerCase();let matches=txt?db.nodes.filter(n=>n.name.toLowerCase().includes(txt)||n.uid.toLowerCase().includes(txt)).slice(0,14):[];
 const box=document.getElementById('searchResults');box.replaceChildren();for(const n of matches){let b=document.createElement('button');b.className='result';b.textContent=n.name+'  ·  '+n.module+' : '+n.line;b.addEventListener('click',()=>{focus=n.id;update();resetView();box.replaceChildren()});box.appendChild(b)}}
document.getElementById('search').addEventListener('input',showSearch);
for(const x of [typebox,valuebox,directionbox,hopsbox])x.addEventListener('change',update);
let drag=false,p=[0,0];S.addEventListener('pointerdown',e=>{if(e.target.closest?.('g[data-id]'))return;drag=true;p=[e.clientX,e.clientY];S.setPointerCapture(e.pointerId)});
S.addEventListener('pointermove',e=>{if(!drag)return;let rect=S.getBoundingClientRect(),dx=(e.clientX-p[0])*1100/rect.width,dy=(e.clientY-p[1])*820/rect.height;transform.x+=dx;transform.y+=dy;p=[e.clientX,e.clientY];updateTransform()});
S.addEventListener('pointerup',e=>{drag=false;try{S.releasePointerCapture(e.pointerId)}catch(_){}});
S.addEventListener('wheel',e=>{e.preventDefault();let f=e.deltaY<0?1.12:.9;transform.k=Math.max(.55,Math.min(3.0,transform.k*f));updateTransform()},{passive:false});
update();resetView();
</script></body></html>'''


def main():
    model=PhyslibGraph.from_file(ROOT/'data/source/graph.json')
    core={"nodes":[{"id":n["id"],"uid":n["uid"],"name":n["name"],"kind":n["kind"],
                     "module":n["module"],"area":n["area"],"line":n["line"],"doc":n.get("doc","")[:180]}
                    for n in model.id_to_node.values()],
          "edges":[{"s":s,"t":t,"r":k} for s,t,k in model.graph.edges(keys=True)]}
    focus=model.resolve(TARGET)
    result=HTML.replace('__GRAPH_DATA__',json.dumps(core,ensure_ascii=False).replace('</','<\\/')).replace('__FOCUS__',str(focus))
    out=ROOT/'outputs/physkg_interactive.html'
    out.write_text(result,encoding='utf-8')
    print(out, 'size',out.stat().st_size)

if __name__=='__main__':main()
