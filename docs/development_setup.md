# Development Setup

Environment configuration and development workflow for Conquest of Delhi.

## Prerequisites

- **Python**: 3.12 or higher
- **uv**: Python package manager ([install guide](https://docs.astral.sh/uv/getting-started/installation/))
- **Git**: version control

## Quick Start

```bash
# Clone the repository
git clone https://github.com/<username>/conquest_of_delhi.git
cd conquest_of_delhi

# Install dependencies
uv sync

# Run the application
uv run streamlit run app.py
# Opens at http://localhost:8501

# Or use the launcher script
./run.sh
```

## Dependencies

Defined in `pyproject.toml`:

| Package | Version | Purpose |
|---------|---------|---------|
| streamlit | >= 1.30.0 | Web application framework |
| matplotlib | >= 3.10.0 | Map visualization |
| pandas | >= 2.0.0 | Data analysis |
| numpy | >= 2.0.0 | Numerical operations |
| plotly | >= 6.1.2 | Interactive charts |
| pytest | >= 8.4.0 | Testing framework |

## Running Tests

```bash
# Full test suite
pytest tests/

# Game rules validation
python testing_scripts/test_game_rules_validation.py

# Comprehensive game validator
python testing_scripts/comprehensive_game_validator.py

# Game simulation
python run_game_simulation.py
```

## Project Structure

```
conquest_of_delhi/
├── app.py                  # Streamlit entry point
├── game_metadata.json      # Game configuration (source of truth)
├── strategy.py             # AI strategy implementations
├── map_generator.py        # Map visualization
├── run_game_simulation.py  # Simulation runner
├── src/
│   ├── engine/             # Core game engine
│   │   ├── models.py       # Data models
│   │   ├── game.py         # Game logic
│   │   ├── board.py        # Board management
│   │   ├── ai.py           # AI decisions
│   │   ├── simulation.py   # Simulation framework
│   │   ├── persistence.py  # Save/load state
│   │   └── utils.py        # Helpers
│   └── ui/                 # Streamlit UI
│       ├── components/     # Reusable components
│       └── pages/          # App pages
├── docs/                   # Documentation
├── tests/                  # Test suite
├── testing_scripts/        # Validation scripts
├── maps/                   # Map configurations
└── data/                   # Game data output
```

## Key Files

| File | Purpose |
|------|---------|
| `game_metadata.json` | Source of truth for all game rules, costs, units, and configuration |
| `src/engine/models.py` | Core data models: Player, City, Unit, GameState |
| `src/engine/game.py` | Game logic, turn management, victory checking |
| `src/engine/simulation.py` | Simulation framework for running automated games |
| `strategy.py` | AI strategy implementations (Economic Rush, Central Push, Terrain Specialist, Bluff Master) |

## Development Workflow

```bash
# Start dev server (auto-reloads on file changes)
uv run streamlit run app.py

# Add a new dependency
uv add package_name

# Sync after pyproject.toml changes
uv sync

# Run a simulation and check output
python run_game_simulation.py
ls data/
```

## Configuration

All game rules and parameters are defined in `game_metadata.json`. This is the single source of truth for:

- Board structure (rings, cities, connections)
- Unit types and stats
- Terrain types and bonuses
- Victory conditions and thresholds
- Starting resources
- Economic system parameters
- Combat rules

Changes to game rules should be made in `game_metadata.json` and will propagate through the engine automatically.
