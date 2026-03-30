import os

import httpx
import pandas as pd
import streamlit as st


API_BASE_URL = os.getenv("LOCAL_SLM_API_URL", "http://localhost:8000").rstrip("/")


def api_get(path: str) -> dict | list:
    response = httpx.get(f"{API_BASE_URL}{path}", timeout=60.0)
    response.raise_for_status()
    return response.json()


def api_post(path: str, payload: dict) -> dict:
    response = httpx.post(f"{API_BASE_URL}{path}", json=payload, timeout=900.0)
    response.raise_for_status()
    return response.json()


def safe_api_get(path: str, fallback: dict | list) -> tuple[dict | list, str | None]:
    try:
        return api_get(path), None
    except Exception as exc:  # noqa: BLE001
        return fallback, str(exc)


def duration_ns_to_seconds(value: float | int | None) -> float | None:
    if value is None:
        return None
    return float(value) / 1_000_000_000


def build_model_summary(results_df: pd.DataFrame) -> pd.DataFrame:
    if results_df.empty:
        return pd.DataFrame()

    frame = results_df.copy()
    frame["total_duration_s"] = frame["total_duration_ns"].apply(duration_ns_to_seconds)
    frame["load_duration_s"] = frame["load_duration_ns"].apply(duration_ns_to_seconds)
    frame["prompt_eval_duration_s"] = frame["prompt_eval_duration_ns"].apply(duration_ns_to_seconds)
    frame["eval_duration_s"] = frame["eval_duration_ns"].apply(duration_ns_to_seconds)

    summary = (
        frame.groupby("model", as_index=False)
        .agg(
            average_quality_score=("quality_score", "mean"),
            average_total_duration_s=("total_duration_s", "mean"),
            average_load_duration_s=("load_duration_s", "mean"),
            average_prompt_eval_duration_s=("prompt_eval_duration_s", "mean"),
            average_eval_duration_s=("eval_duration_s", "mean"),
            average_tokens_per_second=("tokens_per_second", "mean"),
            average_output_tokens=("eval_count", "mean"),
            task_count=("task_id", "count"),
        )
        .sort_values(["average_quality_score", "average_tokens_per_second"], ascending=[False, False])
    )
    return summary


def display_run_analysis(run_details: dict) -> None:
    results_df = pd.DataFrame(run_details["results"])
    if results_df.empty:
        st.info("This benchmark run has no result rows.")
        return

    summary_df = build_model_summary(results_df)
    st.subheader("Model Comparison Summary")
    st.dataframe(summary_df, use_container_width=True)

    metric_col_1, metric_col_2, metric_col_3 = st.columns(3)
    metric_col_1.metric("Run ID", run_details["run"]["run_id"])
    metric_col_2.metric("Models Compared", len(run_details["run"]["models"]))
    metric_col_3.metric("Avg Quality", f"{run_details['run']['average_quality_score'] or 0:.3f}")

    st.subheader("Quality vs Speed")
    scatter_df = summary_df[["model", "average_total_duration_s", "average_quality_score"]].set_index("model")
    st.scatter_chart(scatter_df, x="average_total_duration_s", y="average_quality_score")

    st.subheader("Average Tokens per Second by Model")
    tokens_chart_df = summary_df.set_index("model")[["average_tokens_per_second"]]
    st.bar_chart(tokens_chart_df)

    st.subheader("Average Total Latency by Model")
    latency_chart_df = summary_df.set_index("model")[["average_total_duration_s"]]
    st.bar_chart(latency_chart_df)

    st.subheader("Per-task Benchmark Rows")
    display_df = results_df.copy()
    display_df["total_duration_s"] = display_df["total_duration_ns"].apply(duration_ns_to_seconds)
    display_df["load_duration_s"] = display_df["load_duration_ns"].apply(duration_ns_to_seconds)
    display_df["prompt_eval_duration_s"] = display_df["prompt_eval_duration_ns"].apply(duration_ns_to_seconds)
    display_df["eval_duration_s"] = display_df["eval_duration_ns"].apply(duration_ns_to_seconds)
    st.dataframe(display_df, use_container_width=True)


st.set_page_config(page_title="Local SLM Lab", page_icon=":test_tube:", layout="wide")

st.title("Local SLM Lab")
st.caption("Offline Ollama benchmarking for quality, speed, privacy, and cost tradeoffs.")

root_info, root_error = safe_api_get("/", {})
ollama_status, ollama_error = safe_api_get("/health/ollama", {"status": "unknown", "ollama_reachable": False})
recommended_models, recommended_error = safe_api_get("/models/recommended", [])
local_models, local_models_error = safe_api_get("/models/local", [])
benchmark_runs, benchmark_runs_error = safe_api_get("/benchmark/runs", [])

status_col, hardware_col = st.columns([1, 2])

with status_col:
    st.subheader("Runtime Status")
    st.metric("API", "Reachable" if not root_error else "Unavailable")
    st.metric("Ollama", "Connected" if ollama_status.get("ollama_reachable") else "Disconnected")
    if root_error:
        st.error(f"API error: {root_error}")
    if ollama_error:
        st.warning(f"Ollama check error: {ollama_error}")

with hardware_col:
    st.subheader("Laptop Fit")
    st.write("Designed around your 24 GB RAM laptop and RTX 4050 6 GB GPU.")
    st.write("Best first comparison range: 3B to 7B quantized instruction models.")
    if root_info:
        st.caption(f"Configured Ollama base URL: {root_info.get('ollama_base_url', 'unknown')}")

