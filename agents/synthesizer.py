from typing import Dict
from langchain_core.messages import SystemMessage
from langchain_core.language_models.chat_models import BaseChatModel
from schemas import ScoutState

def create_synthesis_node(llm: BaseChatModel):
    def synthesis_node(state: ScoutState) -> Dict:
        filtered = state["filtered_results"]
        plan = state["plan"]

        context_data = "\n".join([
            f"- [{f.hit.database}] {f.hit.accession_id} | {f.hit.title} | Relevance: {f.relevance_score}%\n  Context: {f.hit.description}\n  Rationale: {f.reasoning}\n  Link: {f.hit.url}"
            for f in filtered
        ])

        prompt = f"""You are the Evidence Synthesis Agent for Bio Database Scout.
User Research Query: "{state['user_query']}"
Extracted Biological Entities: {plan.identified_entities}
Synonyms / Expansions Used: {plan.expanded_terms}

Filtered Verified Hits:
{context_data}

Generate a clear biological research dossier:
1. Executive Summary: Synthesis of findings related to the query across omics levels.
2. Cross-Database Entity Matrix: Grouping datasets by category (Genomics, Transcriptomics, Proteomics, Pathways, Taxonomy).
3. Primary Studies & Datasets Table: Include Accession, Database, Relevance, and Direct URLs.
4. Suggested Next Research Angles: Recommendations for orthogonal databases or specific follow-up assays."""

        response = llm.invoke([SystemMessage(content=prompt)])
        return {"final_report": response.content}

    return synthesis_node