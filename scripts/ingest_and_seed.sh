#!/bin/bash
set -e

echo "=== Telecom AI Copilot: Ingest seed data into vector store ==="
cd backend
python -m app.rag.ingestion

echo "Done. You can now run the backend and chat."