st.divider()

catalog_col, local_col = st.columns(2)

with catalog_col:
    st.subheader("Recommended Models")
    if recommended_error:
        st.warning(recommended_error)
    elif recommended_models:
        st.dataframe(pd.DataFrame(recommended_models), use_container_width=True)
    else:
        st.info("No recommended model metadata available.")

with local_col:
    st.subheader("Downloaded Local Models")
    if local_models_error:
        st.warning(local_models_error)
    elif local_models:
        local_models_df = pd.DataFrame(local_models)
        if "details" in local_models_df.columns:
            details_df = pd.json_normalize(local_models_df["details"]).add_prefix("details.")
            local_models_df = pd.concat([local_models_df.drop(columns=["details"]), details_df], axis=1)
        st.dataframe(local_models_df, use_container_width=True)
    else:
        st.info("No local models found yet in Ollama.")

available_model_names = []
if isinstance(local_models, list) and local_models:
    available_model_names = [item["name"] for item in local_models if "name" in item]
if not available_model_names and isinstance(recommended_models, list):
    available_model_names = [item["name"] for item in recommended_models if "name" in item]

st.divider()

generate_tab, extract_tab, benchmark_tab = st.tabs(["Generate", "Extract", "Benchmark"])

with generate_tab:
    st.subheader("Prompt Playground")
    selected_model = st.selectbox("Model", available_model_names, index=0 if available_model_names else None)
    prompt = st.text_area(
        "Prompt",
        value="Explain why offline LLM apps matter for privacy-sensitive teams in two short sentences.",
        height=160,
    )
    temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.2, step=0.1)

    if st.button("Run Generation", use_container_width=True, disabled=not available_model_names):
        with st.spinner("Generating with Ollama..."):
            try:
                payload = {
                    "model": selected_model,
                    "prompt": prompt,
                    "temperature": temperature,
                }
                result = api_post("/generate", payload)
                metric_col_1, metric_col_2, metric_col_3 = st.columns(3)
                metric_col_1.metric("Total Duration (s)", f"{duration_ns_to_seconds(result.get('total_duration_ns')) or 0:.2f}")
                metric_col_2.metric("Eval Tokens", f"{result.get('eval_count')}")
                metric_col_3.metric("Tokens / sec", f"{result.get('tokens_per_second', 0):.2f}")
                st.text_area("Model Response", value=result.get("response", ""), height=220)
            except Exception as exc:  # noqa: BLE001
                st.error(f"Generation failed: {exc}")

with extract_tab:
    st.subheader("Structured Contact Extraction")
    extraction_model = st.selectbox(
        "Extraction Model",
        available_model_names,
        index=0 if available_model_names else None,
        key="extraction_model",
    )
    extraction_text = st.text_area(
        "Input Text",
        value=(
            "Priya Sharma from Bengaluru leads product partnerships at Northstar Labs. "
            "You can reach her at priya.sharma@example.com. She wants an offline AI demo next week."
        ),
        height=160,
    )

    if st.button("Extract Contact Card", use_container_width=True, disabled=not available_model_names):
        with st.spinner("Extracting structured fields..."):
            try:
                result = api_post(
                    "/extract/contact-card",
                    {"model": extraction_model, "text": extraction_text, "max_retries": 2, "timeout_seconds": 30.0},
                )
                st.json(result)
            except Exception as exc:  # noqa: BLE001
                st.error(f"Extraction failed: {exc}")

with benchmark_tab:
    st.subheader("Benchmark Runner")
    default_selection = available_model_names[: min(3, len(available_model_names))]
    chosen_models = st.multiselect(
        "Models to compare",
        available_model_names,
        default=default_selection,
    )

    if st.button("Run Benchmark Suite", use_container_width=True, disabled=not chosen_models):
        with st.spinner("Running benchmark suite... this can take a while on local hardware."):
            try:
                result = api_post("/benchmark/run", {"models": chosen_models})
                st.success(f"Benchmark complete. Run ID: {result['run']['run_id']}")
                display_run_analysis(result)
            except Exception as exc:  # noqa: BLE001
                st.error(f"Benchmark failed: {exc}")

    st.subheader("Previous Benchmark Runs")
    if benchmark_runs_error:
        st.warning(benchmark_runs_error)
    elif benchmark_runs:
        runs_df = pd.DataFrame(benchmark_runs)
        st.dataframe(runs_df, use_container_width=True)

        selected_run_id = st.selectbox("Inspect saved run", runs_df["run_id"].tolist())
        if st.button("Load Run Details", use_container_width=True):
            try:
                run_details = api_get(f"/benchmark/runs/{selected_run_id}")
                display_run_analysis(run_details)
            except Exception as exc:  # noqa: BLE001
                st.error(f"Could not load run details: {exc}")
    else:
        st.info("No saved benchmark runs yet.")

st.divider()
st.subheader("Phase Status")
st.markdown(
    """
    - Phase 1 complete: project scaffold, API shell, prompt suite, storage, tests.
    - Phase 2 complete: live Ollama runtime, real generation, structured extraction, interactive UI.
    - Phase 3 in progress: richer benchmark telemetry, multi-model comparison views, and tradeoff analysis.
    """
)
