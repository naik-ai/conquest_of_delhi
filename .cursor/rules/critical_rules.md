# 🚨 CRITICAL RULES - Game Simulation Essentials 🚨

## 1. Code Structure & Organization

- **ALWAYS** use the modular `src/` directory structure:
  - `src/engine/` - Core game logic and models
  - `src/ui/` - Streamlit UI components and pages
  - `app.py` - Main entry point using src imports
- **NEVER** create files in root directory except main entry points
- **ALWAYS** import from `src.` modules (e.g., `from src.engine.models import GameState`)
- **ALWAYS** maintain the established modular architecture
- **NEVER** move files out of src/ structure

## 2. Linter & Error Handling

- **ALWAYS** ignore linter errors and warnings - focus on functionality
- **NEVER** spend time fixing linter complaints unless code actually breaks
- **ALWAYS** prioritize working Streamlit apps over linter compliance
- **NEVER** let linter errors block development progress
- **ALWAYS** test actual functionality over static analysis

## 3. Streamlit Application Rules

- **ALWAYS** place `st.set_page_config()` as the FIRST Streamlit command in any script
- **ALWAYS** import all modules BEFORE calling `st.set_page_config()` 
- **ALWAYS** use `uv run streamlit run app.py --server.port 8501` for primary app
- **ALWAYS** use modular UI structure with `src/ui/pages/` and `src/ui/components/`
- **ALWAYS** check if Streamlit server is running before debugging
- **NEVER** create multiple Streamlit servers on different ports
- **ALWAYS** use wide layout configuration for board visualization

## 4. Game Metadata Compliance

- **ALWAYS** follow @game_metadata.json for all game mechanics
- **NEVER** deviate from established game rules without updating metadata first
- **ALWAYS** maintain backwards compatibility with existing simulator

## 5. File Organization & Testing

- **ALWAYS** use `tests/` folder for testing with proper subdirectories:
  - `tests/unit/` - Unit tests
  - `tests/integration/` - Integration tests  
  - `tests/e2e/` - End-to-end tests
  - `tests/performance/` - Performance tests
- **ALWAYS** use `testing_scripts/` for game simulation testing
- **NEVER** add test files to root folder
- **ALWAYS** maintain modular src/ structure

## 6. Environment & Dependencies

- **ALWAYS** use uv for all commands: `uv run python <script>`
- **ALWAYS** respect @uv.lock for dependency management
- **NEVER** install packages outside of uv environment
- **NEVER** bypass existing pyproject.toml configuration
- **ALWAYS** use `uv add <package>` to add dependencies

## 7. Git & Version Control

- **ALWAYS** use `git restore <file>` to revert unwanted changes
- **NEVER** delete modular code from src/ without explicit instruction
- **ALWAYS** check git status before major structural changes
- **ALWAYS** preserve existing working modular architecture

## Essential Commands

```bash
# Primary app with modular structure
uv run streamlit run app.py --server.port 8501

# Run all tests
uv run pytest tests/

# Test modular structure
uv run python -c "from src.engine.models import GameState; print('OK')"

# Git restore if needed
git restore app.py
git restore src/
```

## ✅ CORRECT File Structure

```
app.py                           # Main entry point (modular imports)
src/
  ├── engine/                    # Core game logic
  │   ├── models.py             # Game models and classes
  │   ├── simulation.py         # Game simulation logic
  │   ├── ai.py                 # AI strategies
  │   └── __init__.py
  ├── ui/                       # Streamlit UI components
  │   ├── pages/                # Page components
  │   │   ├── home.py
  │   │   └── simulation.py
  │   ├── components/           # Reusable components
  │   │   └── board.py
  │   └── __init__.py
  └── __init__.py
tests/
  ├── unit/                     # Unit tests
  ├── integration/              # Integration tests
  ├── e2e/                      # End-to-end tests
  └── conftest.py               # Test configuration
testing_scripts/                # Game testing scripts
docs/                          # Documentation
game_metadata.json             # Game configuration
```

## ❌ WRONG Structures to Avoid

```
game_logic.py (in root)        # Should be in src/engine/
map_validator.py (in root)     # Should be in src/engine/
test_*.py (in root)           # Should be in tests/
Multiple non-modular imports
Bypassing src/ structure
Ignoring git restore
```

## Import Patterns

```python
# ✅ CORRECT - Modular imports
from src.engine.models import GameState, Player
from src.engine.simulation import simulate_player_turn
from src.ui.components.board import create_game_visualization

# ❌ WRONG - Root imports  
from game_logic import GameState
from map_validator import load_map
```

## Testing Protocol

```bash
# 1. Verify modular structure
uv run python -c "from src.engine.models import GameState; print('Modular structure OK')"

# 2. Test Streamlit app
uv run streamlit run app.py --server.port 8501

# 3. Check HTTP response
curl -s -o /dev/null -w "%{http_code}" http://localhost:8501

# 4. Run tests (ignore linter warnings)
uv run pytest tests/ -v
```
