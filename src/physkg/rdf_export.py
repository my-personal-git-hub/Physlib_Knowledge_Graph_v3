"""SciLib-inspired *minimal* ontology projection and RDF materialization.

This is not an import/implementation of SciLib's official ontology, nor an OWL
reasoning claim. It projects our executable typed graph into an interoperable
RDF dataset (TBox + ABox) with reified candidate-edge provenance.
"""
from __future__ import annotations
from urllib.parse import quote
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, OWL, XSD, SKOS
from .model import PhyslibGraph, COMMIT

KG = Namespace("https://example.org/physkg/ontology#")
BASE = "https://example.org/physkg/" + COMMIT[:8] + "/"
ENTITY = Namespace(BASE + "entity/")
DOMAIN = Namespace(BASE + "domain/")
REP = Namespace(BASE + "representation/")
RESOURCE = Namespace(BASE + "resource/")
ASSERTION = Namespace(BASE + "assertion/")


KIND_CLASSES = {
    "theorem": "Theorem",
    "lemma": "Lemma",
    "def": "Definition",
    "abbrev": "Abbreviation",
    "axiom": "Axiom",
    "instance": "Instance",
    "structure": "Structure",
    "class": "LeanClass",
    "inductive": "Inductive",
}


def make_schema() -> Graph:
    graph = Graph()
    for prefix, namespace in [("kg",KG),("ent",ENTITY),("d",DOMAIN),("rep",REP),
                              ("res",RESOURCE),("ea",ASSERTION),("skos",SKOS)]:
        graph.bind(prefix,namespace)
    for cls in ["Entity", "Statement", "Definition", "Lemma", "Theorem", "Axiom", "Abbreviation",
                "Instance", "Structure", "LeanClass", "Inductive", "Domain", "Representation",
                "SourceResource", "DependencyAssertion"]:
        graph.add((KG[cls], RDF.type, OWL.Class))
    for cls in ["Statement","Definition","Instance","Structure","LeanClass","Inductive","Abbreviation"]:
        graph.add((KG[cls],RDFS.subClassOf,KG.Entity))
    for cls in ["Lemma","Theorem","Axiom"]:
        graph.add((KG[cls],RDFS.subClassOf,KG.Statement))
    for prop in ["usesInType","usesInValue","studiedIn","hasRepresentation","sourceResource",
                 "assertionSource","assertionTarget","assertionRelation","assertedBy"]:
        graph.add((KG[prop],RDF.type,OWL.ObjectProperty))
    for prop in ["leanName","fullyQualifiedName","sourceModule","sourceLine","sourceCommit",
                 "verificationStatus","extractionMethod","sourceUrl","documentation","sourceLibrary",
                 "assertionId","sourceArea"]:
        graph.add((KG[prop],RDF.type,OWL.DatatypeProperty))
    for prop in ["usesInType","usesInValue"]:
        graph.add((KG[prop],RDFS.domain,KG.Entity))
        graph.add((KG[prop],RDFS.range,KG.Entity))
    graph.add((KG.studiedIn,RDFS.domain,KG.Entity))
    graph.add((KG.studiedIn,RDFS.range,KG.Domain))
    graph.add((KG.hasRepresentation,RDFS.range,KG.Representation))
    graph.add((KG.usesInType,RDFS.comment,Literal("Candidate lexical reference in the declaration type/signature; not elaborator-verified")))
    graph.add((KG.usesInValue,RDFS.comment,Literal("Candidate lexical reference in declaration body/proof; not elaborator-verified")))
    graph.add((KG.Domain,RDFS.comment,Literal("Path-derived subject grouping; no scientific topic classifier was run")))
    return graph


def uri_for_node(node: dict) -> URIRef:
    return ENTITY[quote(node["uid"],safe="")]


def domain_uri(path: str) -> URIRef:
    return DOMAIN[quote(path,safe="")]


def resource_uri(module: str) -> URIRef:
    return RESOURCE[quote(module,safe="")]


