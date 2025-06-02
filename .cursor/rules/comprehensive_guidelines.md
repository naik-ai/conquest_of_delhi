# Comprehensive Game Development Guidelines

## Core Technologies

- **Python**: 3.12+ (as specified in pyproject.toml)
- **Frameworks**: Streamlit, Plotly, Pandas, NumPy
- **Dependency Management**: uv (existing pyproject.toml in root)
- **Code Quality**: black and flake8 for formatting and linting
- **Game Engine**: Custom engine with state management

## Advanced Game Simulation Patterns

### Memory and Performance Management

```python
memory_performance_patterns = [
    "Cache expensive game calculations to avoid recomputation",
    "Use efficient data structures for game state storage",
    "Clear old game states from memory after saving",
    "Monitor memory usage during long game sessions",
    "Use lazy loading for large game boards",
    "Implement data sampling for AI testing scenarios",
    "Profile memory usage of game logic operations",
    "Use generators for processing large datasets of game moves",
]

# Example: Memory-efficient game state management
def process_game_moves(moves: List[GameMove], batch_size: int = 100):
    total_processed = 0
    for i in range(0, len(moves), batch_size):
        batch = moves[i:i + batch_size]
        for move in batch:
            validate_and_apply_move(move)
            total_processed += 1
        logging.info(f"Processed {total_processed} moves")
        # Clear processed moves from memory
        del batch
```

### Advanced Streamlit Caching Strategies

```python
caching_patterns = [
    "Use @st.cache_data for expensive game calculations",
    "Use @st.cache_resource for one-time initializations",
    "Create cache keys using game state hash",
    "Implement cache invalidation when game state changes",
    "Cache expensive board visualizations for 30-60 seconds",
    "Use different cache TTLs based on game component complexity",
    "Log cache performance for monitoring",
    "Avoid caching player-specific sensitive data",
]

@st.cache_data(ttl=30)
def calculate_victory_conditions(game_state_hash: str, players_data: dict):
    """Cache victory condition calculations for 30 seconds."""
    return analyze_victory_conditions(players_data)

@st.cache_resource
def initialize_game_board():
    """Cache board initialization - only runs once."""
    return create_optimized_board_layout()
```

### Game Data Validation and Integrity

```python
game_data_quality = [
    "Implement game rule validation using Pydantic models",
    "Add game state consistency checks",
    "Validate player actions against current game state",
    "Check for illegal moves and handle appropriately",
    "Monitor game progression for rule violations",
    "Implement game state rollback for invalid states",
    "Use statistical tests for detecting cheating patterns",
    "Document game rule assumptions and edge cases",
]

class GameRuleValidator:
    def __init__(self, game_rules: GameRules):
        self.game_rules = game_rules

    def validate_player_action(self, action: PlayerAction, game_state: GameState) -> Tuple[bool, List[str]]:
        errors = []
        
        # Validate turn order
        if action.player_id != game_state.current_player_id:
            errors.append("Not this player's turn")
        
        # Validate action limits
        if action.actions_used >= self.game_rules.max_actions_per_turn:
            errors.append("Player has exceeded action limit")
        
        # Validate specific action rules
        if action.action_type == ActionType.MOVE:
            if not self.validate_move_action(action, game_state):
                errors.append("Invalid move action")
        
        return len(errors) == 0, errors
```

## Streamlit UI/UX Best Practices

### Component Organization

```python
streamlit_guidelines = [
    "Separate game logic from UI presentation",
    "Use clear component hierarchy (pages > components > widgets)",
    "Implement responsive layouts with columns",
    "Use appropriate widget types for game interactions",
    "Provide clear feedback for user actions",
    "Handle loading states gracefully",
    "Implement error boundaries for robust UI",
    "Use consistent styling across components",
]
```

### Interactive Game Design

```python
interaction_patterns = [
    "Use plotly for interactive game boards",
    "Implement hover effects for game information",
    "Provide click handlers for game actions",
    "Use forms for complex player inputs",
    "Implement real-time game state updates",
    "Provide undo/redo functionality where appropriate",
    "Use progress bars for turn-based actions",
    "Implement keyboard shortcuts for power users",
]
```

## Game State Management

