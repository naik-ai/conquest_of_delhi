# API Reference

Technical reference for the Conquest of Delhi codebase.

## Architecture

```
app.py                  # Streamlit UI entry point
├── src/engine/         # Core game engine
│   ├── models.py       # Data models
│   ├── game.py         # Game logic
│   ├── board.py        # Board management
│   ├── ai.py           # AI decision making
│   ├── simulation.py   # Simulation framework
│   ├── persistence.py  # Save/load state
│   └── utils.py        # Helpers
├── src/ui/             # Streamlit UI layer
│   ├── components/     # Board, dice, player components
│   └── pages/          # Home, simulation pages
├── strategy.py         # AI strategy implementations
└── map_generator.py    # Map visualization
```

## Core Classes

### GameState

Central game state management and rule enforcement.

```python
class GameState:
    round_number: int
    current_player_index: int
    players: List[Player]
    cities: Dict[str, City]
    game_ended: bool
    winner: Optional[str]
    events_log: List[str]
    board_config: Optional[Dict]
```

Key methods:
- `get_current_player()` — returns the active player
- `advance_turn()` — moves to next player, advances round
- `get_adjacent_cities(city_name)` — returns connected cities
- `_check_victory_conditions()` — checks all win conditions
- `_gold_payout_phase()` — dice rolling and gold distribution

### Player

Player data and AI decision making.

```python
@dataclass
class Player:
    player_id: str
    name: str
    strategy_weights: Dict[Strategy, float]
    gold: int
    treasury: int
    cities_controlled: List[str]
    units: Dict[UnitType, int]
    battles_won: int
    capital_city: Optional[str]
    scout_tokens: int
```

Key methods:
- `get_dominant_strategy()` — returns primary strategy
- `get_strategy_influence(strategy)` — weight for specific strategy (0.0-1.0)

### City

City state management.

```python
@dataclass
class City:
    name: str
    ring: int
    terrain: Optional[TerrainType]
    income: int
    dice_number: int
    accumulated_gold: int
    controller: Optional[str]
    units: Dict[str, Dict[UnitType, int]]
```

## Enums

```python
class UnitType(Enum):
    DUMMY = 0
    INFANTRY = 1
    CAVALRY = 2
    ARTILLERY = 3
    ARCHERS = 4
    KNIGHTS = 5

class TerrainType(Enum):
    PLAINS = 0
    FOREST = 1
    HILLS = 2
    DESERT = 3

class Strategy(Enum):
    ECONOMIC_RUSH = "economic_rush"
    CENTRAL_PUSH = "central_push"
    TERRAIN_SPECIALIST = "terrain_specialist"
    BLUFF_MASTER = "bluff_master"
```

## Core Functions

### Game Simulation

```python
def simulate_player_turn(game_state: GameState, player: Player) -> List[str]:
    """Simulate one complete player turn with AI decision making."""
```

### Battle Resolution

```python
def _attempt_battle_with_deployment(
    game_state: GameState, attacker: Player, target_city: City
) -> bool:
    """Battle simulation with terrain effects. Returns True if attacker wins."""
```

### Power Calculation

```python
def _calculate_army_power(
    player: Player, terrain: Optional[TerrainType], is_attacking: bool
) -> int:
    """Calculate total army power with terrain and defensive bonuses."""
```

### Visualization

```python
def create_game_visualization(game_state: GameState) -> matplotlib.figure.Figure:
    """Create matplotlib visualization of current game board."""
```

### Data Collection

```python
class GameDataCollector:
    def record_turn_data(game_state, phase, player, action_details=""):
        """Record data for specific turn phase."""

    def save_to_csv(filename=None) -> str:
        """Save collected data to CSV file."""
```

## Map Generation

```python
def setup_game_board_page():
    """Main UI for interactive map generation."""

def create_board_visualization(cities_data, terrain_assignments,
                               dice_assignments, connection_matrix) -> plt.Figure:
    """Create visual representation of game board."""

def save_board_configuration(config, filename="maps/default_map.json"):
    """Save board configuration to JSON file."""
```

### Board Config Structure

```python
board_config = {
    "city_positions": {"Delhi": (6.0, 6.0), "City_Name": (x, y)},
    "terrain_assignments": {"City_Name": "plains|forest|hills|desert"},
    "dice_assignments": {"City_Name": 1-6},
    "connection_matrix": {"City_Name": ["Adjacent_City1", "Adjacent_City2"]}
}
```

## Configuration

All game parameters loaded from `game_metadata.json`:

```python
def load_game_metadata() -> Dict[str, Any]:
    with open("game_metadata.json", "r") as f:
        return json.load(f)

GAME_META = load_game_metadata()
MAX_PLAYERS = GAME_META["game_info"]["players"]["max"]
MIN_PLAYERS = GAME_META["game_info"]["players"]["min"]
```

## Streamlit Integration

```python
# Session state management
if "game_state" not in st.session_state:
    st.session_state["game_state"] = GameState(4)

# Trigger simulation
if st.button("Simulate Turn"):
    events = simulate_player_turn(game_state, game_state.get_current_player())
    st.rerun()
```
