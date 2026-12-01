"""Typed, directed, version-pinned dependency graph of Lean declarations.

G = (V,E,s,t,tau,alpha) where E contains separate typed directed edges.
Raw source is a previous lexical extraction. It is NOT a Lean-validated graph.
"""
from __future__ import annotations
from collections import Counter, deque
from pathlib import Path
from typing import Any
import json
import networkx as nx

RELATIONS = frozenset({"usesInType", "usesInValue"})
COMMIT = "89365c87643c000fa95262a07a9cf8498afef719"
REPOSITORY = "https://github.com/leanprover-community/physlib"


class GraphQueryError(ValueError):
    """Invalid or ambiguous graph query."""


class PhyslibGraph:
    """Materialized executable graph. Frontends/serializers are projections, not the graph."""

    def __init__(self, raw: dict, library: str = "Physlib"):
        if not isinstance(raw.get("nodes"), list) or not isinstance(raw.get("edges"), list):
            raise ValueError("Expected raw extraction with 'nodes' and 'edges' lists")
        self.library = library
        self.commit = COMMIT
        self.graph = nx.MultiDiGraph()
        self.id_to_node: dict[int, dict] = {}
        self.name_to_ids: dict[str, list[int]] = {}
        self.unique_to_id: dict[str, int] = {}

        for node in raw["nodes"]:
            if library != "all" and node.get("library") != library:
                continue
            nid = node["id"]
            if nid in self.id_to_node:
                raise ValueError(f"Duplicate vertex ID: {nid}")
            kind = str(node.get("kind", ""))
            full_name = ".".join(filter(None, [node.get("namespace", ""), node["name"]]))
            uid = f"{node['module']}::{full_name}@{node['line']}"
            if uid in self.unique_to_id:
                raise ValueError(f"Duplicate identity {uid}")
            record = dict(node)
            record["uid"] = uid
            record["full_name"] = full_name
            record["semantic_status"] = "unverified_lexical_extraction"
            self.id_to_node[nid] = record
            self.unique_to_id[uid] = nid
            self.name_to_ids.setdefault(node["name"], []).append(nid)
            self.graph.add_node(nid, **record)

        for edge in raw["edges"]:
            src, dst, role = edge["src"], edge["dst"], edge["role"]
            if src not in self.id_to_node or dst not in self.id_to_node:
                continue  # induced subgraph for named source library
            if role not in RELATIONS:
                raise ValueError(f"Unknown relation {role}")
            if self.graph.has_edge(src, dst, role):
                raise ValueError(f"Duplicate typed edge {src} -> {dst} [{role}]")
            self.graph.add_edge(src, dst, key=role, role=role,
                verification_status="candidate_lexical", method="source_lexer")

    @classmethod
    def from_file(cls, path: str | Path, library: str = "Physlib") -> "PhyslibGraph":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")), library=library)

    def find(self, fragment: str, limit: int = 30) -> list[dict]:
        needle = fragment.strip().casefold()
        if not needle:
            return []
        matches = [n for n in self.id_to_node.values()
                   if needle in n["name"].casefold() or needle in n["uid"].casefold()]
        matches.sort(key=lambda n: (n["name"].casefold() != needle,
                                    n["name"].casefold(), n["module"], n["line"]))
        return matches[:limit]

    def resolve(self, identifier: str | int) -> int:
        if isinstance(identifier, int):
            if identifier not in self.id_to_node: raise GraphQueryError(f"Unknown id: {identifier}")
            return identifier
        if identifier.isdigit() and int(identifier) in self.id_to_node:
            return int(identifier)
        if identifier in self.unique_to_id:
            return self.unique_to_id[identifier]
        candidates = self.name_to_ids.get(identifier, [])
        if len(candidates) == 1: return candidates[0]
        if not candidates:
            matches = self.find(identifier)
            if len(matches) == 1: return matches[0]["id"]
            raise GraphQueryError(f"Unknown or underspecified name '{identifier}'; matches: " +
                                  ", ".join(x["uid"] for x in matches[:6]))
        raise GraphQueryError(f"Ambiguous name '{identifier}': " +
                              "; ".join(self.id_to_node[n]["uid"] for n in candidates[:8]))

    def stats(self) -> dict[str, Any]:
        rel = Counter(d["role"] for _, _, d in self.graph.edges(data=True))
        kinds = Counter(node["kind"] for node in self.id_to_node.values())
        connected = sum(1 for n in self.graph if self.graph.degree(n) > 0)
        return {
            "library": self.library,
            "source_commit": self.commit,
            "extraction_method": "static_lexical_not_lean_elaborated",
            "nodes": self.graph.number_of_nodes(),
            "edges": self.graph.number_of_edges(),
            "edges_by_role": dict(sorted(rel.items())),
            "kinds": dict(sorted(kinds.items())),
            "connected_nodes": connected,
            "isolated_nodes": self.graph.number_of_nodes() - connected,
            "modules": len({x["module"] for x in self.id_to_node.values()}),
            "top_level_areas": len({x["area"] for x in self.id_to_node.values()}),
            "note": "Counts are structural. Neither edge precision nor semantic validity was measured.",
        }

    def _edge_info(self, src: int, dst: int, role: str, depth: int = 1) -> dict:
        source, target = self.id_to_node[src], self.id_to_node[dst]
        return {
            "source": source["uid"], "source_name": source["name"],
            "target": target["uid"], "target_name": target["name"],
            "relation": role, "hop": depth,
            "source_file": source["module"].replace(".", "/") + ".lean",
            "source_declaration_line": source["line"],
            "status": "candidate_lexical",
        }

    def edges_of(self, identifier: str | int, relation: str | None = None,
                 direction: str = "out") -> list[dict]:
        if relation is not None and relation not in RELATIONS:
            raise GraphQueryError(f"Unsupported relation: {relation}")
        if direction not in {"out", "in"}:
            raise GraphQueryError("direction must be 'out' or 'in'")
        nid = self.resolve(identifier)
        if direction == "out":
            items = ((nid, v, d["role"]) for _, v, _, d in self.graph.out_edges(nid, keys=True, data=True))
        else:
            items = ((u, nid, d["role"]) for u, _, _, d in self.graph.in_edges(nid, keys=True, data=True))
        return sorted([self._edge_info(src, dst, role) for src, dst, role in items
                       if relation is None or role == relation],
                      key=lambda d: (d["relation"], d["source"], d["target"]))

    def neighborhood(self, identifier: str | int, hops: int = 1, direction: str = "out",
                     relation: str | None = None, max_nodes: int = 500) -> dict[str, Any]:
        """Deterministic k-hop directed traversal, with explicit truncation indicator."""
        if not (0 <= hops <= 4): raise GraphQueryError("hops must be 0..4")
        if max_nodes < 1: raise GraphQueryError("max_nodes must be >= 1")
        if direction not in {"out", "in"}: raise GraphQueryError("direction must be out or in")
        if relation is not None and relation not in RELATIONS: raise GraphQueryError("Unknown role")
        start = self.resolve(identifier)
        seen: dict[int, int] = {start: 0}
        q = deque([start])
        truncated = False
        while q:
            u = q.popleft()
            depth = seen[u]
            if depth >= hops: continue
            if direction == "out":
                arr = [(v, d["role"]) for _, v, _, d in self.graph.out_edges(u, keys=True, data=True)]
            else:
                arr = [(v, d["role"]) for v, _, _, d in self.graph.in_edges(u, keys=True, data=True)]
            arr.sort(key=lambda x: (x[1], self.id_to_node[x[0]]["uid"]))
            for v, role in arr:
                if relation is not None and relation != role: continue
                if v in seen: continue
                if len(seen) >= max_nodes:
                    truncated = True
                    continue
                seen[v] = depth + 1
                q.append(v)
        selected = set(seen)
        links = [self._edge_info(src, dst, key, min(seen[src],seen[dst])+1)
                 for src, dst, key in self.graph.edges(keys=True)
                 if src in selected and dst in selected and (relation is None or key == relation)]
        links.sort(key=lambda x: (x["source"], x["target"], x["relation"]))
        nodes = [dict(self.id_to_node[n], depth=seen[n]) for n in sorted(selected,key=lambda i:(seen[i],self.id_to_node[i]["uid"]))]
        return {"focus": self.id_to_node[start]["uid"],"hops":hops,"direction":direction,
                "relation":relation,"truncated":truncated,"nodes":nodes,"edges":links,
                "num_nodes":len(nodes),"num_edges":len(links)}

    def dependency_path(self, source: str | int, target: str | int,
                        relation: str | None = None) -> dict:
        u,v = self.resolve(source),self.resolve(target)
        if relation is None:
            sub=nx.DiGraph(self.graph)
        else:
            if relation not in RELATIONS: raise GraphQueryError('Unknown role')
            sub=nx.DiGraph()
            sub.add_nodes_from(self.graph.nodes)
            sub.add_edges_from((x,y) for x,y,k in self.graph.edges(keys=True) if k==relation)
        try: path=nx.shortest_path(sub,u,v)
        except nx.NetworkXNoPath:
            return {"found":False,"start":self.id_to_node[u]["uid"],"end":self.id_to_node[v]["uid"]}
        edges=[]
        for a,b in zip(path,path[1:]):
            roles=sorted(self.graph[a][b])
            if relation is not None: roles=[relation]
            edges.extend(self._edge_info(a,b,r) for r in roles)
        return {"found":True,"length":len(path)-1,
                "nodes":[self.id_to_node[x]["uid"] for x in path],"edges":edges}

    def agent_context(self, identifier: str | int, hops: int = 1, limit: int = 60) -> dict:
        """Retrieval-ready typed dependency context; evidence status is mandatory."""
        focus=self.resolve(identifier)
        ng=self.neighborhood(focus,hops=hops,direction="out",max_nodes=limit)
        by_uid={n["uid"]:n for n in ng["nodes"]}
        return {
            "schema_version":"physkg-agent-context-1.0",
            "query_uid":self.id_to_node[focus]["uid"],
            "query_name":self.id_to_node[focus]["name"],
            "source_commit":self.commit,
            "source_library":"Physlib",
            "extraction_status":"lexical_candidates_not_kernel_verified",
            "context_nodes":[{
                "uid":n["uid"],"name":n["name"],"kind":n["kind"],"domain":n["domain"],
                "module":n["module"],"line":n["line"],"doc":n.get("doc", ""),
                "source_url":f"{REPOSITORY}/blob/{self.commit}/{n['module'].replace('.', '/')}.lean#L{n['line']}",
                "hop":n["depth"],
            } for n in ng["nodes"]],
            "typed_dependencies":ng["edges"],
            "truncated":ng["truncated"],
            "rule":"Use the retrieved references as candidate navigational hints, not verified premises.",
        }

    def to_graphml(self, path: str | Path) -> None:
        graph=nx.MultiDiGraph()
        for n,data in self.graph.nodes(data=True):
            graph.add_node(data["uid"], label=data["name"], kind=data["kind"],
                namespace=data.get("namespace", ""), module=data["module"],
                area=data["area"], domain=data["domain"], line=data["line"],
                lexical_status="unverified")
        for u,v,key in self.graph.edges(keys=True):
            graph.add_edge(self.id_to_node[u]["uid"], self.id_to_node[v]["uid"],
                           key=key, relation=key, lexical_status="candidate")
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        nx.write_graphml(graph, path, infer_numeric_types=True)
