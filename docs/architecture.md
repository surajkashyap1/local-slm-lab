# Architecture

## High-level flow

1. Streamlit provides the local user interface.
2. FastAPI exposes API endpoints for generation, extraction, and benchmarking.
3. The Ollama client calls the local Ollama server on `http://localhost:11434`.
4. Benchmark services load a prompt suite, execute runs, score outputs, and persist the results.
5. SQLite stores benchmark runs and individual prompt results for later analysis.

## Main components

### `api/`

Thin HTTP routes that validate requests and delegate to services.

### `clients/ollama.py`

Single place for communicating with Ollama. This keeps model-serving details isolated from the rest of the app.

### `services/generation_service.py`

Handles normal generation and schema-based extraction. This is where Instructor sits when we want validated Pydantic outputs.

### `services/benchmark_service.py`

Runs the benchmark suite, collects timings from Ollama, computes quality proxy scores, and stores the results.

### `services/storage.py`

Manages local SQLite persistence. Keeping this separate makes it easier to swap later if we ever want DuckDB for analytics.

### `ui/streamlit_app.py`

Gives the project a simple portfolio-ready interface without introducing a JavaScript frontend.

## Design principles

- `Offline first`: no cloud dependency is required for the core app.
- `Resume friendly`: clear modules, typed schemas, and measurable outputs.
- `Hardware aware`: optimize around a laptop, not a server rack.
- `Extensible`: adding a fourth model or a new prompt suite should be straightforward.

