from typing import Dict
from schemas import ScoutState
from databases import ADAPTER_REGISTRY

def retrieval_node(state: ScoutState) -> Dict:
    plan = state["plan"]
    results = []
    for instr in plan.instructions:
        adapter = ADAPTER_REGISTRY.get(instr.database_name)
        if adapter:
            hits = adapter.search(query=instr.search_query, limit=4)
            results.extend(hits)
    return {"raw_results": results}