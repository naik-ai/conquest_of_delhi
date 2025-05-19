# City Trading Game Simulation

A Monopoly-themed game simulation engine with auction and trading mechanics.

## Features

- Diamond-shaped city board with Indian cities
- Multiple auction types (English, Dutch, Blind)
- Property trading and development
- AI players with customizable strategies
- Streamlit web interface for game visualization and interaction

## Setup with uv

[uv](https://github.com/astral-sh/uv) is an extremely fast Python package installer and resolver.

```bash
# Install uv (if not already installed)
pip install uv

# Create a virtual environment
uv venv

# Install dependencies
uv pip install -r requirements.txt

# Run the application
uv run streamlit run app.py

# Process city data (if needed)
uv run python data_pipeline.py
```

## Game Rules

This simulation is based on a Monopoly-themed city trading game where players:
- Move around a city grid
- Purchase properties
- Develop properties to increase rent
- Trade with other players
- Participate in auctions

### How to Play

1. Use the sidebar to start a new game
2. Set the number of human and AI players
3. Roll the dice on your turn
4. Buy cities, pay rent, or participate in auctions
5. End your turn after completing actions
6. The game ends when a player goes bankrupt or maximum turns are reached

### Auction Types

- **English Auction**: Open ascending price auction
- **Dutch Auction**: Descending price auction
- **Blind Auction**: Sealed-bid auction where all bids are private

## Project Structure

- `engine/` - Core game simulation logic
- `models/` - Game data models
- `utils/` - Utility functions including map generation
- `app.py` - Main Streamlit application
- `data_pipeline.py` - Fetches and processes city data

## Requirements

- Python 3.7+
- Streamlit and other dependencies listed in requirements.txt
- Cairo library for SVG rendering (optional, for better visualization)

## Auto-Simulation

You can use the "Run Auto-Simulation" button to let the AI play the game automatically.
Adjust the simulation speed slider to control how fast the game progresses. 