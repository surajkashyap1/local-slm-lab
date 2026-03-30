#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH=src
streamlit run src/local_slm_lab/ui/streamlit_app.py
