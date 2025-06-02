#!/usr/bin/env python3
"""
Script to run the Conquest of Delhi board game simulation app.
This ensures the app runs with the correct uv environment and all dependencies.
"""

import subprocess
import sys
import time
import webbrowser
from pathlib import Path


def check_uv_installed():
    """Check if uv is installed."""
    try:
        subprocess.run(["uv", "--version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def run_app():
    """Run the Streamlit app using uv."""
    project_root = Path(__file__).parent.parent

    print("🏰 Starting Conquest of Delhi Board Game Simulation...")
    print("📦 Using uv environment for dependency management...")

    if not check_uv_installed():
        print("❌ Error: uv is not installed or not in PATH")
        print(
            "Please install uv: https://docs.astral.sh/uv/getting-started/installation/"
        )
        sys.exit(1)

    try:
        # Sync dependencies first
        print("🔄 Syncing dependencies...")
        subprocess.run(["uv", "sync"], cwd=project_root, check=True)

        # Run the app
        print("🚀 Launching Streamlit app...")
        print("📱 The app will open at: http://localhost:8501")
        print("⌨️  Press Ctrl+C to stop the server")

        # Give a moment for the server to start, then open browser
        def open_browser():
            time.sleep(3)
            webbrowser.open("http://localhost:8501")

        import threading

        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()

        # Run streamlit with uv
        subprocess.run(["uv", "run", "streamlit", "run", "app.py"], cwd=project_root)

    except KeyboardInterrupt:
        print("\n👋 App stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running app: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_app()
