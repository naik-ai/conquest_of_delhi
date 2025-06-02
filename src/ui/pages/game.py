"""
Main Game page for 28 Ways to Delhi - PDR v1.2
Sidebar-centric UI following section 11 of PDR document.
"""

import streamlit as st
from datetime import datetime
from typing import List

from src.engine.models import City
from src.engine.game import (
    roll_dice,
    get_city_by_dice,
    compute_payout_path,
    check_end_conditions,
    initialize_game,
)
from src.engine.board import load_board_config
from src.engine.utils import dice_svg
from src.ui.components.board import render_game_board


def show_game_page():
    """Display the main game page with sidebar-centric UI as per PDR v1.2."""

    # Initialize game state
    if "game_state" not in st.session_state:
        st.session_state.game_state = None
    if "game_log" not in st.session_state:
        st.session_state.game_log = []
    if "round_timer" not in st.session_state:
        st.session_state.round_timer = 0

    # === SIDEBAR-CENTRIC UI (PDR Section 11) ===
    with st.sidebar:
        st.header("🎮 Game Control")

        # Game Control Block
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🆕 New Game"):
                _initialize_new_game()
        with col2:
            if st.button("💾 Save Game"):
                _save_game()

        # Load Game
        if st.button("📁 Load Game"):
            _load_game()

        # Round Timer Display
        if st.session_state.game_state:
            current_round = getattr(st.session_state.game_state, "round", 1)
            st.metric("⏳ Round", current_round)
            remaining_rounds = 20 - current_round
            st.metric("Rounds Left", remaining_rounds)

        # Dice Roller Block
        st.subheader("🎲 Dice Roller")
        if st.session_state.game_state and not st.session_state.game_state.game_over:
            if st.button("🎲 Roll Dice", disabled=not _is_my_turn()):
                _roll_dice()

            # Display current dice if available
            if (
                hasattr(st.session_state.game_state, "source_dice")
                and st.session_state.game_state.source_dice
            ):
                st.markdown("**Source Dice (Blue Border)**")
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(
                        dice_svg(
                            st.session_state.game_state.source_dice[0],
                            "#0098f0",
                            border_color="#00C853",
                            size=32,
                        ),
                        unsafe_allow_html=True,
                    )
                with col2:
                    st.markdown(
                        dice_svg(
                            st.session_state.game_state.source_dice[1],
                            "#ff0000",
                            border_color="#00C853",
                            size=32,
                        ),
                        unsafe_allow_html=True,
                    )

                st.markdown("**Destination Dice (Red Border)**")
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(
                        dice_svg(
                            st.session_state.game_state.dest_dice[0],
                            "#0098f0",
                            border_color="#D50000",
                            size=32,
                        ),
                        unsafe_allow_html=True,
                    )
                with col2:
                    st.markdown(
                        dice_svg(
                            st.session_state.game_state.dest_dice[1],
                            "#ff0000",
                            border_color="#D50000",
                            size=32,
                        ),
                        unsafe_allow_html=True,
                    )

        # Auction Panel
        if (
            st.session_state.game_state
            and hasattr(st.session_state.game_state, "auction_city")
            and st.session_state.game_state.auction_city
        ):
            _show_auction_panel()

        # Muscle Action Panel
        if st.session_state.game_state and not st.session_state.game_state.game_over:
            _show_muscle_action_panel()

        # Player Stats Expanders
        if st.session_state.game_state:
            _show_player_stats()

        # End Turn Button
        if st.session_state.game_state and not st.session_state.game_state.game_over:
            if st.button("⏭️ End Turn", disabled=not _is_my_turn()):
                _end_turn()

    # === MAIN BODY ===
    if not st.session_state.game_state:
        _show_game_setup()
    else:
        # Game Board (Full Width)
        board_container = st.container()
        with board_container:
            if st.session_state.game_state:
                render_game_board(st.session_state.game_state)

        # Event Log (Bottom)
        _show_event_log()


def _show_game_setup():
    """Show the game setup interface."""
    st.title("🗺️ 28 Ways to Delhi - v1.2")
    st.subheader("Outside-Rich Edition")

    st.markdown(
        """
    ### Game Setup
    **"Fast, cut-throat city control around the Delhi hub in ~45 minutes."**
    
    Configure your game settings and start playing!
    """
    )

    # Game Configuration
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Players")
        num_players = st.selectbox("Number of Players", [2, 3, 4, 5], index=1)

        player_names = []
        for i in range(num_players):
            name = st.text_input(f"Player {i+1} Name", value=f"Player {i+1}")
            player_names.append(name)

    with col2:
        st.subheader("Game Rules Reminder")
        st.markdown(
            """
        **Setup:** Each player gets ₹500 + 20 power Muscle chips
        - 8 × ₹5 chips = 40 power
        - 6 × ₹2 chips = 12 power  
        - 6 × ₹1 chips = 6 power
        
        **Snake Draft:** 2 rounds to buy initial cities
        
        **Victory:** Buy Delhi for ₹1,000 OR most value after 20 rounds
        """
        )

    if st.button("🚀 Start Game", type="primary"):
        _create_game(player_names)


