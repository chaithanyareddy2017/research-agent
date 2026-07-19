import streamlit as st
import json
import os
from datetime import datetime

from fetcher import fetch_papers
from cleaner import prepare_context
from agent import draft_summary, critique_draft, revise_summary

# --- Page config ---
st.set_page_config(
    page_title="arXiv Research Summarizer",
    page_icon="📄",
    layout="centered"
)

# --- Header ---
st.title("📄 arXiv Research Summarizer")
st.caption("Fetch → Draft → Critique → Revise — powered by Llama 3.3 70B via Groq")
st.divider()

# --- Input ---
topic = st.text_input(
    "Research Topic",
    placeholder="e.g. vision transformers, diffusion models, reinforcement learning"
)

num_papers = st.slider("Number of papers to fetch", min_value=2, max_value=10, value=3)

run_button = st.button("Generate Summary", type="primary")

# --- Pipeline ---
if run_button and topic.strip():

    # Step 0 - Fetch
    with st.spinner("Fetching papers from arXiv..."):
        papers = fetch_papers(topic.strip(), max_results=num_papers)
        context = prepare_context(papers)

    st.success(f"Fetched {len(papers)} papers on **{topic}**")

    # Expander 1 - Raw papers
    with st.expander(f"📚 View Source Papers ({len(papers)} abstracts)"):
        for i, paper in enumerate(papers, 1):
            st.markdown(f"**Paper {i}: {paper['title']}**")
            st.caption(paper['abstract'])
            if i < len(papers):
                st.divider()

    # Step 1 - Draft
    with st.spinner("Step 1: Drafting summary..."):
        draft = draft_summary(context)

    # Step 2 - Critique
    with st.spinner("Step 2: Agent self-reflection in progress..."):
        critique = critique_draft(context, draft)

    # Step 3 - Revise
    with st.spinner("Step 3: Revising based on critique..."):
        final = revise_summary(draft, critique)

    st.divider()

    # --- Main output: Final Summary ---
    st.subheader("✅ Final Summary")
    st.markdown(final)

    # Expander 2 - Agent self-reflection log
    with st.expander("🔍 View Agent Self-Reflection Log"):
        st.markdown("**Draft Summary** *(before revision)*")
        st.info(draft)
        st.markdown("**Critique** *(what the agent found)*")
        try:
            critique_json = json.loads(critique)
            for key, values in critique_json.items():
                label = key.replace("_", " ").title()
                st.markdown(f"**{label}:**")
                for v in values:
                    if v != "NONE":
                        st.markdown(f"- {v}")
        except Exception:
            st.code(critique)

    # --- Download button ---
    st.divider()
    result = {
        "topic": topic,
        "papers": papers,
        "draft": draft,
        "critique": critique,
        "final_summary": final,
        "generated_at": datetime.now().isoformat()
    }

    slug = topic.strip().replace(" ", "_")
    filename = f"{slug}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    st.download_button(
        label="⬇️ Download Full Report (JSON)",
        data=json.dumps(result, indent=2),
        file_name=filename,
        mime="application/json"
    )

elif run_button and not topic.strip():
    st.warning("Please enter a research topic.")