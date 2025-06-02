"""
Game Board UI Component for Conquest of Delhi
Displays the map with cities, terrain, units, and connections.
"""

import plotly.graph_objects as go
from typing import Dict, Optional

from board_config import CITIES, CONNECTIONS
from src.engine.models import GameState, TerrainType


# Color schemes for different elements
TERRAIN_COLORS = {
    TerrainType.PLAINS: "#90EE90",  # Light green
    TerrainType.FOREST: "#228B22",  # Forest green
    TerrainType.HILLS: "#D2B48C",  # Tan
    TerrainType.DESERT: "#F4A460",  # Sandy brown
}

PLAYER_COLORS = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FECA57", "#FF9FF3"]

UNIT_SYMBOLS = {
    "infantry": "square",
    "cavalry": "diamond",
    "artillery": "triangle-down",
    "archers": "triangle-up",
    "dummy": "circle",
}


def create_game_board(game_state: Optional[GameState] = None) -> go.Figure:
    """
    Create the main game board visualization.
    Shows cities, terrain, connections, and current game state.
    """
    fig = go.Figure()

    # Add city connections first (so they appear behind cities)
    _add_connections(fig)

    # Add cities with terrain coloring
    _add_cities(fig, game_state)

    # Add units if game state provided
    if game_state:
        _add_units(fig, game_state)
        _add_control_indicators(fig, game_state)

    # Configure layout
    fig.update_layout(
        title={
            "text": "Conquest of Delhi - Strategic Board Game",
            "x": 0.5,
            "xanchor": "center",
            "font": {"size": 20},
        },
        width=900,
        height=900,
        showlegend=True,
        legend=dict(x=1.02, y=1),
        xaxis=dict(
            range=[-50, 850], showgrid=False, showticklabels=False, zeroline=False
        ),
        yaxis=dict(
            range=[-50, 850],
            showgrid=False,
            showticklabels=False,
            zeroline=False,
            scaleanchor="x",
            scaleratio=1,
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
    )

    return fig


def _add_connections(fig: go.Figure):
    """Add connection lines between adjacent cities."""
    for city1, city2 in CONNECTIONS:
        pos1 = CITIES[city1].position
        pos2 = CITIES[city2].position

        fig.add_trace(
            go.Scatter(
                x=[pos1[0], pos2[0]],
                y=[pos1[1], pos2[1]],
                mode="lines",
                line=dict(color="lightgray", width=2),
                showlegend=False,
                hoverinfo="skip",
            )
        )


def _add_cities(fig: go.Figure, game_state: Optional[GameState]):
    """Add city markers with terrain coloring."""
    terrain_groups = {}

    # Group cities by terrain type
    for city_name, city_info in CITIES.items():
        terrain = city_info.terrain
        if terrain not in terrain_groups:
            terrain_groups[terrain] = {"names": [], "x": [], "y": [], "info": []}

        terrain_groups[terrain]["names"].append(city_name)
        terrain_groups[terrain]["x"].append(city_info.position[0])
        terrain_groups[terrain]["y"].append(city_info.position[1])

        # Create hover info
        controller = "Neutral"
        accumulated_gold = 0
        if game_state and city_name in game_state.cities:
            city_state = game_state.cities[city_name]
            if not city_state.is_neutral:
                player = game_state.get_player(city_state.controller)
                controller = player.name if player else "Unknown"
            accumulated_gold = city_state.accumulated_gold

        hover_text = (
            f"<b>{city_name}</b><br>"
            f"Terrain: {terrain.value.title()}<br>"
            f"Ring: {city_info.ring}<br>"
            f"Dice Face: {city_info.dice_face}<br>"
            f"Base Income: {city_info.base_income} gold<br>"
            f"Controller: {controller}<br>"
            f"Accumulated Gold: {accumulated_gold}"
        )
        terrain_groups[terrain]["info"].append(hover_text)

    # Add each terrain group as a separate trace
    for terrain, data in terrain_groups.items():
        fig.add_trace(
            go.Scatter(
                x=data["x"],
                y=data["y"],
                mode="markers+text",
                marker=dict(
                    color=TERRAIN_COLORS[terrain],
                    size=[50 if name == "Delhi" else 35 for name in data["names"]],
                    line=dict(color="black", width=3),
                    symbol=[
                        "star" if name == "Delhi" else "circle"
                        for name in data["names"]
                    ],
                ),
                text=data["names"],
                textposition="middle center",
                textfont=dict(size=12, color="black", family="Arial Black"),
                name=f"{terrain.value.title()} Terrain",
                hovertext=data["info"],
                hoverinfo="text",
            )
        )


def _add_units(fig: go.Figure, game_state: GameState):
    """Add unit markers on cities."""
    player_unit_data = {}

    for player in game_state.players:
        player_unit_data[player.player_id] = {
            "x": [],
            "y": [],
            "symbols": [],
            "hover": [],
            "name": player.name,
        }

    # Collect units from all cities
    for city_name, city_state in game_state.cities.items():
        if not city_state.units:
            continue

        city_pos = CITIES[city_name].position

        # Offset units around the city to avoid overlap
        unit_count = len(city_state.units)
        for i, unit in enumerate(city_state.units):
            # Calculate offset position around city
            if unit_count == 1:
                x_offset, y_offset = 0, 0
            else:
                angle = 2 * 3.14159 * i / unit_count
                radius = 25
                x_offset = radius * 1 * (angle / 3.14159)  # Simple linear offset
                y_offset = radius * (0.5 - abs(0.5 - angle / (2 * 3.14159)))

            x = city_pos[0] + x_offset
            y = city_pos[1] + y_offset

            # Determine symbol and hover text
            if unit.is_revealed:
                symbol = UNIT_SYMBOLS.get(unit.unit_type.value, "circle")
                unit_type = unit.unit_type.value.title()
            else:
                symbol = "square"  # Hidden units shown as squares
                unit_type = "Hidden Unit"

            hover_text = f"<b>{unit_type}</b><br>Owner: {player_unit_data[unit.owner_id]['name']}<br>City: {city_name}"

            player_unit_data[unit.owner_id]["x"].append(x)
            player_unit_data[unit.owner_id]["y"].append(y)
            player_unit_data[unit.owner_id]["symbols"].append(symbol)
            player_unit_data[unit.owner_id]["hover"].append(hover_text)

    # Add unit traces for each player
    for i, (player_id, data) in enumerate(player_unit_data.items()):
        if not data["x"]:  # Skip if no units
            continue

        fig.add_trace(
            go.Scatter(
                x=data["x"],
                y=data["y"],
                mode="markers",
                marker=dict(
                    color=PLAYER_COLORS[i % len(PLAYER_COLORS)],
                    size=10,
                    symbol=(
                        data["symbols"][0]
                        if len(set(data["symbols"])) == 1
                        else "square"
                    ),
                    line=dict(color="black", width=1),
                ),
                name=f"{data['name']} Units",
                hovertext=data["hover"],
                hoverinfo="text",
            )
        )


def _add_control_indicators(fig: go.Figure, game_state: GameState):
    """Add visual indicators for city control."""
    for city_name, city_state in game_state.cities.items():
        if city_state.is_neutral:
            continue

        city_pos = CITIES[city_name].position
        player = game_state.get_player(city_state.controller)
        if not player:
            continue

        player_index = game_state.players.index(player)
        color = PLAYER_COLORS[player_index % len(PLAYER_COLORS)]

        # Add colored ring around controlled cities
        ring_size = 25 if city_name == "Delhi" else 18
        fig.add_shape(
            type="circle",
            x0=city_pos[0] - ring_size,
            y0=city_pos[1] - ring_size,
            x1=city_pos[0] + ring_size,
            y1=city_pos[1] + ring_size,
            line=dict(color=color, width=4),
            fillcolor="rgba(0,0,0,0)",  # Transparent fill
        )


def create_player_dashboard(player_id: str, game_state: GameState) -> Dict:
    """
    Create a player dashboard showing their resources and status.
    Returns dictionary with dashboard data.
    """
    player = game_state.get_player(player_id)
    if not player:
        return {}

    # Count units by type across all cities
    unit_counts = {
        "infantry": 0,
        "cavalry": 0,
        "artillery": 0,
        "archers": 0,
        "dummy": 0,
    }
    total_units = 0

    for city_state in game_state.cities.values():
        for unit in city_state.units:
            if unit.owner_id == player_id:
                unit_counts[unit.unit_type.value] += 1
                total_units += 1

    return {
        "name": player.name,
        "strategy": player.strategy.value.replace("_", " ").title(),
        "treasury": player.treasury,
        "cities_controlled": len(player.controlled_cities),
        "total_units": total_units,
        "unit_breakdown": unit_counts,
        "scout_tokens": player.scout_tokens,
        "actions_remaining": player.actions_remaining,
        "battles_won": player.battles_won,
        "cities_captured": player.cities_captured,
    }


def create_dice_results_display(game_state: GameState) -> Dict:
    """
    Create a display of the last dice roll results.
    """
    if not game_state.last_dice_roll:
        return {"message": "No dice rolled yet"}

    dice_roll = game_state.last_dice_roll

    return {
        "round": game_state.round_number,
        "outer_ring_results": dice_roll.outer_ring_results,
        "middle_ring_result": dice_roll.middle_ring_result,
        "inner_ring_result": dice_roll.inner_ring_result,
    }
