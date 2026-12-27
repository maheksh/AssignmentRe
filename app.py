import streamlit as st
from rag import ask

st.title("Campus curriculum assistant")
st.caption("Runs fully on this laptop. No cloud model.")
q = st.text_input("Ask a question about the AICTE AI & DS curriculum")
if q:
    with st.spinner("Reading the document..."):
        answer, sources, secs = ask(q)
    st.write(answer)
    st.caption(f"Answered in {secs} seconds")
    st.subheader("Passages used")
    for page, text in sources:
        with st.expander(f"PDF page {page}"):
            st.text(text)