"""
Conquest of Delhi - Simulation Page
Displays the game board, player dashboards, and simulation controls.
"""

import streamlit as st
from board_config import CITIES, MAX_ROUNDS
from src.ui.components.game_board import (
    create_game_board,
    create_player_dashboard,
)
from src.engine.models import GameState, Player, PlayerStrategy, CityState


def show_simulation_page():
    """Display the main simulation page with game boards."""

    st.title("🏛️ Conquest of Delhi - Game Simulation")

    # Initialize session state
    if "game_state" not in st.session_state:
        st.session_state.game_state = None
        st.session_state.simulation_running = False

    # Sidebar controls
    with st.sidebar:
        st.subheader("🎮 Game Setup")

        # Number of players
        num_players = st.selectbox(
            "Number of Players:",
            options=[2, 3, 4],
            index=2,  # Default to 4 players
            help="Select the number of players for the game",
        )

        # Initialize new game button
        if st.button("🎯 Initialize New Game", use_container_width=True):
            st.session_state.game_state = _create_new_game(num_players)
            st.session_state.simulation_running = False
            st.rerun()

        st.divider()

        # Simulation controls
        st.subheader("🔄 Simulation Controls")

        if st.session_state.game_state:
            current_round = st.session_state.game_state.round_number
            st.metric("Current Round", f"{current_round}/{MAX_ROUNDS}")

            # Simulate round button
            if st.button("▶️ Simulate Round", use_container_width=True):
                if not st.session_state.game_state.game_ended:
                    _simulate_round(st.session_state.game_state)
                    st.rerun()
                else:
                    st.warning("Game is over!")

            # Auto-simulation toggle
            auto_sim = st.checkbox(
                "🔄 Auto-simulate", value=st.session_state.simulation_running
            )
            if auto_sim != st.session_state.simulation_running:
                st.session_state.simulation_running = auto_sim

            if (
                st.session_state.simulation_running
                and not st.session_state.game_state.game_ended
            ):
                # Auto-advance (placeholder - in real implementation would use st.rerun with timer)
                st.info("Auto-simulation enabled. Click 'Simulate Round' to advance.")

        else:
            st.info("Initialize a new game to begin simulation")

    # Main content area
    if st.session_state.game_state is None:
        _show_welcome_screen()
    else:
        _show_game_interface(st.session_state.game_state)


def _show_welcome_screen():
    """Show welcome screen with game instructions."""

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("## 🎭 Welcome to Conquest of Delhi")

        # Show empty board
        fig = create_game_board()
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            """
        ### 🎯 Game Overview
        
        **Conquest of Delhi** is a strategic board game where former generals of the Delhi Empire 
        compete for the throne after the Emperor's death.
        
        **Key Features:**
        - 🗺️ **25 Cities** arranged in concentric rings around Delhi
        - 🎭 **Hidden Deployment** with bluffing mechanics
        - ⚔️ **Terrain-based Combat** with unit matchups
        - 🎲 **Dice-based Gold Economy** for city income
        - 🕵️ **Scouting & Espionage** mechanics
        
        **Victory Conditions:**
        - **Delhi Victory:** Capture Delhi + control 4 inner ring cities
        - **Gold Victory:** Highest treasury after 30 rounds
        
        ### 🎮 How to Start
        1. Choose number of players (2-4) in the sidebar
        2. Click "Initialize New Game" to create a game
        3. Use "Simulate Round" to advance the game turn by turn
        4. Watch the strategic battle unfold!
        """
        )


