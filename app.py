import streamlit as st
import pandas as pd
from agents import create_scout_graph
from databases import ADAPTER_REGISTRY

st.set_page_config(page_title="Bio Database Scout", page_icon="🧬", layout="wide")

with st.sidebar:
    st.title("⚙️ Scout Configuration")

    models_by_provider = {
    "OpenAI": ["gpt-6.1-sol", "gpt-6.1", "gpt-5.6-luna", "gpt-5.5", "gpt-4o", "gpt-4o-mini"],
    "Anthropic": ["claude-haiku-4.5", "claude-haiku-5.5"],
    "Google Gemini": ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.5-pro", "gemini-3.5-pro-lite", "gemini-3.5-pro-mini", "gemini-3.5-pro-mini-lite"]
    }

    provider = st.selectbox("LLM Provider", list(models_by_provider.keys()))

    if "provider_models" not in st.session_state:
        st.session_state.provider_models = {
            p: models[0] for p, models in models_by_provider.items()
        }

    available_models = models_by_provider[provider]
    current_selection = st.session_state.provider_models[provider]
    selected_index = (
        available_models.index(current_selection)
        if current_selection in available_models
        else 0
    )

    def update_selected_model():
        st.session_state.provider_models[provider] = st.session_state[f"model_select_{provider}"]

    model = st.selectbox(
        "LLM Model",
        options=available_models,
        index=selected_index,
        key=f"model_select_{provider}",
        on_change=update_selected_model,
    )

    api_key = st.text_input(f"{provider} API Key", type="password")

    st.markdown("---")
    st.subheader("Supported Databases")

    categories = {}
    for name, adapter in ADAPTER_REGISTRY.items():
        categories.setdefault(adapter.category, []).append(name)

    for category, db_names in categories.items():
        st.markdown(f"**{category}**")
        for name in db_names:
            st.markdown(f"- `{name}`")

def get_llm(provider_name: str, key: str):
    if not key:
        return None
    if provider_name == "OpenAI":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, api_key=key, temperature=0.0)
    elif provider_name == "Anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model, api_key=key, temperature=0.0)
    elif provider_name == "Google Gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=model, google_api_key=key, temperature=0.0)
    return None

if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("🧬 Bio Database Scout")
st.caption("Agentic-AI Cross-Database Biological Study & Dataset Discovery System")

st.markdown(
    """
    By providing a research question or query, this system will:
    - Search across multiple biological databases for relevant datasets and studies
    - Expand the query using synonyms and related terms to improve search coverage
    - Rank and filter the results based on relevance to the query

    Created by Brady Johnson-Hill at Oakland University, alongside Dr. Vijayan Sugumaran and Dr. Fabia Battistuzzi.

    Please visit our [Github](https://github.com/artmast64/bio_database_scout) for this project's source code and more information.

    :red[NOTE: This project is still under development. Please let us know if you encounter anything unusual.]
    """
)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "table" in msg and msg["table"] is not None:
            st.dataframe(msg["table"], width="stretch")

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
            print("\n--------------------------")
            print("--- BIO DATABASE SCOUT ---")
            print("--------------------------")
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
                width="stretch"
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": output_state["final_report"],
            "table": df_results if not df_results.empty else None
        })