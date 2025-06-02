# Quick Commands Reference

## Environment Setup

```bash
# Use existing environment (REQUIRED)
uv shell

# Install dependencies (if needed)
uv sync

# Check environment
uv --version
```

## Streamlit Testing Protocol

```bash
# 1. Check Streamlit server status
curl -f http://localhost:8501 || echo "Streamlit server not running"

# 2. Start Streamlit app (if needed)
uv run streamlit run app.py

# 3. Test game features through browser
# Navigate to http://localhost:8501

# 4. Test specific game components
uv run python -c "from src.ui.components.game_board import create_game_board; print('Game board OK')"
```

## Running Game Scripts

```bash
# Always use -m flag for scripts
uv run python -m src.engine.game_logic
uv run python -m src.engine.simulation
uv run python -m testing_scripts.test_game_simulation

# Check game dependencies
uv run python -c "import streamlit; print('Streamlit OK')"
uv run python -c "import plotly; print('Plotly OK')"
uv run python -c "import pandas; print('Pandas OK')"
```

## Code Quality

```bash
# Run pre-commit on specific files
uv run pre-commit run --files src/engine/game_logic.py

# Run pre-commit on all staged files
uv run pre-commit run

# Format specific game files
uv run black src/engine/
uv run black src/ui/
```

## Game Testing Operations

```bash
# Test game engine
uv run python -m pytest tests/unit/test_game_engine.py

# Test UI components
uv run python -m pytest tests/unit/test_ui_components.py

# Test game simulation
uv run python -m pytest tests/integration/test_simulation.py

# Run full game simulation
uv run python -m src.engine.simulation
```

## Testing Commands

```bash
# Run unit tests
uv run python -m pytest tests/unit/

# Run integration tests
uv run python -m pytest tests/integration/

# Run Streamlit component tests
uv run python -m pytest tests/ui/

# Run manual game test scripts
uv run python -m testing_scripts.test_gameplay_mechanics
```

## Debugging Protocol

```bash
# Create debug file (ALWAYS in tests/debug/)
touch tests/debug/debug_game_issue_$(date +%Y%m%d).py

# Common debugging checks
uv run python -c "import streamlit as st; print('Streamlit OK')"
uv run python -c "import plotly.graph_objects as go; print('Plotly OK')"
uv run python -c "from src.engine.models import GameState; print('Game models OK')"
```

## Common Error Fixes

```bash
# Fix import issues
uv run python -m isort src/

# Fix formatting
uv run python -m black src/

# Check for unused imports
uv run python -m flake8 src/ --select=F401
```

## Game-Specific Debugging Commands

```bash
# Check Streamlit app status
curl -f http://localhost:8501

# Start Streamlit app
uv run streamlit run app.py

# Test game engine components
uv run python -m src.engine.game_logic

# Test game board rendering
uv run python -m src.ui.components.game_board

# Check game state management
uv run python -c "from src.engine.models import GameState, Player; gs = GameState(); print('Game state OK')"

# Test city configurations
uv run python -c "from board_config import CITIES; print(f'Loaded {len(CITIES)} cities')"

# Run gameplay simulation
uv run python -m src.engine.simulation

# Test player dashboard
uv run python -m src.ui.components.player_dashboard
```

## Streamlit Development Patterns

```bash
# Run with auto-reload (default)
uv run streamlit run app.py

# Run on different port
uv run streamlit run app.py --server.port 8502

# Run with specific config
uv run streamlit run app.py --server.headless true

# Clear cache and restart
# Use Ctrl+C to stop, then restart with:
uv run streamlit run app.py
```

## Pre-commit Configuration

- Black (line length: 88)
- isort (with black profile)
- flake8 (max line length: 100)
- pyupgrade (Python 3.12+)
- yamllint (relaxed)
- Basic file checks (no trailing whitespace, etc.)
