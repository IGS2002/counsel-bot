import logging
import streamlit as st
import pipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
st.set_page_config(page_title="Student Support Chatbot")
st.title("Student Support Chatbot")
st.warning("I give preliminary information only. I am not a counsellor or an emergency service. "
           "In a crisis call 1926 (Sri Lanka).")
use_ontology = st.sidebar.toggle("Use ontology", True)
show_passages = st.sidebar.toggle("Show retrieved passages", False)
show_trace = st.sidebar.toggle("Show ontology trace", False)
history = st.session_state.setdefault("history", [])
if st.sidebar.button("Clear chat"):
    history.clear()

def show(r):
    st.chat_message("user").write(r["question"])
    with st.chat_message("assistant"):
        st.markdown(r["answer"])
        if r["sources"]:
            st.caption("Sources")
            for s in r["sources"]:
                st.caption(s)
        if show_passages and r["chunks"]:
            with st.expander("Retrieved passages", expanded=True):
                for i, c in enumerate(r["chunks"], 1):
                    st.markdown(f"**S{i} · {c['title']} · distance {c['distance']}**")
                    st.text(c["text"])
        if show_trace:
            with st.expander("Ontology trace", expanded=True):
                st.json({k: r[k] for k in ("route", "concepts", "related", "referrals", "seconds")})

for item in history:
    show(item)

question = st.chat_input("Ask about studies, exams, time, settling in, wellbeing or money")
if question:
    try:
        with st.spinner("Thinking..."):
            result = pipeline.answer(question, history, use_ontology)
        logging.info("route=%s seconds=%s", result["route"], result["seconds"])
        history.append(result)
        del history[:-4]
        show(result)
    except Exception as error:
        st.error(f"Something went wrong. Is Ollama running, and did you run ingest.py? Details: {error}")
