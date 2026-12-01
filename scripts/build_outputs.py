"""Reproduce the materialized graph exports, agent tool example and actual figures."""
from pathlib import Path
from collections import Counter
import json
import hashlib
import sys
import textwrap

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from physkg import PhyslibGraph
from physkg.rdf_export import save_rdf
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

DATA=ROOT/'data'/'source'/'graph.json'
OUT=ROOT/'outputs'
FIG=ROOT/'figures'
FOCUS='Physlib.ClassicalMechanics.HarmonicOscillator.Basic::ClassicalMechanics.HarmonicOscillator.energy_conservation_of_equationOfMotion@554'
BLUE='#2E6F9F'; ORANGE='#C4773C'; NAVY='#1B2C48'; PALE='#F9FAFC'; GRAY='#788597'; GREEN='#327C67'


def save_json(path,object):
    path.write_text(json.dumps(object,indent=2,ensure_ascii=False),encoding='utf-8')


def actual_onehop(model):
    focus_id=model.resolve(FOCUS)
    outgoing=model.edges_of(focus_id)
    targets={x['target']:x for x in outgoing}
    assert len(outgoing)==5
    fig,ax=plt.subplots(figsize=(15,7.3),facecolor='white')
    ax.set_facecolor('white')
    fig.suptitle('Одна лемма — пять ссылок в исходнике Lean',x=.055,y=.96,ha='left',fontsize=20,color=NAVY,fontweight='bold')
    fig.text(.055,.905,'Реальные рёбра из graph.json. Источник: Physlib, commit 89365c87, Basic.lean:554–560.',color=GRAY,fontsize=11)
    coords={FOCUS:(0,0)}
    for i,e in enumerate([x for x in outgoing if x['relation']=='usesInType']):
        coords[e['target']]=(-3.0,1.55-i*3.10)
    for i,e in enumerate([x for x in outgoing if x['relation']=='usesInValue']):
        coords[e['target']]=(3.1,2.05-i*2.05)
    for e in outgoing:
        dst=e['target'];x2,y2=coords[dst]
        col=BLUE if e['relation']=='usesInType' else ORANGE
        ax.annotate('',xy=(x2 - .58 if x2>0 else x2+.58,y2),xytext=(.90 if x2>0 else -.90,0),
            arrowprops=dict(arrowstyle='-|>',mutation_scale=20,lw=2.2,color=col))
    for uid,(x,y) in coords.items():
        name = 'energy_conservation_of_\nequationOfMotion' if uid==FOCUS else uid.split('::')[-1].split('.')[-1]
        if name=='equationOfMotion_iff_newtons_2nd_law':name='equationOfMotion_iff_\nnewtons_2nd_law'
        ax.text(x,y,name,ha='center',va='center',fontsize=12 if uid!=FOCUS else 13,
            color='white' if uid==FOCUS else NAVY,fontweight='bold' if uid==FOCUS else 'normal',
            bbox=dict(boxstyle='round,pad=.70',facecolor=NAVY if uid==FOCUS else '#F4F7FB',
                      edgecolor=NAVY if uid==FOCUS else '#BBCADC',linewidth=1.4))
    fig.text(.065,.1,'●  usesInType  — в формулировке',color=BLUE,fontsize=12,fontweight='bold')
    fig.text(.57,.1,'●  usesInValue  — в теле доказательства',color=ORANGE,fontsize=12,fontweight='bold')
    ax.set_xlim(-5.1,5.6);ax.set_ylim(-2.75,2.75);ax.axis('off')
    ax.set_position([.055,.16,.89,.65])
    fig.savefig(FIG/'case_5_edges.png',dpi=175,facecolor='white')
    plt.close(fig)


