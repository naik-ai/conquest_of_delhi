#!/bin/bash

# Install dependencies if not already installed
echo "Installing dependencies with uv..."
uv pip install -r requirements.txt

# Run the Streamlit application
echo "Starting Streamlit application..."
uv run streamlit run src/ui/app.py --server.port=8501 