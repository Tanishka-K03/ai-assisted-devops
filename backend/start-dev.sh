#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=${OPENAI_API_KEY:-}
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
