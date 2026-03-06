# Conquest of Delhi

**A strategic board game of hidden deployment, bluffing, and territorial conquest set in India.**

Former generals of the Delhi Empire compete for the Peacock Throne after the Emperor's sudden death. Deploy armies across 37 major Indian cities, bluff with dummy tokens, exploit terrain advantages, and outmaneuver your rivals to claim victory.

## Highlights

- **Hidden Information Combat** — opponents see your token count, not composition. Bluff with dummy tokens to mislead.
- **Terrain-Based Strategy** — 4 terrain types (Plains, Forest, Hills, Desert) with unit-specific bonuses up to +10 power.
- **Ring-Based Board** — 37 cities in concentric rings around Delhi, each ring with different income levels.
- **Multiple Victory Paths** — win by territorial control (18 cities), battle mastery (15 wins), or elimination.
- **Capital & Treasury System** — establish a hidden capital for centralized wealth, but risk losing 50% if captured.
- **AI Simulation** — 4 distinct AI strategies (Economic Rush, Central Push, Terrain Specialist, Bluff Master).

## Quick Start

```bash
# Prerequisites: Python 3.12+, uv package manager

# Install dependencies
uv sync

# Run the web application
uv run streamlit run app.py
# Opens at http://localhost:8501

# Or use the launcher script
./run.sh
```

## Running Simulations

```bash
# Run a full AI game simulation
python run_game_simulation.py

# Run game rules validation
python testing_scripts/test_game_rules_validation.py

# Run comprehensive game validator
python testing_scripts/comprehensive_game_validator.py

# Run test suite
pytest tests/
```

## Game Overview

| Attribute | Details |
|-----------|---------|
| **Players** | 2-6 |
| **Duration** | 60-90 minutes |
| **Age** | 12+ |
| **Complexity** | Medium |

### Board Structure

The board consists of concentric rings around Delhi:

| Ring | Cities | Income | Description |
|------|--------|--------|-------------|
| **Ring 0** | 1 (Delhi) | 0 gold | Neutral center — cannot be attacked |
| **Ring 1** | 6 cities | 10 gold | Inner ring — highest income |
| **Ring 2** | 12 cities | 7 gold | Middle ring |
| **Ring 3** | 18 cities | 5 gold | Outer ring — starting positions |

### Units

| Unit | Cost | Base Power | Best Terrain | Bonus |
|------|------|-----------|--------------|-------|
| Infantry | 2g | 2 | Forest, Hills | +4 |
| Cavalry | 3g | 2 | Desert | +6 |
| Artillery | 5g | 2 | Plains | +8 attack, +10 defense |
| Archers | 2g | 2 | Plains, Desert | +4 |
| Knights | 10g | 0 | All | +10 (requires 3 same-terrain cities) |
| Dummy | 0g | 0 | — | Deception only |

### Victory Conditions

| Condition | Requirement |
|-----------|-------------|
| **Territorial Control** | Control 18+ cities simultaneously |
| **Battle Master** | Win 15 battles as attacker |
| **Last Standing** | Eliminate all opponents |

### Turn Structure

Each turn has 3 mandatory phases in order:

1. **Combat & Movement** — choose ONE: attack, move armies, or scout
2. **Gold Collection** — collect income from controlled cities + dice payouts
3. **Army Purchase** — buy new units with available gold (optional)

### Key Mechanics

- **Hidden Deployment**: all tokens look identical face-down. Use dummies to inflate perceived army strength.
- **Scouting**: 2 non-replenishable scout tokens reveal unit types (but not dummy vs. real).
- **Capital System**: establish after controlling 4 cities for +15 gold bonus and treasury access. Capital location is hidden using decoy tokens.
- **Terrain Combat**: unit effectiveness varies dramatically by terrain. Cavalry dominates desert (+6) but suffers in hills (-1).

## Tech Stack

| Component | Technology |
|-----------|-----------|
| **Language** | Python 3.12+ |
| **Web UI** | Streamlit |
| **Visualization** | Matplotlib, Plotly |
| **Data** | NumPy, Pandas |
| **Testing** | Pytest |
| **Package Manager** | uv |

## Project Structure

```
conquest_of_delhi/
├── app.py                      # Streamlit application entry point
├── game_metadata.json          # Complete game configuration (source of truth)
├── strategy.py                 # AI strategy implementations
├── map_generator.py            # Map visualization and generation
├── run_game_simulation.py      # Game simulation runner
├── pyproject.toml              # Project metadata and dependencies
├── run.sh                      # Application launcher script
│
├── src/
│   ├── engine/                 # Core game engine
│   │   ├── models.py           # Data models (Player, City, Unit, GameState)
│   │   ├── game.py             # Game logic and turn management
│   │   ├── board.py            # Board management and city connections
│   │   ├── ai.py               # AI decision making
│   │   ├── simulation.py       # Simulation framework
│   │   ├── persistence.py      # Save/load game state
│   │   └── utils.py            # Helper utilities
│   │
│   └── ui/                     # Streamlit UI layer
│       ├── components/         # Reusable UI components
│       │   ├── board.py        # Board visualization
│       │   ├── game_board.py   # Board display
│       │   ├── dice.py         # Dice rolling UI
│       │   └── player.py       # Player info display
│       └── pages/              # Application pages
│           ├── home.py         # Home/overview page
│           └── simulation.py   # Game simulation page
│
├── docs/                       # Documentation (flat structure, snake_case)
│   ├── game_rules.md           # Complete game rules and mechanics
│   ├── units_guide.md          # Unit stats, terrain bonuses, and tactics
│   ├── terrain_system.md       # Terrain types and combat modifiers
│   ├── victory_conditions.md   # All paths to victory
│   ├── strategy_guide.md       # In-depth analysis of all 4 AI strategies
│   ├── quick_reference.md      # Tables and calculations for gameplay
│   ├── hidden_information.md   # Deception and bluffing mechanics
│   ├── development_setup.md    # Environment configuration
│   └── api_reference.md        # Code structure and modules
│
├── tests/                      # Test suite (unit, integration, e2e, performance)
├── testing_scripts/            # Validation and simulation scripts
├── maps/                       # Saved map configurations
└── data/                       # Game state snapshots and analysis data
```

## Documentation

Full documentation is available in the [`docs/`](docs/) directory:

- **[Game Rules](docs/game_rules.md)** — complete rules reference
- **[Unit Guide](docs/units_guide.md)** — unit stats, terrain bonuses, and tactics
- **[Terrain System](docs/terrain_system.md)** — terrain types and combat modifiers
- **[Victory Conditions](docs/victory_conditions.md)** — all paths to victory
- **[Strategy Guide](docs/strategy_guide.md)** — in-depth analysis of all 4 AI strategies
- **[Quick Reference](docs/quick_reference.md)** — tables and calculations for gameplay
- **[Hidden Information](docs/hidden_information.md)** — deception and bluffing mechanics
- **[Development Setup](docs/development_setup.md)** — environment configuration
- **[API Reference](docs/api_reference.md)** — code structure and modules

## License

This project is for educational and personal use.