def _show_game_interface(game_state: GameState):
    """Show the main game interface with boards and information."""

    # Game status header
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Round", f"{game_state.round_number}/{MAX_ROUNDS}")
    with col2:
        current_player = game_state.get_current_player()
        st.metric("Current Player", current_player.name if current_player else "None")
    with col3:
        st.metric("Total Cities", len(CITIES))
    with col4:
        if game_state.winner:
            winner = game_state.get_player(game_state.winner)
            st.metric("Winner", winner.name if winner else "Unknown")
        else:
            st.metric("Status", "Active" if not game_state.game_ended else "Game Over")

    # Main game board
    st.subheader("🗺️ Game Board")
    fig = create_game_board(game_state)
    st.plotly_chart(fig, use_container_width=True)

    # Player dashboards
    st.subheader("👥 Player Status")

    # Create columns for player dashboards
    num_players = len(game_state.players)
    cols = st.columns(num_players)

    for i, player in enumerate(game_state.players):
        with cols[i]:
            dashboard = create_player_dashboard(player.player_id, game_state)

            # Player card
            st.markdown(f"### {dashboard['name']}")
            st.caption(f"Strategy: {dashboard['strategy']}")

            # Key metrics
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Treasury", f"{dashboard['treasury']} gold")
                st.metric("Cities", dashboard["cities_controlled"])
            with col_b:
                st.metric("Actions Left", dashboard.get("actions_remaining", "N/A"))
                st.metric("Units", dashboard["total_units"])

            # Unit breakdown
            if dashboard["unit_breakdown"]:
                st.write("**Units:**")
                for unit_type, count in dashboard["unit_breakdown"].items():
                    if count > 0:
                        st.write(f"- {unit_type.title()}: {count}")

            # Battle stats
            st.write(f"**Battles Won:** {dashboard['battles_won']}")
            st.write(f"**Cities Captured:** {dashboard['cities_captured']}")

    # Game events log
    with st.expander("📜 Game Events Log", expanded=False):
        st.info("Game events will be implemented in future versions")


def _create_new_game(num_players: int) -> GameState:
    """Create a new game with the specified number of players."""

    game_state = GameState()  # Remove invalid parameters

    # Player strategies for variety (using correct enum values)
    strategies = [
        PlayerStrategy.CENTRAL_PUSH,
        PlayerStrategy.ECONOMIC_RUSH,
        PlayerStrategy.TERRAIN_SPECIALIST,
        PlayerStrategy.BLUFF_MASTER,
    ]

    player_names = [
        "General Akbar",
        "General Prithvi",
        "General Shivaji",
        "General Ranjit",
    ]

    # Create players
    for i in range(num_players):
        player = Player(
            player_id=f"player_{i+1}",
            name=player_names[i],
            strategy=strategies[i % len(strategies)],
        )
        game_state.players.append(player)

    # Initialize all cities as neutral
    for city_name, city_info in CITIES.items():
        game_state.cities[city_name] = CityState(
            name=city_name
        )  # Remove invalid info parameter

    # Assign starting positions (Ring 4 - inner ring cities closest to Delhi)
    inner_ring_cities = [
        name for name, info in CITIES.items() if info.ring == 4
    ]  # Ring 4 is now the inner ring

    for i, player in enumerate(game_state.players):
        if i < len(inner_ring_cities):
            starting_city = inner_ring_cities[i]
            player.controlled_cities.add(starting_city)

            # Set city control
            city_state = game_state.cities[starting_city]
            city_state.controller = player.player_id

    return game_state


def _simulate_round(game_state: GameState):
    """Simulate one complete round of the game."""

    # This is a placeholder simulation - in the real implementation,
    # this would contain the actual game logic

    current_player = game_state.get_current_player()
    if not current_player:
        return

    # Add some random income
    for player in game_state.players:
        income = 0
        for city_name in player.controlled_cities:
            city_state = game_state.cities.get(city_name)
            if city_state:
                city_info = CITIES.get(city_name)
                if city_info:
                    income += city_info.base_income
        player.add_gold(income)

    # Advance to next player
    game_state.next_player()

    # Check victory conditions
    game_state.check_victory_conditions()


# Placeholder for future game simulation logic
def simulate_player_turn(game_state: GameState, player: Player):
    """Simulate a single player's turn (placeholder)."""
    pass
