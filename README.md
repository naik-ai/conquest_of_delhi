# Conquest of Delhi - Strategic Board Game Simulation

A Streamlit-based simulation and visualization tool for the "Conquest of Delhi" strategic board game based on historical succession struggles in the Delhi Empire.

## Overview

This application provides a complete digital implementation of the "Conquest of Delhi" board game, featuring:

- **Strategic Gameplay**: 2-4 players compete as former generals vying for the Peacock Throne
- **Hidden Deployment**: Bluffing mechanics with face-down unit tokens and truth board verification
- **Terrain-Based Combat**: Rock-paper-scissors unit matchups with terrain modifiers
- **City Loyalty System**: Dynamic control mechanics requiring investment to maintain territories
- **30-Round Campaign**: Time-limited conquest with multiple victory conditions
- **Interactive Visualization**: Real-time board updates with player dashboards and truth board

## Project Structure

```
board_game/
├── src/
│   ├── engine/          # Core game logic (pure Python)
│   │   ├── models.py    # Game entities: Player, Unit, CityState, GameState
│   │   └── __init__.py  # Engine exports
│   └── ui/              # Streamlit user interface
│       ├── components/  # Board visualization and UI components
│       │   └── game_board.py  # Interactive game board
│       └── pages/       # Application pages
│           └── simulation.py  # Main simulation interface
├── docs/                # Game documentation including PDR
├── testing_scripts/     # Testing and utility scripts
│   └── run_app.py      # Convenient app launcher
├── board_config.py      # Game configuration and board setup
├── app.py              # Main Streamlit application
├── pyproject.toml      # Project configuration
├── uv.lock            # Locked dependencies
└── README.md          # This file
```

## Quick Start

### Prerequisites

- Python 3.12+
- [UV](https://docs.astral.sh/uv/) package manager
- Cairo library (for SVG rendering)

#### Install UV:
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

#### Install Cairo library:

**macOS:**
```bash
brew install cairo
```

**Ubuntu/Debian:**
```bash
sudo apt-get install libcairo2-dev
```

**Windows:**
Cairo is included with the plotly dependency.

### Installation & Running

#### Option 1: Simple Launcher (Recommended)

```bash
uv run python testing_scripts/run_app.py
```
This automatically syncs dependencies and launches the app.

#### Option 2: Manual UV Commands

1. **Sync dependencies:**
   ```bash
   uv sync
   ```

2. **Run the application:**
   ```bash
   uv run streamlit run app.py
   ```

3. **Open your browser** to http://localhost:8501

### Quick Test

Once running, you can:

1. **Start New Game**: Set up 2-4 players with different strategies
2. **Deploy Forces**: View hidden unit placement on player dashboards
3. **Simulate Rounds**: Use the round progression buttons to advance the game
4. **Monitor Progress**: Track territorial control, loyalty, and victory conditions
5. **Truth Board**: Game masters can view actual unit deployments

## Game Features

### Core Game Mechanics

- **Hidden Deployment**: Face-down unit tokens with truth board verification
- **Unit Types**: Infantry, Cavalry, Archers, and Dummy units with unique strengths
- **Terrain System**: Plains, Forest, Hills, Desert affecting combat outcomes
- **Loyalty Management**: City control requiring gold investment to maintain
- **Bluffing & Deception**: Psychological warfare through hidden information
- **Victory Conditions**: Control Delhi + territorial network, or victory points

### Strategic Elements

- **6 Player Strategies**: Blitz, Economic, Military, Alliance, Deception, Adaptive
- **30 Historical Cities**: Arranged in concentric rings around Delhi
- **Combat Resolution**: Quick tactical battles with terrain bonuses
- **Resource Management**: Gold for recruitment, loyalty, and special actions
- **Scouting System**: Intelligence gathering to counter enemy bluffs

### UI Components

- **Interactive Map**: Terrain-coded cities with unit indicators
- **Player Dashboards**: Resource tracking and strategy displays
- **Truth Board**: Hidden information verification for game integrity
- **Round Progression**: Turn-based simulation with event logging

## Game Rules Summary

1. **Setup**: Players choose starting cities and deploy initial forces
2. **Deployment**: Hidden unit placement with truth board recording
3. **Actions**: Move armies, attack cities, scout enemies, manage loyalty
4. **Combat**: Reveal units, apply terrain/matchup bonuses, resolve quickly
5. **Victory**: Capture Delhi + territorial control, or highest points after 30 rounds

For complete rules, see `docs/PDR_2.0` - the comprehensive game design document.

## Development

### Running with UV

```bash
# Sync all dependencies
uv sync

# Run the app
uv run streamlit run app.py

# Test imports
uv run python -c "import plotly; import src.engine.models; print('Success!')"
```

### Testing Scripts

```bash
# Run app launcher
uv run python testing_scripts/run_app.py
```

## Troubleshooting

### Dependency Issues
Always use `uv run` to ensure proper environment:
```bash
uv run streamlit run app.py
```

### Missing plotly Error
If you see `ModuleNotFoundError: No module named 'plotly'`, run:
```bash
uv sync
uv run streamlit run app.py
```

### Port Already in Use
Change the port if 8501 is busy:
```bash
uv run streamlit run app.py --server.port=8502
```

### Cairo Library Issues
Ensure Cairo is installed for your OS. Required for plotly SVG rendering.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Use `uv run` for all commands
4. Follow the workspace rules in `.cursor/rules/`
5. Submit a pull request

## License

This project is for educational and entertainment purposes. 