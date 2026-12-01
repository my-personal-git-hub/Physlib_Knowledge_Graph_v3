"""Command-line graph queries for humans and agent integrations."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .model import PhyslibGraph, GraphQueryError
from .rdf_export import save_rdf

DEFAULT_GRAPH = "data/source/graph.json"

def main() -> None:
    p=argparse.ArgumentParser(prog="physkg",description="Typed graph, query engine, and RDF/GraphML exporters")
    p.add_argument("--graph",default=DEFAULT_GRAPH,help="Path to original extracted graph.json")
    p.add_argument("--library",default="Physlib",choices=["Physlib","PhyslibAlpha","QuantumInfo","all"])
    q=p.add_subparsers(dest="action",required=True)
    q.add_parser("stats")
    find=q.add_parser("find",help="Find declaration names, disambiguate by UID")
    find.add_argument("query")
    for cmd in ["dependencies","impact","agent-context"]:
        sub=q.add_parser(cmd)
        sub.add_argument("node",help="Full UID or numeric original ID; short name only when unambiguous")
        sub.add_argument("--hops",type=int,default=1)
        sub.add_argument("--limit",type=int,default=100)
        if cmd!="agent-context":sub.add_argument("--role",choices=["usesInType","usesInValue"])
    sub=q.add_parser("path",help="Directed shortest path A -> ... -> B")
    sub.add_argument("source");sub.add_argument("target")
    out=q.add_parser("export-graphml")
    out.add_argument("file")
    rdf=q.add_parser("export-rdf")
    rdf.add_argument("file");rdf.add_argument("--max-nodes",type=int)
    args=p.parse_args()
    try:
        model=PhyslibGraph.from_file(args.graph,library=args.library)
        if args.action=="stats": result=model.stats()
        elif args.action=="find": result=model.find(args.query)
        elif args.action=="dependencies": result=model.neighborhood(args.node,hops=args.hops,
            direction="out",relation=args.role,max_nodes=args.limit)
        elif args.action=="impact": result=model.neighborhood(args.node,hops=args.hops,
            direction="in",relation=args.role,max_nodes=args.limit)
        elif args.action=="agent-context": result=model.agent_context(args.node,hops=args.hops,limit=args.limit)
        elif args.action=="path":result=model.dependency_path(args.source,args.target)
        elif args.action=="export-graphml":
            model.to_graphml(args.file);result={"file":args.file,"nodes":model.graph.number_of_nodes(),
                                                     "edges":model.graph.number_of_edges()}
        elif args.action=="export-rdf":result=save_rdf(model,args.file,max_nodes=args.max_nodes)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (GraphQueryError,ValueError,FileNotFoundError) as exc:
        p.error(str(exc))

if __name__=="__main__":main()
