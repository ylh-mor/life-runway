#!/bin/bash

echo "� start Life Runway ..."
echo "📱 Listen at http://localhost:8501"
echo ""

uv run streamlit run app.py \
  --server.port 8501 \
  --server.address localhost \
  --browser.gatherUsageStats false