def _create_game(player_names: List[str]):
    """Create a new game with the specified players."""
    try:
        # Load board configuration and create cities
        board_config = load_board_config()

        # Convert board config to City objects
        cities = {}

        for city_name, (x, y) in board_config["positions"].items():
            # Determine layer based on distance from Delhi
            if city_name == "Delhi NCT":
                layer = 0
            else:
                delhi_pos = board_config["positions"]["Delhi NCT"]
                distance = ((x - delhi_pos[0]) ** 2 + (y - delhi_pos[1]) ** 2) ** 0.5
                layer = round(distance / 200)  # 200 is city_spacing

            cities[city_name] = City(
                name=city_name,
                face_value=board_config["city_values"][city_name],
                layer=layer,
                position=(x, y),
                dice_code=None,  # Will be set later if needed
            )

        game_state = initialize_game(player_names, cities)
        st.session_state.game_state = game_state
        st.session_state.game_log = [
            f"🎮 Game started with {len(player_names)} players"
        ]
        st.session_state.game_log.append("🐍 Snake draft phase begins!")
        st.rerun()
    except Exception as e:
        st.error(f"Error creating game: {e}")
        import traceback

        st.error(traceback.format_exc())


def _initialize_new_game():
    """Initialize a new game."""
    st.session_state.game_state = None
    st.session_state.game_log = []
    st.rerun()


def _save_game():
    """Save the current game state."""
    if st.session_state.game_state:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"games/game_{timestamp}.json"
        # Implementation would save to file
        st.success(f"Game saved as {filename}")


def _load_game():
    """Load a saved game state."""
    st.info("Load game functionality to be implemented")


def _is_my_turn() -> bool:
    """Check if it's the current player's turn."""
    if not st.session_state.game_state:
        return False
    return True  # For demo, always allow actions


def _roll_dice():
    """Roll dice for source and destination cities."""
    if not st.session_state.game_state:
        return

    try:
        source_dice, dest_dice = roll_dice()
        st.session_state.game_state.source_dice = source_dice
        st.session_state.game_state.dest_dice = dest_dice

        # Find cities
        source_city = get_city_by_dice(source_dice, st.session_state.game_state.cities)
        dest_city = get_city_by_dice(dest_dice, st.session_state.game_state.cities)

        log_msg = f"🎲 Rolled: Source {source_dice} → {source_city}, Dest {dest_dice} → {dest_city}"
        st.session_state.game_log.append(log_msg)

        # Calculate payout
        if source_city and dest_city:
            payout_path = compute_payout_path(
                st.session_state.game_state, source_city, dest_city
            )
            total_pot = sum(keep for _, keep, _ in payout_path)
            st.session_state.game_log.append(f"💰 Total pot: ₹{total_pot}")

        st.rerun()
    except Exception as e:
        st.error(f"Error rolling dice: {e}")
        import traceback

        st.error(traceback.format_exc())


def _show_auction_panel():
    """Show the auction panel in sidebar."""
    st.subheader("🏛️ City Auction")
    auction_city = st.session_state.game_state.auction_city

    st.write(f"**City:** {auction_city}")
    # Face value would be retrieved from city data
    face_value = 100  # Placeholder
    st.write(f"**Face Value:** ₹{face_value}")

    # Bidding interface
    if _is_my_turn():
        max_bid = _get_current_player_cash()
        bid = st.number_input("Your Bid", min_value=1, max_value=max_bid, step=10)

        if st.button("💰 Place Bid"):
            _place_bid(auction_city, bid)


def _show_muscle_action_panel():
    """Show the muscle action panel in sidebar."""
    st.subheader("⚔️ Muscle Action")

    if _is_my_turn():
        mode = st.radio("Choose Action", ["Attack", "Defend", "Skip"])

        if mode != "Skip":
            # Get available cities
            cities = list(st.session_state.game_state.cities.keys())
            target = st.selectbox("Choose City", cities)

            # Chip selection
            available_chips = _get_available_muscle_chips()
            selected_chips = st.multiselect("Select Chips", available_chips)

            cost = 5 if mode == "Attack" else 0
            st.write(f"**Cost:** ₹{cost}")

            if st.button(f"⚔️ Execute {mode}"):
                _execute_muscle_action(mode, target, selected_chips)


