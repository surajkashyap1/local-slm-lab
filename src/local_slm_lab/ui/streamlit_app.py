import os

import pandas as pd
import streamlit as st

from local_slm_lab.services.model_registry import get_recommended_models


API_BASE_URL = os.getenv("LOCAL_SLM_API_URL", "http://localhost:8000")

st.set_page_config(page_title="Local SLM Lab", page_icon=":test_tube:", layout="wide")

st.title("Local SLM Lab")
st.caption("Offline Ollama benchmarking for quality, speed, privacy, and cost tradeoffs.")

hardware_col, model_col = st.columns(2)

with hardware_col:
    st.subheader("Laptop Fit")
    st.write("Designed around a 24 GB RAM laptop with an RTX 4050 6 GB GPU.")
    st.write("Best starting range: 3B to 7B quantized instruction models.")

with model_col:
    st.subheader("Starter Trio")
    st.dataframe(pd.DataFrame([model.model_dump() for model in get_recommended_models()]), use_container_width=True)

st.divider()

st.subheader("Build Roadmap")
st.markdown(
    """
    1. Foundation: connect FastAPI, Streamlit, Ollama, and local persistence.
    2. Structured outputs: add Instructor and typed extraction workflows.
    3. Benchmarking: run the same prompt suite across all models.
    4. Analysis: compare latency, throughput, and quality proxy scores.
    5. Portfolio polish: charts, screenshots, and narrative conclusions.
    """
)

st.divider()

st.subheader("Run the stack")
st.code(
    "\n".join(
        [
            "python -m uvicorn local_slm_lab.api.main:app --reload",
            "streamlit run src/local_slm_lab/ui/streamlit_app.py",
            "ollama pull qwen2.5:3b",
            "ollama pull gemma3:4b",
            "ollama pull mistral:7b",
        ]
    ),
    language="powershell",
)

st.info(
    f"API base URL for the UI: {API_BASE_URL}. "
    "The next pass will connect this dashboard directly to benchmark run history and charts."
)

