import streamlit as st
from AskMyDocs.pipeline import ask

st.title("Ask My Docs")

question = st.text_input("Ask your notes")

if question:
    answer = ask(question)
    st.write(answer)

