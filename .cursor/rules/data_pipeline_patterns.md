# Game Simulation Patterns

## Streamlit State Management

```python
# ALWAYS manage game state safely in Streamlit
def initialize_game_state() -> None:
    """Initialize game state if not already present."""
    if "game_state" not in st.session_state:
        st.session_state.game_state = GameState()
        st.session_state.current_player = 0
        st.session_state.round_number = 1
    
def update_game_state_safely(updates: Dict[str, Any]) -> None:
    """Update game state with validation."""
    if "game_state" in st.session_state:
        game_state = st.session_state.game_state
        for key, value in updates.items():
            if hasattr(game_state, key):
                setattr(game_state, key, value)
```

## Game Board Visualization Pattern

```python
# ALWAYS use Plotly for interactive game boards
def create_game_board(game_state: Optional[GameState] = None) -> go.Figure:
    """Create interactive game board with Plotly."""
    fig = go.Figure()
    
    # Add city nodes
    for city_name, city_info in CITIES.items():
        color = get_city_color(city_name, game_state)
        size = get_city_size(city_info.ring)
        
        fig.add_trace(go.Scatter(
            x=[city_info.x], y=[city_info.y],
            mode='markers+text',
            marker=dict(size=size, color=color),
            text=city_name,
            name=f"Ring {city_info.ring}",
            hovertemplate=f"<b>{city_name}</b><br>Ring: {city_info.ring}<br>Terrain: {city_info.terrain}"
        ))
    
    return fig
```

## Player Action Validation Pattern

```python
# ALWAYS validate player actions before execution
def validate_player_action(action: PlayerAction, game_state: GameState) -> Tuple[bool, str]:
    """Validate if a player action is legal."""
    try:
        current_player = game_state.get_current_player()
        if not current_player:
            return False, "No current player found"
            
        if action.player_id != current_player.player_id:
            return False, "Not this player's turn"
            
        if action.actions_used >= 4:
            return False, "Player has used all 4 actions this turn"
            
        # Action-specific validation
        if action.action_type == ActionType.MOVE:
            return validate_move_action(action, game_state)
        elif action.action_type == ActionType.ATTACK:
            return validate_attack_action(action, game_state)
            
        return True, "Action is valid"
    except Exception as e:
        return False, f"Validation error: {str(e)}"
```

## Game State Persistence Pattern

```python
# ALWAYS implement save/load for game states
def save_game_state(game_state: GameState, filename: str) -> bool:
    """Save game state to file."""
    try:
        game_data = {
            "players": [player.model_dump() for player in game_state.players],
            "cities": {name: city.model_dump() for name, city in game_state.cities.items()},
            "round_number": game_state.round_number,
            "current_player_index": game_state.current_player_index,
            "game_ended": game_state.game_ended,
            "winner": game_state.winner
        }
        
        with open(f"saves/{filename}.json", 'w') as f:
            json.dump(game_data, f, indent=2)
        return True
    except Exception as e:
        logging.error(f"Failed to save game state: {e}")
        return False

def load_game_state(filename: str) -> Optional[GameState]:
    """Load game state from file."""
    try:
        with open(f"saves/{filename}.json", 'r') as f:
            game_data = json.load(f)
        
        game_state = GameState()
        game_state.players = [Player.model_validate(p) for p in game_data["players"]]
        game_state.cities = {name: CityState.model_validate(city) for name, city in game_data["cities"].items()}
        game_state.round_number = game_data["round_number"]
        game_state.current_player_index = game_data["current_player_index"]
        game_state.game_ended = game_data["game_ended"]
        game_state.winner = game_data.get("winner")
        
        return game_state
    except Exception as e:
        logging.error(f"Failed to load game state: {e}")
        return None
```

## Combat Resolution Pattern

```python
# ALWAYS implement deterministic combat with clear logging
def resolve_combat(attacker_units: List[Unit], defender_units: List[Unit], 
                  terrain_type: TerrainType) -> CombatResult:
    """Resolve combat between two armies."""
    attacker_power = calculate_army_power(attacker_units, terrain_type)
    defender_power = calculate_army_power(defender_units, terrain_type)
    
    result = CombatResult(
        attacker_power=attacker_power,
        defender_power=defender_power,
        winner="attacker" if attacker_power > defender_power else "defender",
        casualties=[]
    )
    
    # Calculate casualties
    if abs(attacker_power - defender_power) <= 2:
        # Close battle - both sides take casualties
        if result.winner == "attacker":
            result.casualties.append(("attacker", select_casualty(attacker_units)))
        else:
            result.casualties.append(("defender", select_casualty(defender_units)))
    
    return result

def calculate_army_power(units: List[Unit], terrain: TerrainType) -> int:
    """Calculate total power of army with terrain bonuses."""
    total_power = 0
    for unit in units:
        base_power = unit.get_base_power()
        if unit.preferred_terrain == terrain:
            total_power += base_power * 2
        else:
            total_power += base_power
    return total_power
```

## Streamlit Component Caching Pattern

```python
# ALWAYS cache expensive visualizations
@st.cache_data
def generate_player_dashboard_data(player_id: str, game_state: GameState) -> Dict[str, Any]:
    """Generate dashboard data for a player (cached)."""
    player = game_state.get_player(player_id)
    if not player:
        return {}
    
    return {
        "name": player.name,
        "strategy": player.strategy.value,
        "treasury": player.treasury,
        "cities_controlled": len(player.controlled_cities),
        "total_units": sum(len(units) for units in player.units.values()),
        "unit_breakdown": {unit_type.value: len(units) 
                          for unit_type, units in player.units.items()},
        "battles_won": player.battles_won,
        "cities_captured": player.cities_captured
    }

@st.cache_data
def calculate_victory_progress(game_state: GameState) -> Dict[str, float]:
    """Calculate victory progress for each player (cached)."""
    progress = {}
    for player in game_state.players:
        # Calculate based on multiple victory conditions
        delhi_progress = calculate_delhi_victory_progress(player, game_state)
        gold_progress = calculate_gold_victory_progress(player, game_state)
        progress[player.player_id] = max(delhi_progress, gold_progress)
    return progress
```

## Game-Specific Rules

- Use `PlayerStrategy` enum for AI behavior types
- Add `created_at` timestamp to all game events
- Convert all game metrics to appropriate types before display
- Use `@st.cache_data` for expensive game calculations
- Implement proper turn-based mechanics with action limits
- Cache board visualizations to avoid re-rendering
- Use composition pattern for game entities (Player has Units, not inherits)
