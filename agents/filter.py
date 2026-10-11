from typing import Dict
from langchain_core.messages import SystemMessage
from langchain_core.language_models.chat_models import BaseChatModel
from schemas import ScoutState, FilteredDatasetHit, BatchRelevanceEvaluation

def create_filtering_node(llm: BaseChatModel):
    def filtering_node(state: ScoutState) -> Dict:
        raw_hits = state["raw_results"]
        if not raw_hits:
            return {"filtered_results": []}

        hit_contexts = [
            f"ID: {i} | DB: {h.database} | Accession: {h.accession_id} | Title: {h.title} | Desc: {h.description}"
            for i, h in enumerate(raw_hits)
        ]

        prompt = f"""You are the Dataset Filtering Agent.
Original User Intent: "{state['user_query']}"

Evaluate each retrieved biological entry. Assign an integer relevance score (0-100) and rationale.
Retain entries with score >= 50.

Entries:
{chr(10).join(hit_contexts)}"""

        eval_llm = llm.with_structured_output(BatchRelevanceEvaluation)
        evals = eval_llm.invoke([SystemMessage(content=prompt)])

        filtered = []
        for idx, hit in enumerate(raw_hits):
            score = evals.relevance_scores[idx] if idx < len(evals.relevance_scores) else 50
            reason = evals.reasons[idx] if idx < len(evals.reasons) else "Evaluated"
            if score >= 50:
                filtered.append(FilteredDatasetHit(
                    hit=hit,
                    relevance_score=score,
                    reasoning=reason
                ))
        return {"filtered_results": filtered}

    return filtering_node