"""Run with pytest -q. Semantic correctness beyond source-level sampling is NOT asserted."""
from pathlib import Path
import json
import networkx as nx
import pytest
from rdflib.namespace import RDF
from physkg import PhyslibGraph, GraphQueryError
from physkg.rdf_export import make_rdf, KG, uri_for_node
from physkg.agent_tool import invoke

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/source/graph.json'
FOCUS='Physlib.ClassicalMechanics.HarmonicOscillator.Basic::ClassicalMechanics.HarmonicOscillator.energy_conservation_of_equationOfMotion@554'

@pytest.fixture(scope='module')
def m():return PhyslibGraph.from_file(DATA)


def test_counts_and_scope_are_real_and_separate(m):
    s=m.stats()
    assert s['nodes']==11258 and s['edges']==27413
    assert s['edges_by_role']=={'usesInType':12735,'usesInValue':14678}
    assert s['connected_nodes']+s['isolated_nodes']==11258
    assert s['modules']==646


def test_ambiguous_name_does_not_silently_pick_a_declaration(m):
    with pytest.raises(GraphQueryError,match='Ambiguous'):
        m.resolve('energy_conservation_of_equationOfMotion')
    assert m.resolve(FOCUS)==725


def test_real_lean_source_line_and_control_edges(m):
    lines=(ROOT/'data/source/Basic.lean').read_text(encoding='utf-8').splitlines()
    assert 'lemma energy_conservation_of_equationOfMotion ' in lines[553]
    assert 'S.EquationOfMotion' in lines[555] and 'S.energy' in lines[555]
    assert 'equationOfMotion_iff_newtons_2nd_law' in lines[556]
    assert 'energy_deriv' in lines[558]
    assert 'force_eq_linear' in lines[559]
    got={(e['relation'],e['target_name']) for e in m.edges_of(FOCUS)}
    expected={('usesInType','EquationOfMotion'),('usesInType','energy'),
              ('usesInValue','equationOfMotion_iff_newtons_2nd_law'),
              ('usesInValue','energy_deriv'),('usesInValue','force_eq_linear')}
    assert got==expected


def test_directed_and_typed_queries(m):
    assert len(m.edges_of(FOCUS,'usesInType'))==2
    assert len(m.edges_of(FOCUS,'usesInValue'))==3
    assert len(m.edges_of(FOCUS,direction='out'))==5
    out=m.neighborhood(FOCUS,hops=2,max_nodes=100)
    assert out['num_nodes']==15 and out['num_edges']==29 and not out['truncated']
    assert m.neighborhood(FOCUS,hops=1,max_nodes=100)['num_nodes']==6
    assert m.neighborhood(FOCUS,hops=2,max_nodes=8)['truncated']


def test_path_queries_and_direction(m):
    target='Physlib.ClassicalMechanics.HarmonicOscillator.Basic::ClassicalMechanics.HarmonicOscillator.energy@204'
    p=m.dependency_path(FOCUS,target)
    assert p['found'] and p['length']==1
    assert not m.dependency_path(target,FOCUS)['found']


def test_agent_tool_context_is_usable_and_honest(m):
    req={'action':'premises','node':FOCUS,'hops':1}
    context=invoke(m,req)
    assert context['schema_version']=='physkg-agent-context-1.0'
    assert len(context['context_nodes'])==6
    assert all('source_url' in x for x in context['context_nodes'])
    assert all(e['status']=='candidate_lexical' for e in context['typed_dependencies'])
    assert context['extraction_status']=='lexical_candidates_not_kernel_verified'


def test_rdf_contains_classes_edges_and_reified_provenance(m):
    rdf=make_rdf(m)
    center=m.id_to_node[m.resolve(FOCUS)]
    uri=uri_for_node(center)
    assert (uri,RDF.type,KG.Lemma) in rdf
    assert len(list(rdf.triples((uri,KG.usesInType,None))))==2
    assert len(list(rdf.triples((uri,KG.usesInValue,None))))==3
    assertions=set(rdf.subjects(RDF.type,KG.DependencyAssertion))
    assert len(assertions)==27413
    assert all((a,KG.verificationStatus,None) in rdf for a in list(assertions)[:6])


def test_exported_graphml_roundtrip():
    file=ROOT/'outputs/physlib.graphml'
    assert file.exists()
    g=nx.read_graphml(file,force_multigraph=True)
    assert g.number_of_nodes()==11258 and g.number_of_edges()==27413
    assert set(d['relation'] for _,_,d in g.edges(data=True))=={'usesInType','usesInValue'}


def test_rdf_sparql_is_executable():
    from rdflib import Graph
    ttl=ROOT/'outputs/physlib_ontology_data.ttl'
    rdf=Graph().parse(str(ttl),format='turtle')
    q=(ROOT/'queries/02_premises_for_oscillator.rq').read_text()
    rows=list(rdf.query(q))
    assert len(rows)==5
    rows2=list(rdf.query((ROOT/'queries/03_unverified_assertions.rq').read_text()))
    assert int(rows2[0][0])==27413


def test_error_and_typed_edge_validation():
    with pytest.raises(ValueError,match='Unknown relation'):
        PhyslibGraph({'nodes':[{'id':0,'library':'Physlib','name':'a','kind':'def',
              'module':'Physlib.Test','namespace':'','line':1,'area':'Test','domain':'Physlib.Test'},
             {'id':1,'library':'Physlib','name':'b','kind':'def',
              'module':'Physlib.Test','namespace':'','line':2,'area':'Test','domain':'Physlib.Test'}],
            'edges':[{'src':0,'dst':1,'role':'usesInInvented'}]})


def test_independent_full_lean_source_rebuild_matches_original_canonical_graph():
    import sys
    sys.path.insert(0,str(ROOT/'scripts'))
    from verify_rebuild import compare
    original=json.loads(DATA.read_text(encoding='utf-8'))
    rebuilt=json.loads((ROOT/'out/graph.json').read_text(encoding='utf-8'))
    comparison=compare(original,rebuilt)
    assert comparison['baseline_nodes']==comparison['rebuilt_nodes']==11258
    assert comparison['baseline_edges']==comparison['rebuilt_edges']==27413
    assert comparison['same_node_set']
    assert comparison['same_typed_edge_set']
