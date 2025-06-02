"""
Core game engine for 28 Ways to Delhi.
"""

import random
from copy import deepcopy
from typing import Dict, List, Optional, Set, Tuple, Union

from .models import City, GameState, MuscleStack, Player


class InvalidMove(Exception):
    """Exception raised for invalid game moves."""

    pass


class InsufficientFunds(Exception):
    """Exception raised when a player doesn't have enough cash."""

    pass


class OutOfChips(Exception):
    """Exception raised when a player doesn't have the requested muscle chips."""

    pass


class InvalidBid(Exception):
    """Exception raised for invalid auction bids."""

    pass


def roll_dice() -> Tuple[Tuple[int, int], Tuple[int, int]]:
    """
    Roll 2 pairs of dice for source and destination cities.
    Re-rolls if both source and destination are Delhi (doubles).

    Returns:
        A tuple of two tuples, each representing a dice roll:
        ((source_die1, source_die2), (dest_die1, dest_die2))
    """
    while True:
        source_dice = (random.randint(1, 6), random.randint(1, 6))
        dest_dice = (random.randint(1, 6), random.randint(1, 6))

        # Re-roll if both source and destination would be Delhi (doubles)
        if source_dice[0] == source_dice[1] and dest_dice[0] == dest_dice[1]:
            continue

        return source_dice, dest_dice


def get_city_by_dice(dice: Tuple[int, int], city_map: Dict[str, City]) -> Optional[str]:
    """
    Find a city by its dice code.

    Args:
        dice: Tuple representing a dice roll (die1, die2)
        city_map: Dictionary mapping city names to City objects

    Returns:
        City name if found, None otherwise
    """
    for city_name, city in city_map.items():
        if city.dice_code == dice:
            return city_name

    # If roll is double, it's Delhi
    if dice[0] == dice[1]:
        return "Delhi NCT"

    return None


