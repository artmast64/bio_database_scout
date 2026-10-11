import streamlit as st
import pandas as pd
from agents import create_scout_graph
from databases import ADAPTER_REGISTRY

st.set_page_config(page_title="Bio Database Scout", page_icon="🧬", layout="wide")

with st.sidebar:
    st.title("⚙️ Scout Configuration")
    provider = st.selectbox("LLM Provider", ["OpenAI", "Anthropic", "Google Gemini"])
    api_key = st.text_input(f"{provider} API Key", type="password")

    st.markdown("---")
    st.subheader("Active Databases")
    for name, adapter in ADAPTER_REGISTRY.items():
        st.markdown(f"- **{adapter.category}**: `{name}`")

def get_llm(provider_name: str, key: str):
    if not key:
        return None
    if provider_name == "OpenAI":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o", api_key=key, temperature=0.0)
    elif provider_name == "Anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model="claude-3-5-sonnet-20241022", api_key=key, temperature=0.0)
    elif provider_name == "Google Gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model="gemini-1.5-pro", google_api_key=key, temperature=0.0)
    return None

if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("🧬 Bio Database Scout")
st.caption("Cross-Database Biological Study & Dataset Identification Engine")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "table" in msg and msg["table"] is not None:
            st.dataframe(msg["table"], use_container_width=True)

user_query = st.chat_input("Enter a biological research topic (e.g., 'BRCA1 mutations in triple-negative breast cancer')")

if user_query:
    if not api_key:
        st.error("Please provide an API Key in the sidebar to run the scout.")
        st.stop()

    llm = get_llm(provider, api_key)
    if not llm:
        st.error("Invalid model configuration.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        with st.status("Executing Bio Database Scout Workflow...", expanded=True) as status:
            graph = create_scout_graph(llm)
            
            st.write("Expanding entities and generating query plans...")
            output_state = graph.invoke({"user_query": user_query})
            
            plan = output_state["plan"]
            st.write(f"Entities: {', '.join(plan.identified_entities)}")
            st.write(f"Synonyms: {', '.join(plan.expanded_terms)}")
            st.write(f"Retrieved {len(output_state['raw_results'])} raw records.")
            st.write(f"Selected {len(output_state['filtered_results'])} high-confidence records.")
            status.update(label="Scout Execution Complete", state="complete", expanded=False)

        table_rows = [
            {
                "Database": item.hit.database,
                "Accession": item.hit.accession_id,
                "Title": item.hit.title,
                "Organism": item.hit.organism,
                "Relevance": f"{item.relevance_score}%",
                "Link": item.hit.url
            }
            for item in output_state["filtered_results"]
        ]
        df_results = pd.DataFrame(table_rows)

        st.markdown(output_state["final_report"])
        if not df_results.empty:
            st.markdown("### 📋 Identified Datasets & Studies")
            st.dataframe(
                df_results,
                column_config={"Link": st.column_config.LinkColumn("Direct Database URL")},
                use_container_width=True
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": output_state["final_report"],
            "table": df_results if not df_results.empty else None
        })