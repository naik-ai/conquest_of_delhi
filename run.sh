#!/bin/bash

# Conquest of Delhi - Application Launcher (uv)
echo "🏛️ Starting Conquest of Delhi with uv..."

# Navigate to project directory
cd "$(dirname "$0")"

# Sync dependencies if needed
echo "🔧 Syncing dependencies..."
uv sync

# Run the application
echo "🚀 Starting Streamlit application..."
echo "📱 Open your browser to: http://localhost:8501"
echo "⏹️  Press Ctrl+C to stop"
echo ""

uv run streamlit run app.py --server.port 8501 