def compute_payout_path(
    game_state: GameState, source: str, destination: str
) -> List[Tuple[str, int, int]]:
    """
    Compute the payout path from source to destination.

    Args:
        game_state: Current game state
        source: Source city name
        destination: Destination city name

    Returns:
        List of tuples (city, keep, pass_on) representing the payout for each city
    """
    # Get the face value of the source city
    source_city = game_state.cities[source]
    # Pot starts with 10% of source city value + 50 from Delhi
    pot_total = int(source_city.face_value * 0.1) + 50

    # Start with source layer and work inwards to Delhi
    result = []

    # Simplified path for Delhi to every city (always direct)
    if source == "Delhi NCT":
        result.append((source, pot_total, 0))
        return result

    # Simplified path for all other cities via Delhi
    if source != "Delhi NCT":
        current_pot = pot_total
        # Source to Delhi path
        cities_in_path = sorted(
            [c for c in game_state.cities.values() if c.name != "Delhi NCT"],
            key=lambda c: c.layer,
            reverse=True,
        )

        for city in cities_in_path:
            if city.name == source or city.layer < source_city.layer:
                keep = current_pot // 2
                pass_on = current_pot - keep
                result.append((city.name, keep, pass_on))
                current_pot = pass_on

            # Reached Delhi
            if city.layer == 1:
                result.append(("Delhi NCT", current_pot, 0))
                break

        # Now from Delhi to destination (if not Delhi)
        if destination != "Delhi NCT":
            dest_city = game_state.cities[destination]
            # Money flows outward from Delhi
            remaining_pot = result[-1][1]  # Amount Delhi kept

            # Reset result to only include Delhi's portion
            result = [("Delhi NCT", remaining_pot // 2, remaining_pot // 2)]
            current_pot = remaining_pot // 2

            # Path from Delhi to destination
            cities_to_dest = sorted(
                [c for c in game_state.cities.values() if c.name != "Delhi NCT"],
                key=lambda c: c.layer,
            )

            for city in cities_to_dest:
                if city.layer > 1 and city.layer <= dest_city.layer:
                    keep = current_pot // 2
                    pass_on = current_pot - keep
                    result.append((city.name, keep, pass_on))
                    current_pot = pass_on

                    if city.name == destination:
                        break

    return result


def resolve_muscle(
    game_state: GameState, attacker_id: str, city: str, chips: List[int]
) -> Tuple[str, int]:
    """
    Resolve a muscle action.

    Args:
        game_state: Current game state
        attacker_id: ID of the player launching the attack
        city: Name of the city being attacked
        chips: List of muscle chip values to use

    Returns:
        Tuple of (winner_id, stolen_percentage)

    Raises:
        OutOfChips: If the player doesn't have the requested chips
        InvalidMove: If the move is invalid
    """
    attacker = game_state.players[attacker_id]

    # Check if player has the chips
    chip_counts = {}
    for chip in chips:
        chip_counts[chip] = chip_counts.get(chip, 0) + 1

    for value, count in chip_counts.items():
        if attacker.muscle_in_hand.get(value, 0) < count:
            raise OutOfChips(f"Player doesn't have {count} chips of value {value}")

    # Calculate attack power
    attack_power = sum(chips)

    # Check if city is already controlled by someone
    current_controller = game_state.muscle_controllers.get(city)
    defense_power = 0

    if current_controller:
        defender = game_state.players[current_controller]
        stack = defender.muscle_on_board.get(city)
        if stack:
            defense_power = stack.power

    # Determine winner
    winner_id = attacker_id if attack_power > defense_power else current_controller
    if attack_power == defense_power and current_controller:
        winner_id = current_controller  # Defender wins ties

    # Stolen percentage is always 50%
    stolen_percentage = (
        50 if winner_id == attacker_id and winner_id != current_controller else 0
    )

    return winner_id, stolen_percentage


def run_auction(
    game_state: GameState, city: str, bids: List[Tuple[str, int]]
) -> Optional[str]:
    """
    Run an auction for a city.

    Args:
        game_state: Current game state
        city: Name of the city being auctioned
        bids: List of (player_id, bid_amount) tuples

    Returns:
        ID of the winning player, or None if no winner

    Raises:
        InvalidBid: If a bid is invalid
    """
    if not bids:
        return None

    valid_bids = []

    # Validate all bids
    for player_id, amount in bids:
        player = game_state.players[player_id]

        # Check that the player has enough cash
        if player.cash < amount:
            raise InvalidBid(f"Player {player_id} doesn't have {amount} cash")

        valid_bids.append((player_id, amount))

    # Sort bids by amount (highest first)
    valid_bids.sort(key=lambda x: x[1], reverse=True)

    # The highest bid wins
    if valid_bids:
        return valid_bids[0][0]

    return None


def check_end_conditions(game_state: GameState) -> Tuple[bool, Optional[str]]:
    """
    Check if the game has ended.

    Args:
        game_state: Current game state

    Returns:
        Tuple of (game_ended, winner_id)
    """
    # Delhi purchase win condition
    delhi_owner = game_state.city_owners.get("Delhi NCT")
    if delhi_owner:
        return True, delhi_owner

    # Round limit reached
    if game_state.round >= 20:
        # Calculate final scores
        scores = {}
        for player_id, player in game_state.players.items():
            # Cash + face value of cities
            score = player.cash
            for city_name in player.cities_owned:
                city = game_state.cities[city_name]
                score += city.face_value

            # Add 50% of plundered cities' value
            for city_name in player.plunder_cities:
                city = game_state.cities[city_name]
                score += int(city.face_value * 0.5)

            scores[player_id] = score

        # Find the player with the highest score
        max_score = 0
        winner_id = None

        for player_id, score in scores.items():
            if score > max_score:
                max_score = score
                winner_id = player_id

        return True, winner_id

    return False, None


def initialize_game(players: List[str], cities: Dict[str, City]) -> GameState:
    """
    Initialize a new game state.

    Args:
        players: List of player IDs
        cities: Dictionary of City objects keyed by name

    Returns:
        New GameState object
    """
    game_state = GameState()
    game_state.cities = cities

    # Create players
    for player_id in players:
        game_state.players[player_id] = Player(player_id=player_id)

    # Set first player randomly
    game_state.active_player_id = random.choice(players)

    return game_state
