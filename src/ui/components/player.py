"""
Player UI components.
"""

import streamlit as st
from typing import Dict, List, Optional, Tuple

from src.engine.models import Player


def display_player_stats(player: Player, is_active: bool = False):
    """
    Display a player's stats in a card-like format.

    Args:
        player: Player object
        is_active: Whether this is the active player
    """
    # Define player colors
    player_colors = {
        "A": "#FF0000",  # Red
        "B": "#00C853",  # Green
        "C": "#2196F3",  # Blue
        "D": "#FFC107",  # Amber
        "E": "#9C27B0",  # Purple
    }

    color = player_colors.get(player.player_id, "#000000")

    # Create a card with player info
    card_style = f"""
    <style>
    .player-card-{player.player_id} {{
        border: 2px solid {color};
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 10px;
        background-color: {'#f0f0f0' if is_active else 'white'};
    }}
    .player-header-{player.player_id} {{
        color: {color};
        font-weight: bold;
        margin-bottom: 5px;
    }}
    </style>
    """

    # Active player indicator
    active_indicator = "▶️ " if is_active else ""

    # Player info
    player_html = f"""
    <div class="player-card-{player.player_id}">
        <div class="player-header-{player.player_id}">
            {active_indicator}Player {player.player_id}
        </div>
        <div>Cash: ₹{player.cash}</div>
        <div>Cities: {len(player.cities_owned)}</div>
        <div>Muscle Power: {player.total_power_in_hand} in hand, {player.total_power_on_board} on board</div>
    </div>
    """

    # Render the card
    st.markdown(card_style + player_html, unsafe_allow_html=True)


def display_players_sidebar(players: Dict[str, Player], active_player_id: str):
    """
    Display all player stats in the sidebar.

    Args:
        players: Dictionary of Player objects
        active_player_id: ID of the active player
    """
    st.sidebar.subheader("Players")

    # Display each player
    for player_id, player in players.items():
        is_active = player_id == active_player_id
        display_player_stats(player, is_active)


def muscle_action_form(
    player: Player, city_list: List[str], is_active: bool = False
) -> Optional[Tuple[str, str, List[int]]]:
    """
    Display a form for muscle actions.

    Args:
        player: Player object
        city_list: List of city names
        is_active: Whether this player is active

    Returns:
        Tuple of (action, target_city, chips) if form is submitted, None otherwise
    """
    if not is_active:
        return None

    st.markdown("## Muscle Action")

    action = st.radio(
        "Choose action",
        ["Attack (₹5)", "Defend (₹0)", "Skip"],
        help="Attack costs ₹5. Defend is free but you can only reinforce your own cities.",
    )

    if action == "Skip":
        st.info("Skipping muscle action")
        if st.button("Confirm Skip"):
            return "skip", "", []
        return None

    # Target city
    target_city = st.selectbox("Target City", city_list)

    # Available chips
    available_chips = []
    for value, count in player.muscle_in_hand.items():
        if count > 0:
            available_chips.extend([value] * count)

    if not available_chips:
        st.error("You don't have any muscle chips left!")
        return None

    # Chip selection
    st.write("Select chips to use:")

    # Group chips by value
    chip_counts = {1: 0, 2: 0, 5: 0}
    for value in available_chips:
        chip_counts[value] += 1

    # Create sliders for each chip value
    selected_chips = []

    if chip_counts[1] > 0:
        count_1 = st.slider(
            f"1-power ({chip_counts[1]} available)", 0, chip_counts[1], 0
        )
        selected_chips.extend([1] * count_1)

    if chip_counts[2] > 0:
        count_2 = st.slider(
            f"2-power ({chip_counts[2]} available)", 0, chip_counts[2], 0
        )
        selected_chips.extend([2] * count_2)

    if chip_counts[5] > 0:
        count_5 = st.slider(
            f"5-power ({chip_counts[5]} available)", 0, chip_counts[5], 0
        )
        selected_chips.extend([5] * count_5)

    total_power = sum(selected_chips)
    st.write(f"Total power: {total_power}")

    # Submit button
    submit_label = (
        f"{'Attack' if 'Attack' in action else 'Defend'} with {total_power} power"
    )

    if st.button(submit_label, disabled=total_power == 0):
        return "attack" if "Attack" in action else "defend", target_city, selected_chips

    return None


def auction_form(
    city: str, face_value: int, players: Dict[str, Player], active_player_id: str
) -> Optional[Tuple[str, int]]:
    """
    Display a form for auction bidding.

    Args:
        city: Name of the city being auctioned
        face_value: Face value of the city
        players: Dictionary of Player objects
        active_player_id: ID of the active player

    Returns:
        Tuple of (player_id, bid_amount) if form is submitted, None otherwise
    """
    st.markdown(f"## Auction: {city} (₹{face_value})")

    active_player = players[active_player_id]
    max_bid = min(active_player.cash, face_value)

    bid = st.slider(
        "Your bid",
        min_value=0,
        max_value=max_bid,
        value=max_bid // 2,
        step=10,
        help="Bid must be less than or equal to the face value of the city.",
    )

    if st.button("Place Bid", disabled=bid <= 0):
        return active_player_id, bid

    if st.button("Pass"):
        return active_player_id, 0

    return None
