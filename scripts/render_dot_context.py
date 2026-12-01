"""Readable Graphviz layout of *the computed graph* with actual node names."""
from pathlib import Path
import sys
import pydot
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from physkg import PhyslibGraph

FOCUS='Physlib.ClassicalMechanics.HarmonicOscillator.Basic::ClassicalMechanics.HarmonicOscillator.energy_conservation_of_equationOfMotion@554'

def main():
    kg=PhyslibGraph.from_file(ROOT/'data/source/graph.json')
    sub=kg.neighborhood(FOCUS,hops=2,max_nodes=200)
    G=pydot.Dot(graph_type='digraph',rankdir='LR',nodesep='0.60',ranksep='1.0',
        fontname='DejaVu Sans',splines='polyline',pad='0.3',overlap='false',
        bgcolor='white',outputorder='edgesfirst')
    node_ids={node['uid']:str(i) for i,node in enumerate(sub['nodes'])}
    for node in sub['nodes']:
        name=node['name']
        if len(name)>28:
            name=name[:28]+'...'
        fill='#1B2C48' if node['depth']==0 else '#D5E8F4' if node['depth']==1 else '#F2F5F8'
        font='#FFFFFF' if node['depth']==0 else '#223B55'
        G.add_node(pydot.Node(node_ids[node['uid']],label=name,shape='box',style='rounded,filled',
                        fillcolor=fill,fontcolor=font,fontsize='13',fontname='DejaVu Sans',
                        color='#91B1C7',penwidth='1.2',margin='0.14,0.10'))
    for e in sub['edges']:
        color='#2E6F9F' if e['relation']=='usesInType' else '#C4773C'
        G.add_edge(pydot.Edge(node_ids[e['source']],node_ids[e['target']],color=color,
                              penwidth='1.6',arrowsize='.6'))
    out=ROOT/'figures'/'context_2hop_readable.png'
    G.write_png(str(out))
    print(out)
if __name__=='__main__':main()