def actual_twohop(model):
    sub=model.neighborhood(FOCUS,hops=2,direction='out',max_nodes=200)
    uidmap={n['uid']:n for n in sub['nodes']}
    local=nx.MultiDiGraph()
    for n in sub['nodes']:local.add_node(n['uid'],**n)
    for e in sub['edges']:local.add_edge(e['source'],e['target'],key=e['relation'])
    labels={uid:('\n'.join(textwrap.wrap(n['name'],width=21,break_long_words=True)[:3]))
            for uid,n in uidmap.items()}
    try: pos=nx.nx_pydot.graphviz_layout(local,prog='dot')
    except Exception:pos=nx.spring_layout(local,seed=42)
    fig,ax=plt.subplots(figsize=(18,10),facecolor='white')
    ax.set_facecolor('white')
    for role,c in [('usesInType',BLUE),('usesInValue',ORANGE)]:
        el=[(u,v) for u,v,k in local.edges(keys=True) if k==role]
        nx.draw_networkx_edges(local,pos,edgelist=el,edge_color=c,alpha=.42,arrows=True,
                               arrowsize=18,width=1.7,node_size=650,ax=ax)
    colors=[NAVY if n==FOCUS else GREEN if uidmap[n]['depth']==1 else '#9DB6CE' for n in local.nodes()]
    nx.draw_networkx_nodes(local,pos,node_color=colors,edgecolors='white',linewidths=1.3,
                           node_size=[1020 if n==FOCUS else 650 for n in local.nodes()],ax=ax)
    labelpos={n:(pos[n][0]+18,pos[n][1]+13) for n in local.nodes()}
    nx.draw_networkx_labels(local,labelpos,labels=labels,font_size=9,font_color=NAVY,
                            bbox={'facecolor':'white','alpha':.78,'edgecolor':'none','pad':.2},ax=ax)
    ax.axis('off')
    fig.suptitle('Глубина 2: кандидаты для контекста AI-агента',x=.05,y=.96,ha='left',fontsize=21,fontweight='bold',color=NAVY)
    fig.text(.05,.91,f"{sub['num_nodes']} узлов · {sub['num_edges']} рёбер во внутреннем подграфе · «кандидаты», не Lean-верификация",fontsize=12,color=GRAY)
    fig.text(.05,.055,'В этом подграфе есть связи и между найденными соседями. Все рёбра существуют в сохранённом graph.json.',fontsize=10,color=GRAY)
    ax.set_position([.06,.12,.90,.74])
    fig.savefig(FIG/'context_2hop.png',dpi=160,facecolor='white')
    plt.close(fig)


def render_source():
    path=ROOT/'data/source/Basic.lean'
    lines=path.read_text(encoding='utf-8').splitlines()
    fig,ax=plt.subplots(figsize=(14.7,5.5),facecolor='#F8FAFC')
    ax.set_facecolor('#F8FAFC')
    ax.axis('off')
    fig.text(.045,.92,'Исходный Lean 4: энергетическая лемма из Physlib',fontsize=19,fontweight='bold',color=NAVY)
    fig.text(.045,.86,'Basic.lean, строки 554–560. Формулировка и доказательство разделены; это не псевдокод.',fontsize=11,color=GRAY)
    for i,num in enumerate(range(554,561)):
        text=lines[num-1].replace('\t','    ')
        color=BLUE if num<=556 else ORANGE
        fig.text(.055,.77-i*.083,f'{num}   {text}',fontfamily='DejaVu Sans Mono',fontsize=11.1,color=color)
    fig.text(.045,.08,'Синий — формулировка  ·  Оранжевый — доказательство',fontsize=11,color=GRAY)
    fig.savefig(FIG/'source_lean_code.png',dpi=165,facecolor='#F8FAFC')
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True,parents=True);FIG.mkdir(exist_ok=True,parents=True)
    model=PhyslibGraph.from_file(DATA,library='Physlib')
    stats=model.stats()
    save_json(OUT/'statistics.json',stats)
    focus_id=model.resolve(FOCUS)
    one=model.neighborhood(FOCUS,hops=1,direction='out',max_nodes=200)
    two=model.neighborhood(FOCUS,hops=2,direction='out',max_nodes=200)
    save_json(OUT/'query_1hop.json',one)
    save_json(OUT/'query_2hop.json',two)
    save_json(OUT/'agent_context_2hop.json',model.agent_context(FOCUS,hops=2,limit=60))
    save_json(OUT/'impact_of_energy.json',model.neighborhood(
        'Physlib.ClassicalMechanics.HarmonicOscillator.Basic::ClassicalMechanics.HarmonicOscillator.energy@204',
        hops=1,direction='in',max_nodes=150))
    model.to_graphml(OUT/'physlib.graphml')
    print('GraphML saved')
    rdf_stats=save_rdf(model,OUT/'physlib_ontology_data.ttl')
    save_json(OUT/'rdf_statistics.json',rdf_stats)
    print('RDF exported',rdf_stats)
    actual_onehop(model);render_source()
    from render_dot_context import main as render_dot
    render_dot()
    basic=ROOT/'data/source/Basic.lean'
    meta={"graph_json_sha256":hashlib.sha256(DATA.read_bytes()).hexdigest(),
          "original_lean_source_sha256":hashlib.sha256(basic.read_bytes()).hexdigest(),
          "reference_commit":model.commit,"core_scope":"Physlib only",
          "source_archive":"User provided seminar-physlib-kg.zip",
          "original_full_dataset":"28,558 nodes / 70,116 lexical edges (3 libraries)",
          "core_graph":"11,258 nodes / 27,413 lexical edges (Physlib)",
          "query_focus":FOCUS,"query_1hop_reachable":one['num_nodes'],
          "query_2hop_reachable":two['num_nodes'],"query_2hop_induced_edges":two['num_edges'],
          "lean_compilation":"not performed","evidence_type":"static lexical candidates",
          "jixia":"not run"}
    save_json(OUT/'run_manifest.json',meta)
    print('DONE',stats,'hops',one['num_nodes'],two['num_nodes'])

if __name__=='__main__':main()
