#!/usr/bin/env python
"""
Installation script for the "28 Ways to Delhi" board game.
"""
import subprocess
import sys
from pathlib import Path


def main():
    """Install the required dependencies using uv."""
    print("Installing '28 Ways to Delhi' dependencies with uv...")

    # Check if uv is available
    try:
        subprocess.check_call(["uv", "--version"])
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: uv is not installed or not working properly.")
        print("Install it with: pip install uv")
        sys.exit(1)

    # Install from requirements.txt
    req_path = Path(__file__).parent / "requirements.txt"
    if req_path.exists():
        print("Installing from requirements.txt using uv...")
        try:
            subprocess.check_call(["uv", "pip", "install", "-r", "requirements.txt"])
        except subprocess.CalledProcessError:
            print("Error installing dependencies with uv.")
            sys.exit(1)
    else:
        print("Error: requirements.txt not found.")
        sys.exit(1)

    print("\nInstallation completed successfully!")
    print("You can now run the game using: python run.py")


if __name__ == "__main__":
    main()
