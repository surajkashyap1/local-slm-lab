# Local SLM Lab

`Local SLM Lab` is an offline-first LLM benchmarking app built around Ollama, FastAPI, and Streamlit. The goal is to compare multiple small language models on the same laptop, measure speed and structured-output reliability, and document the quality-vs-speed tradeoffs in a way that is polished enough for a resume project.

## Why this project works

This repo is designed around real local constraints instead of cloud assumptions:

- `Privacy`: prompts and responses stay on your machine.
- `Latency`: no network hop, but model size and cold starts still matter.
- `Cost`: no per-token bill, but RAM, VRAM, and model size are the real budget.
- `Hardware realism`: your laptop has `24 GB RAM` and an `RTX 4050 6 GB`, which makes `3B` to `7B` quantized models a sensible default range.

## Recommended starting model trio

These are the initial comparison targets for your machine:

- `qwen2.5:3b` for fast baseline performance
- `gemma3:4b` for balanced quality and speed
- `mistral:7b` for stronger quality at higher latency

This creates a clean portfolio story: fast, balanced, and best-quality-on-this-hardware.

## Grand Scheme

### Phase 1: Foundation

Build a local-first application shell that can:

- talk to Ollama over `localhost`
- expose a clean FastAPI backend
- present a usable Streamlit dashboard
- keep benchmark prompts, model metadata, and results organized

### Phase 2: Structured Outputs

Add schema-validated extraction using Pydantic and Instructor so the project demonstrates more than plain-text chat. This is where the app starts showing reliability, not just generation.

### Phase 3: Benchmarking

Run the same benchmark suite against all models on the same machine and collect:

- request latency
- load time
- prompt evaluation time
- generation time
- tokens per second
- quality proxy scores

### Phase 4: Analysis

Turn raw runs into a story:

- Which model feels fastest?
- Which model is most reliable for structured outputs?
- How much quality do you gain by paying more latency?
- Which model would you actually ship for private offline use?

### Phase 5: Resume Polish

Package the results as a portfolio artifact:

- benchmark charts
- architecture diagram
- setup guide
- conclusions and tradeoffs
- screenshots of the working UI

## Python version

Use `Python 3.11`, `3.12`, or `3.13`.

`Python 3.14` is too new for a smooth install here because some compiled dependencies may not have ready Windows wheels yet, which can trigger Rust-based source builds.

If dependency installation starts trying to compile `pydantic-core` with Rust on Windows, recreate the environment after upgrading `pip` and use the pinned dependencies from this repo.

## Setup

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -e .[dev]
copy .env.example .env
ollama pull qwen2.5:3b
ollama pull gemma3:4b
ollama pull mistral:7b
python -m uvicorn local_slm_lab.api.main:app --reload
streamlit run src/local_slm_lab/ui/streamlit_app.py
```

## Bash-friendly run commands

```bash
cd /c/Users/suraj/Projects/Insights
source .venv/Scripts/activate

./scripts/run_api.sh
./scripts/run_ui.sh
```
