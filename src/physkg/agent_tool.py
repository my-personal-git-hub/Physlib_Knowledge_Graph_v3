"""Minimal standard I/O tool adapter for agents, no external framework required.

Request: {"action":"premises","node":"<full UID>","hops":2}
Response: structured JSON with candidate status and traceable source URLs.
"""
import json
import sys
from pathlib import Path
from .model import PhyslibGraph


def invoke(model: PhyslibGraph, request: dict) -> dict:
    if request.get("action") != "premises":
        return {"error":"Unsupported action; use premises"}
    return model.agent_context(request["node"],hops=int(request.get("hops",1)),
                               limit=int(request.get("limit",60)))


def main() -> None:
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path('data/source/graph.json')
    model=PhyslibGraph.from_file(path)
    for line in sys.stdin:
        if not line.strip(): continue
        try:
            request=json.loads(line)
            answer=invoke(model,request)
        except Exception as error:
            answer={"error":str(error)}
        print(json.dumps(answer,ensure_ascii=False),flush=True)

if __name__=="__main__":main()
