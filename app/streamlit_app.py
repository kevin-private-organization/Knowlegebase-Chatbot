"""Streamlit chatbot.

Usage:
    uv run streamlit run app/streamlit_app.py

The answer is shown only after the output guard has checked it, so it is not streamed.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # streamlit runs this file as a script

from rag.llm import ModelError  # noqa: E402
from rag.pipeline import Answer, Pipeline  # noqa: E402

st.set_page_config(page_title="DoohClick KB assistant", page_icon="💬")


@st.cache_resource(show_spinner="Loading the knowledge base index...")
def pipeline() -> Pipeline:
    return Pipeline.from_env()


def show(answer: Answer) -> None:
    st.markdown(answer.answer)
    if answer.cited_sources:
        st.markdown("**Sources:** " + " · ".join(f"[{s.n}] [{s.title}]({s.url})" for s in answer.cited_sources))
    details = [f"{answer.latency_s:.1f} s", f"best similarity {answer.best_similarity:.3f}"]
    if answer.refused_by:
        details.append(f"refused by {answer.refused_by}")
    if answer.usage:
        details.append(f"{answer.usage['prompt_tokens']} in / {answer.usage['completion_tokens']} out tokens")
    if answer.input_flags:
        details.append("input flagged: " + ", ".join(answer.input_flags))
    if answer.invalid_citations:
        details.append("removed invalid citations: " + ", ".join(map(str, answer.invalid_citations)))
    st.caption(" · ".join(details))
    if answer.sources:
        with st.expander("Context sent to the model"):
            for s in answer.sources:
                st.markdown(f"**[{s.n}] {s.title}** (similarity {s.similarity:.3f})")
                st.text(s.text)


st.title("DoohClick knowledge base assistant")
st.caption(
    "Answers come only from the public DoohClick knowledge base, with the articles they are based on. "
    "Each question is answered on its own: follow-up questions do not see the earlier ones."
)

if "history" not in st.session_state:
    st.session_state.history = []

for question, answer in st.session_state.history:
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        show(answer)

if question := st.chat_input("Ask a question about DoohClick"):
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the knowledge base..."):
                answer = pipeline().ask(question)
        except ModelError as error:
            st.error(f"The model gave no usable answer ({error}). Please try again.")
        else:
            show(answer)
            st.session_state.history.append((question, answer))