```python
state_management_guidelines = [
    "Use Streamlit session state for persistent game data",
    "Implement proper state serialization/deserialization",
    "Validate state changes before applying",
    "Use immutable patterns where possible",
    "Handle concurrent state access properly",
    "Implement game state versioning",
    "Provide state rollback mechanisms",
    "Log all state changes for debugging",
]
```

## Performance Optimization for Games

```python
game_performance = [
    "Optimize game board rendering with efficient algorithms",
    "Use appropriate data structures for fast lookups",
    "Cache frequently accessed game calculations",
    "Implement lazy evaluation for complex game rules",
    "Batch multiple game updates together",
    "Use efficient pathfinding algorithms",
    "Optimize combat resolution calculations",
    "Profile game logic performance regularly",
]
```

## Game Logic and AI Testing

### Unit Testing for Games

```python
game_unit_testing = [
    "Test game rule enforcement independently",
    "Mock random elements for deterministic tests",
    "Test game state transitions explicitly",
    "Use factory patterns for test game states",
    "Test edge cases in game mechanics",
    "Keep game tests fast and independent",
    "Use descriptive test names for game scenarios",
    "Test both valid and invalid player actions",
]
```

### Integration Testing for Game Systems

```python
game_integration_testing = [
    "Test complete game flows from start to finish",
    "Test AI player behavior in various scenarios",
    "Test multiplayer interaction patterns",
    "Use realistic game scenarios for testing",
    "Test game state persistence and loading",
    "Test UI interactions with game engine",
    "Validate game balance through simulation",
]
```

### Game Balance and Analytics

```python
game_analytics = [
    "Track player action patterns",
    "Monitor game length and completion rates",
    "Analyze victory condition frequency",
    "Test different starting configurations",
    "Measure player engagement metrics",
    "Identify dominant strategies through data",
    "A/B test game rule variations",
    "Monitor for unexpected player behaviors",
]
```

## Security for Game Applications

```python
game_security = [
    "Validate all player inputs on server side",
    "Prevent cheating through client-side validation only",
    "Implement rate limiting for actions",
    "Secure game state from manipulation",
    "Protect against replay attacks",
    "Implement proper session management",
    "Log suspicious player behavior",
    "Use secure random number generation",
]
```

## Logging and Monitoring for Games

```python
game_logging = [
    "Log all player actions with timestamps",
    "Track game performance metrics",
    "Monitor for game rule violations",
    "Log AI decision-making processes",
    "Track user engagement patterns",
    "Monitor system performance during gameplay",
    "Implement game event correlation",
    "Use structured logging for game analytics",
]

class GameLogger:
    def log_player_action(self, player_id: str, action: PlayerAction, game_state: GameState):
        log_data = {
            "event_type": "player_action",
            "player_id": player_id,
            "action_type": action.action_type.value,
            "game_round": game_state.round_number,
            "timestamp": datetime.utcnow(),
            "game_state_hash": hash(game_state)
        }
        logging.info(json.dumps(log_data))
```

## Game Design Patterns

### Strategy Pattern for Player AI

```python
# Different AI strategies for players
class PlayerStrategy(ABC):
    @abstractmethod
    def decide_action(self, game_state: GameState, player: Player) -> PlayerAction:
        pass

class AggressiveStrategy(PlayerStrategy):
    def decide_action(self, game_state: GameState, player: Player) -> PlayerAction:
        # Implement aggressive AI behavior
        return self.find_attack_action(game_state, player)

class EconomicStrategy(PlayerStrategy):
    def decide_action(self, game_state: GameState, player: Player) -> PlayerAction:
        # Implement economic-focused AI behavior
        return self.find_economic_action(game_state, player)
```

### Observer Pattern for Game Events

```python
# Event system for game notifications
class GameEventManager:
    def __init__(self):
        self.observers = []
    
    def subscribe(self, observer):
        self.observers.append(observer)
    
    def notify(self, event: GameEvent):
        for observer in self.observers:
            observer.handle_event(event)

class UIObserver:
    def handle_event(self, event: GameEvent):
        if event.type == "city_captured":
            st.success(f"City {event.city_name} captured!")
        elif event.type == "battle_won":
            st.info(f"Battle won by {event.winner}!")
```
