from langgraph.graph import StateGraph, START, END
from langchain_core.language_models.chat_models import BaseChatModel
from schemas import ScoutState
from agents.planner import create_planner_node
from agents.retriever import retrieval_node
from agents.filter import create_filtering_node
from agents.synthesizer import create_synthesis_node

def create_scout_graph(llm: BaseChatModel):
    planner_node = create_planner_node(llm)
    filtering_node = create_filtering_node(llm)
    synthesis_node = create_synthesis_node(llm)

    workflow = StateGraph(ScoutState)
    workflow.add_node("planner", planner_node)
    workflow.add_node("retriever", retrieval_node)
    workflow.add_node("filter", filtering_node)
    workflow.add_node("synthesizer", synthesis_node)

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "retriever")
    workflow.add_edge("retriever", "filter")
    workflow.add_edge("filter", "synthesizer")
    workflow.add_edge("synthesizer", END)

    return workflow.compile()