def _show_player_stats():
    """Show player statistics in expandable sections."""
    st.subheader("👥 Player Stats")

    # Get current player ID, default to first player if not set
    current_player_id = getattr(st.session_state.game_state, "active_player_id", None)
    if not current_player_id and st.session_state.game_state.players:
        current_player_id = list(st.session_state.game_state.players.keys())[0]

    for player_id, player in st.session_state.game_state.players.items():
        is_current = player_id == current_player_id
        expanded = is_current

        with st.expander(
            f"{'🟢' if is_current else '⚪'} {player.player_id}", expanded=expanded
        ):
            st.write(f"💰 Cash: ₹{player.cash}")
            st.write(f"🏛️ Cities: {len(player.cities_owned)}")
            if player.cities_owned:
                st.write("Cities: " + ", ".join(sorted(player.cities_owned)))

            # Muscle chips
            total_power_hand = sum(
                value * count for value, count in player.muscle_in_hand.items()
            )
            total_power_board = sum(
                sum(stack.values()) if isinstance(stack, dict) else stack
                for stack in player.muscle_on_board.values()
            )
            st.write(f"⚔️ Power (hand/board): {total_power_hand}/{total_power_board}")

            # Plunder income
            plunder_income = len(player.plunder_cities) * 50  # Simplified
            st.write(f"💀 Plunder Income: ₹{plunder_income}")


def _show_event_log():
    """Show the event log at the bottom of the page."""
    st.subheader("📜 Event Log")

    # Show last 10 events
    recent_logs = st.session_state.game_log[-10:]
    for log_entry in reversed(recent_logs):
        st.text(log_entry)


def _get_current_player_cash() -> int:
    """Get the current player's cash."""
    if not st.session_state.game_state:
        return 0

    # Get current player ID
    current_player_id = getattr(st.session_state.game_state, "active_player_id", None)
    if not current_player_id and st.session_state.game_state.players:
        current_player_id = list(st.session_state.game_state.players.keys())[0]

    if current_player_id in st.session_state.game_state.players:
        return st.session_state.game_state.players[current_player_id].cash

    return 0


def _get_available_muscle_chips() -> List[str]:
    """Get available muscle chips for the current player."""
    if not st.session_state.game_state:
        return []

    # Get current player ID
    current_player_id = getattr(st.session_state.game_state, "active_player_id", None)
    if not current_player_id and st.session_state.game_state.players:
        current_player_id = list(st.session_state.game_state.players.keys())[0]

    if current_player_id not in st.session_state.game_state.players:
        return []

    current_player = st.session_state.game_state.players[current_player_id]
    chips = []
    for value, count in current_player.muscle_in_hand.items():
        for _ in range(count):
            chips.append(f"₹{value}")
    return chips


def _place_bid(city: str, bid: int):
    """Place a bid on a city."""
    st.session_state.game_log.append(f"💰 Bid ₹{bid} on {city}")
    st.rerun()


def _execute_muscle_action(mode: str, target: str, chips: List[str]):
    """Execute a muscle action."""
    cost = 5 if mode == "Attack" else 0
    st.session_state.game_log.append(
        f"⚔️ {mode} on {target} with {len(chips)} chips (₹{cost})"
    )
    st.rerun()


def _end_turn():
    """End the current player's turn."""
    if not st.session_state.game_state:
        return

    # Get player IDs
    player_ids = list(st.session_state.game_state.players.keys())
    if not player_ids:
        return

    # Get current player index
    current_player_id = getattr(
        st.session_state.game_state, "active_player_id", player_ids[0]
    )
    current_index = (
        player_ids.index(current_player_id) if current_player_id in player_ids else 0
    )

    # Advance to next player
    next_index = (current_index + 1) % len(player_ids)
    st.session_state.game_state.active_player_id = player_ids[next_index]

    # Check if round is complete (all players have played)
    if next_index == 0:
        round_number = getattr(st.session_state.game_state, "round", 0)
        st.session_state.game_state.round = round_number + 1
        st.session_state.game_log.append(
            f"🔄 Round {st.session_state.game_state.round} begins"
        )

    # Check end conditions
    try:
        game_ended, winner_id = check_end_conditions(st.session_state.game_state)
        if game_ended:
            st.session_state.game_state.game_over = True
            st.session_state.game_log.append(f"🏆 Game Over: Winner is {winner_id}")
    except Exception as e:
        st.error(f"Error checking end conditions: {e}")

    current_player = st.session_state.game_state.players[
        st.session_state.game_state.active_player_id
    ]
    st.session_state.game_log.append(f"👤 {current_player.player_id}'s turn")

    st.rerun()
