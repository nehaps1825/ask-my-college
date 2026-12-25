import streamlit as st
from rag import ask

st.title("Ask My College")
question = st.chat_input("Ask about syllabus, exams, rules...")

if question:
    st.chat_message("user").write(question)
    with st.spinner("Searching..."):
        answer, sources = ask(question)
    with st.chat_message("assistant"):
        st.write(answer)
        st.caption("Searched in: " + "; ".join(sources))