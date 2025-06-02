"""
Module for handling game state persistence.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Tuple

from .models import City, GameState, MuscleStack, Player


def serialize_game_state(game_state: GameState) -> Dict:
    """
    Serialize a GameState object to a dictionary suitable for JSON.

    Args:
        game_state: GameState object to serialize

    Returns:
        Dictionary representation of the game state
    """
    players_data = {}
    for player_id, player in game_state.players.items():
        muscle_on_board = {}
        for city, stack in player.muscle_on_board.items():
            muscle_on_board[city] = {"chips": stack.chips}

        players_data[player_id] = {
            "cash": player.cash,
            "cities_owned": list(player.cities_owned),
            "muscle_in_hand": player.muscle_in_hand,
            "muscle_on_board": muscle_on_board,
            "plunder_cities": list(player.plunder_cities),
        }

    cities_data = {}
    for city_name, city in game_state.cities.items():
        cities_data[city_name] = {
            "face_value": city.face_value,
            "layer": city.layer,
            "position": city.position,
            "dice_code": city.dice_code,
        }

    source_dice = game_state.source_dice if game_state.source_dice else None
    dest_dice = game_state.dest_dice if game_state.dest_dice else None

    return {
        "round": game_state.round,
        "active_player_id": game_state.active_player_id,
        "players": players_data,
        "cities": cities_data,
        "city_owners": game_state.city_owners,
        "muscle_controllers": game_state.muscle_controllers,
        "source_city": game_state.source_city,
        "dest_city": game_state.dest_city,
        "source_dice": source_dice,
        "dest_dice": dest_dice,
        "pot_history": game_state.pot_history,
        "auction_city": game_state.auction_city,
        "auction_bids": game_state.auction_bids,
    }


def deserialize_game_state(data: Dict) -> GameState:
    """
    Deserialize a dictionary into a GameState object.

    Args:
        data: Dictionary representation of the game state

    Returns:
        Deserialized GameState object
    """
    game_state = GameState()

    game_state.round = data.get("round", 0)
    game_state.active_player_id = data.get("active_player_id", "")
    game_state.city_owners = data.get("city_owners", {})
    game_state.muscle_controllers = data.get("muscle_controllers", {})
    game_state.source_city = data.get("source_city")
    game_state.dest_city = data.get("dest_city")
    game_state.source_dice = (
        tuple(data.get("source_dice")) if data.get("source_dice") else None
    )
    game_state.dest_dice = (
        tuple(data.get("dest_dice")) if data.get("dest_dice") else None
    )
    game_state.pot_history = data.get("pot_history", [])
    game_state.auction_city = data.get("auction_city")
    game_state.auction_bids = data.get("auction_bids", [])

    # Deserialize cities
    cities_data = data.get("cities", {})
    for city_name, city_data in cities_data.items():
        dice_code = (
            tuple(city_data.get("dice_code")) if city_data.get("dice_code") else None
        )
        position = tuple(city_data.get("position"))
        game_state.cities[city_name] = City(
            name=city_name,
            face_value=city_data.get("face_value", 0),
            layer=city_data.get("layer", 0),
            position=position,
            dice_code=dice_code,
        )

    # Deserialize players
    players_data = data.get("players", {})
    for player_id, player_data in players_data.items():
        player = Player(
            player_id=player_id,
            cash=player_data.get("cash", 500),
            cities_owned=set(player_data.get("cities_owned", [])),
            muscle_in_hand=player_data.get("muscle_in_hand", {}),
            plunder_cities=set(player_data.get("plunder_cities", [])),
        )

        # Deserialize muscle stacks
        muscle_on_board = {}
        for city, stack_data in player_data.get("muscle_on_board", {}).items():
            muscle_on_board[city] = MuscleStack(
                player_id=player_id,
                chips=stack_data.get("chips", []),
            )
        player.muscle_on_board = muscle_on_board

        game_state.players[player_id] = player

    return game_state


def save_game_round(game_state: GameState, game_id: Optional[str] = None) -> str:
    """
    Save the current game round to a JSON file.

    Args:
        game_state: Current game state
        game_id: Optional game ID

    Returns:
        Path to the saved file
    """
    if not game_id:
        game_id = f"game_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # Create games directory if it doesn't exist
    games_dir = Path("games")
    games_dir.mkdir(exist_ok=True)

    # Save to file
    file_path = games_dir / f"{game_id}_round_{game_state.round}.json"

    with open(file_path, "w") as f:
        json.dump(serialize_game_state(game_state), f, indent=2)

    return str(file_path)


def load_game(file_path: str) -> Tuple[GameState, str]:
    """
    Load a game from a JSON file.

    Args:
        file_path: Path to the JSON file

    Returns:
        Tuple of (game_state, game_id)
    """
    with open(file_path, "r") as f:
        data = json.load(f)

    game_state = deserialize_game_state(data)

    # Extract game_id from file name
    file_name = os.path.basename(file_path)
    game_id = file_name.split("_round_")[0]

    return game_state, game_id


def list_saved_games() -> Dict[str, list]:
    """
    List all saved games.

    Returns:
        Dictionary mapping game IDs to lists of round files
    """
    games_dir = Path("games")
    if not games_dir.exists():
        return {}

    games = {}
    for file in games_dir.glob("*.json"):
        file_name = file.name
        if "_round_" in file_name:
            game_id, _ = file_name.split("_round_")
            if game_id not in games:
                games[game_id] = []
            games[game_id].append(str(file))

    # Sort round files by round number
    for game_id, files in games.items():
        files.sort(key=lambda f: int(f.split("_round_")[1].split(".")[0]))

    return games
