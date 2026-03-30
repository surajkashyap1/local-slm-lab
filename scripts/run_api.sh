#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH=src
uvicorn local_slm_lab.api.main:app --reload

