# 🚨 CRITICAL RULES - NEVER TO BE BROKEN 🚨

## 1. Streamlit Application Testing and Debugging

- **ALWAYS** test Streamlit app with `uv run streamlit run app.py`
- **ALWAYS** check if Streamlit server is running before debugging - use existing server
- **NEVER** create multiple Streamlit servers on different ports
- **NEVER** create random `test_` files in root directory
- **ALWAYS** use `tests/` folder for any test-related files
- Use `testing_scripts/` folder for game simulation testing and manual testing scripts

## 2. File Organization for Testing/Debugging

- **ALWAYS** use `tests/` folder to create files used to debug any issue
- **NEVER** add test files to root folder
- Use `testing_scripts/` for manual game testing and simulation scripts
- Keep root directory clean of temporary test files
- **ALWAYS** put new game features in appropriate modules under `src/`

## 3. Environment Management

- **ALWAYS** run code using uv and existing environment
- **ALWAYS** use the pyproject.toml in root location of this repo
- **NEVER** install and create new virtual environments
- **NEVER** bypass the existing uv setup
- **ALWAYS** use `uv run` prefix for commands

# Essential Patterns

## Streamlit Testing Protocol

```bash
# 1. Check if Streamlit server is running
curl -f http://localhost:8501 || echo "Streamlit server not running"

# 2. Start Streamlit app - DO NOT create new apps
uv run streamlit run app.py

# 3. Test game features through browser at http://localhost:8501
# 4. Use browser developer tools for debugging frontend issues
```

## Script Execution Pattern

```bash
# ALWAYS use uv run and -m flag
uv run python -m src.engine.game_logic
uv run python -m src.ui.components.game_board
uv run python -m testing_scripts.test_game_simulation

# All runnable scripts must have:
if __name__ == "__main__":
    # Script logic here
    pass
```

## File Placement Rules

```
✅ CORRECT:
tests/debug/debug_streamlit_issue.py
tests/unit/test_game_engine.py
testing_scripts/test_manual_gameplay.py
src/engine/game_logic.py
src/ui/components/game_board.py

❌ WRONG:
test_something.py (in root)
debug_file.py (in root)
temp_test.py (anywhere in src/)
streamlit_test.py (in root)
```
