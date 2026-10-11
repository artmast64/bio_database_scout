from typing import List, Dict, Any, Optional, Annotated
import operator
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

class DatasetHit(BaseModel):
    database: str
    accession_id: str
    title: str
    description: str
    url: str
    organism: Optional[str] = "N/A"
    metadata: Dict[str, Any] = Field(default_factory=dict)

class SearchInstruction(BaseModel):
    database_name: str = Field(description="Exact database name from registry")
    search_query: str = Field(description="Expanded search term tailored for this database")

class SearchPlan(BaseModel):
    identified_entities: List[str] = Field(description="Target genes, pathways, conditions, or taxa")
    expanded_terms: List[str] = Field(description="Synonyms, aliases, and related ontology concepts")
    instructions: List[SearchInstruction] = Field(description="Targeted queries per database")

class FilteredDatasetHit(BaseModel):
    hit: DatasetHit
    relevance_score: int = Field(description="Relevance score 0 to 100")
    reasoning: str = Field(description="Brief justification for score")

class BatchRelevanceEvaluation(BaseModel):
    relevance_scores: List[int] = Field(description="Relevance score 0-100 per entry")
    reasons: List[str] = Field(description="Rationale for each score")

class ScoutState(TypedDict):
    user_query: str
    plan: SearchPlan
    raw_results: Annotated[List[DatasetHit], operator.add]
    filtered_results: List[FilteredDatasetHit]
    final_report: str