import re
from typing import Any, Dict
from langchain_core.messages import HumanMessage
from langchain_core.language_models.chat_models import BaseChatModel
from schemas import ScoutState

def _content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []
        for block in content:
            if isinstance(block, str):
                text_parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                text = block.get("text")
                if isinstance(text, str):
                    text_parts.append(text)
        text = "\n".join(text_parts)
        if text.strip():
            return text

    raise ValueError("Synthesis model returned no text content.")


def _normalize_line_breaks(text: str) -> str:
    return re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)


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

        response = llm.invoke([HumanMessage(content=prompt)])
        return {"final_report": _normalize_line_breaks(_content_to_text(response.content))}

    return synthesis_node