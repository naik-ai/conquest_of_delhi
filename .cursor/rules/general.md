---
description:
globs:
alwaysApply: true
---
# Conquest of Delhi - Streamlit Game Simulation Engine

**SEE `.cursor/rules/critical_rules.md` FOR UNBREAKABLE RULES - ALWAYS FOLLOW THOSE FIRST**

## Core Technologies
- **Python**: 3.12+ (as specified in pyproject.toml)
- **Frameworks**: Streamlit, Plotly, Pandas, NumPy
- **Dependency Management**: uv (existing pyproject.toml in root)
- **Code Quality**: black and flake8 for formatting and linting

## Code Organization Principles
code_organization_principles = [
    "Follow the Single Responsibility Principle for modules, functions, and classes",
    "Keep game logic separate from UI components",
    "Minimize dependencies between game engine and UI layers",
    "Group related game functionality together (engine, UI, models)",
    "Design functions to avoid side effects when possible",
    "Use appropriate abstraction levels for game simulation processes",
]

## Naming Conventions
naming_conventions = [
    "Variables and Functions: Use snake_case",
    "Classes: Use PascalCase (Player, GameState, CityState)",
    "Constants: Use UPPER_CASE (MAX_ROUNDS, STARTING_GOLD)",
    "Private Methods/Variables: Prefix with underscore _",
    "Type Variables: Use PascalCase with descriptive names",
    "Game Components: Use descriptive names (game_board, player_dashboard)",
    "Streamlit Components: Use clear component names (create_game_board, show_simulation_page)",
    "Game Events: Use past tense (city_captured, unit_moved, battle_resolved)",
]

## Streamlit Component Naming
streamlit_component_naming = """
- Use Verbs: For action functions (show_*, create_*, display_*)
- Use Nouns: For data structures and models
- Use Descriptive Names: For UI components
- Streamlit Patterns:
  - show_simulation_page(): Display main game page
  - create_game_board(): Generate the board visualization
  - create_player_dashboard(): Generate player status display
  - update_game_state(): Modify game state based on actions
"""

## Type Annotations
type_annotations = [
    "Always Use Type Hints: Add type annotations to all function signatures",
    "Use Optional for Nullable Types: `Optional[Type]` for values that might be None",
    "Use Union for Multiple Types: `Union[Type1, Type2]` for values of different types",
    "Use TypedDict for Game Configurations: Define structure of game configs",
    "Use Generic Types: For collections and game containers",
    "Use Enums: For game constants (UnitType, TerrainType, PlayerStrategy)",
]

## Error Handling
error_handling = [
    "Create specific exceptions for different game error types",
    "Handle invalid game states gracefully",
    "Use try/catch for Streamlit state management",
    "Be specific with exception handling (catch specific exceptions)",
    "Avoid empty except blocks (don't swallow exceptions)",
    "Use `raise ... from` to preserve exception context",
    "Always log game errors with context",
    "Validate user inputs in Streamlit widgets",
]

## Game State Management
game_state_guidelines = [
    "Use Streamlit session state for persistent game data",
    "Keep game logic separate from Streamlit state",
    "Implement proper state validation before game actions",
    "Use immutable patterns where possible for game state",
    "Handle concurrent access to game state properly",
    "Implement undo/redo functionality where appropriate",
    "Save/load game state for persistence",
]

## Performance Considerations
performance_guidelines = [
    "Cache expensive game calculations with @st.cache_data",
    "Use efficient data structures for game state",
    "Implement lazy loading for large game boards",
    "Optimize Plotly visualizations for smooth interaction",
    "Batch game state updates to avoid excessive re-renders",
    "Use appropriate data types for game metrics",
    "Monitor memory usage for long-running game sessions",
]

## Game Design and Architecture
game_design_guidelines = [
    "Separate game engine logic from presentation layer",
    "Implement clear interfaces between game components",
    "Use composition over inheritance for game entities",
    "Design for testability with clear input/output functions",
    "Handle edge cases in game rules explicitly",
    "Document game mechanics and rule interactions",
    "Implement configurable game parameters",
]

## Pre-commit and Code Quality
precommit_rules = [
    "Use black for Python code formatting (line length: 88)",
    "Use isort for import sorting with black profile",
    "Use flake8 for linting with relaxed line length (100 chars)",
    "Use pyupgrade for Python syntax modernization",
    "Keep pre-commit configuration simple and reliable",
]

## Quick Commands
```bash
# Run Streamlit app
uv run streamlit run app.py

# Test game components
uv run python -m src.engine.game_logic

# Run game simulation
uv run python -m src.engine.simulation

# Test UI components
uv run python -m src.ui.components.game_board
```