def make_rdf(model: PhyslibGraph, max_nodes: int | None = None, include_assertions: bool = True) -> Graph:
    rdf = make_schema()
    selected = sorted(model.id_to_node.values(),key=lambda n:n["id"])
    if max_nodes is not None:
        selected = selected[:max_nodes]
    subset = {n["id"] for n in selected}
    encountered = set()
    for node in selected:
        entity=uri_for_node(node)
        rdf.add((entity,RDF.type,KG[KIND_CLASSES.get(node["kind"],"Entity")]))
        rdf.add((entity,KG.leanName,Literal(node["name"])))
        rdf.add((entity,KG.fullyQualifiedName,Literal(node["full_name"])))
        rdf.add((entity,KG.sourceModule,Literal(node["module"])))
        rdf.add((entity,KG.sourceLine,Literal(node["line"],datatype=XSD.integer)))
        rdf.add((entity,KG.sourceCommit,Literal(COMMIT)))
        rdf.add((entity,KG.verificationStatus,Literal("candidate_lexical")))
        rdf.add((entity,KG.sourceLibrary,Literal(node["library"])))
        if node.get("doc"):
            rdf.add((entity,KG.documentation,Literal(node["doc"])))
        hierarchy=node["domain"].split(".")
        for j in range(1,len(hierarchy)+1):
            path=".".join(hierarchy[:j]); category=domain_uri(path)
            if path not in encountered:
                rdf.add((category,RDF.type,KG.Domain))
                rdf.add((category,RDFS.label,Literal(hierarchy[j-1])))
                rdf.add((category,KG.extractionMethod,Literal("directory_taxonomy")))
                if j>1: rdf.add((category,SKOS.broader,domain_uri(".".join(hierarchy[:j-1]))))
                encountered.add(path)
        rdf.add((entity,KG.studiedIn,domain_uri(node["domain"])))
        rep=REP[quote(node["uid"],safe="") + "/lean"]
        source=resource_uri(node["module"])
        rdf.add((entity,KG.hasRepresentation,rep))
        rdf.add((rep,RDF.type,KG.Representation))
        rdf.add((rep,KG.sourceResource,source))
        rdf.add((rep,KG.sourceLine,Literal(node["line"],datatype=XSD.integer)))
        rdf.add((source,RDF.type,KG.SourceResource))
        rdf.add((source,KG.sourceModule,Literal(node["module"])))
        url = f"https://github.com/leanprover-community/physlib/blob/{COMMIT}/{node['module'].replace('.', '/')}.lean"
        rdf.add((source,KG.sourceUrl,Literal(url)))
        rdf.add((source,KG.sourceCommit,Literal(COMMIT)))

    for src,dst,role in sorted(model.graph.edges(keys=True)):
        if src not in subset or dst not in subset: continue
        srcuri=uri_for_node(model.id_to_node[src]); dsturi=uri_for_node(model.id_to_node[dst])
        rdf.add((srcuri,KG[role],dsturi))
        if include_assertions:
            evidence = ASSERTION[f"{src}-{dst}-{role}"]
            rdf.add((evidence,RDF.type,KG.DependencyAssertion))
            rdf.add((evidence,KG.assertionSource,srcuri))
            rdf.add((evidence,KG.assertionTarget,dsturi))
            rdf.add((evidence,KG.assertionRelation,KG[role]))
            rdf.add((evidence,KG.verificationStatus,Literal("candidate_lexical")))
            rdf.add((evidence,KG.extractionMethod,Literal("original_build_graph.py")))
            rdf.add((evidence,KG.sourceCommit,Literal(COMMIT)))
    return rdf


def save_rdf(model: PhyslibGraph, output: str | Path, max_nodes: int | None = None,
             include_assertions: bool = True) -> dict:
    rdf=make_rdf(model,max_nodes=max_nodes,include_assertions=include_assertions)
    path=Path(output);path.parent.mkdir(parents=True,exist_ok=True)
    rdf.serialize(destination=str(path),format="turtle")
    return {"triples":len(rdf),"file":str(path),"note":"Provenance-bearing lexical candidates. No inference/Lean verification."}
