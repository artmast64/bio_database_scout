from typing import Dict
from langchain_core.messages import SystemMessage
from langchain_core.language_models.chat_models import BaseChatModel
from schemas import ScoutState, SearchPlan
from databases import ADAPTER_REGISTRY

def create_planner_node(llm: BaseChatModel):
    def planner_node(state: ScoutState) -> Dict:
        available_dbs = list(ADAPTER_REGISTRY.keys())
        prompt = f"""You are the Query & Planning Agent for Bio Database Scout.
Analyze the user's research topic: "{state['user_query']}".

Tasks:
1. Extract key biological entities (genes, conditions, organisms, phenotypes).
2. Generate biological synonyms, aliases, and ontology expansions (e.g., TP53 -> tumor protein p53, LFS).
3. Select relevant databases from the available list: {available_dbs}.
4. Provide customized search strings for each selected database.

Output the result adhering strictly to the structured schema."""

        structured_llm = llm.with_structured_output(SearchPlan)
        plan = structured_llm.invoke([SystemMessage(content=prompt)])
        return {"plan": plan, "raw_results": []}

    return planner_node