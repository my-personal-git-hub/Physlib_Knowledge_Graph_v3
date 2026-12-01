"""Verify independent source-level extraction against the supplied saved baseline.

Integer node IDs are traversal-order artifacts, NOT globally persistent identifiers.
Comparison therefore uses canonical (module, namespace, name, line) identities.
"""
from __future__ import annotations
import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def canonical(graph: dict, library: str | None = None) -> tuple[set[tuple], set[tuple]]:
    nodes = [n for n in graph['nodes'] if library is None or n['library'] == library]
    names = {n['id']: (n['module'], n['namespace'], n['name'], n['line']) for n in nodes}
    return set(names.values()), {
        (names[e['src']], names[e['dst']], e['role'])
        for e in graph['edges'] if e['src'] in names and e['dst'] in names
    }


def compare(original: dict, rebuilt: dict) -> dict:
    base_nodes, base_edges = canonical(original, library='Physlib')
    new_nodes, new_edges = canonical(rebuilt, library='Physlib')
    return {
        'comparison_method': 'canonical module, namespace, declaration name, source line, typed edge',
        'scope': 'Physlib (not PhyslibAlpha or QuantumInfo)',
        'baseline_nodes': len(base_nodes),
        'rebuilt_nodes': len(new_nodes),
        'baseline_edges': len(base_edges),
        'rebuilt_edges': len(new_edges),
        'same_node_set': base_nodes == new_nodes,
        'same_typed_edge_set': base_edges == new_edges,
        'baseline_only_nodes': len(base_nodes - new_nodes),
        'rebuilt_only_nodes': len(new_nodes - base_nodes),
        'baseline_only_edges': len(base_edges - new_edges),
        'rebuilt_only_edges': len(new_edges - base_edges),
        'warning': 'Agreement proves reproduction of the same lexical extractor, not semantic correctness or Lean verification. Original integer IDs depend on traversal order.',
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--baseline', type=Path, default=ROOT/'data/source/graph.json')
    p.add_argument('--rebuilt', type=Path, default=ROOT/'out/graph.json')
    p.add_argument('--out', type=Path, default=ROOT/'outputs/rebuild_comparison.json')
    a=p.parse_args()
    result=compare(json.loads(a.baseline.read_text(encoding='utf-8')),
                   json.loads(a.rebuilt.read_text(encoding='utf-8')))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if not(result['same_node_set'] and result['same_typed_edge_set']):
        raise SystemExit(1)


if __name__=='__main__':main()
