"""
app.py

Streamlit UI for ClauseAI.
Run with: streamlit run app.py
"""

import streamlit as st
from dotenv import load_dotenv
load_dotenv(override=True)
from utils.document_loader import load_document
from graph.build_graph import analyze_contract



st.set_page_config(page_title="ClauseAI — Contract Analyzer", layout="centered")

st.title("📄 ClauseAI")
st.caption("AI-powered contract analysis — upload a contract to get a risk report.")

uploaded_file = st.file_uploader(
    "Upload a contract", type=["pdf", "docx", "txt"]
)

if uploaded_file is not None:
    file_bytes = uploaded_file.read()

    with st.spinner("Reading document..."):
        try:
            raw_text = load_document(uploaded_file.name, file_bytes)
        except ValueError as e:
            st.error(str(e))
            st.stop()

    if not raw_text.strip():
        st.error("Could not extract any text from this file. Try a different format.")
        st.stop()

    st.success(f"Loaded {uploaded_file.name} ({len(raw_text)} characters)")

    if st.button("Analyze Contract", type="primary"):
        with st.spinner("Running multi-agent analysis... this can take under a minute."):
            result = analyze_contract(raw_text, filename=uploaded_file.name)

        risk_level = result["risk_level"]
        risk_color = {"LOW": "green", "MODERATE": "orange", "HIGH": "red"}.get(risk_level, "gray")

        st.subheader("Result")
        st.markdown(f"**Contract Type:** {result['contract_type']}")
        st.markdown(
            f"**Risk Level:** :{risk_color}[{risk_level}]  (score: {result['risk_score']})"
        )

        st.text_area("Full Report", result["final_report"], height=500)

        st.download_button(
            label="Download Report (.txt)",
            data=result["final_report"],
            file_name=f"{uploaded_file.name}_report.txt",
            mime="text/plain",
        )
else:
    st.info("Upload a PDF, DOCX, or TXT contract to get started.")
