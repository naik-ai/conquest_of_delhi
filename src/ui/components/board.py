"""
Game board visualization component for 28 Ways to Delhi.
"""

import streamlit as st
from typing import Dict, Optional, Tuple
from io import BytesIO
import svgwrite
import cairosvg
from PIL import Image

from src.engine.utils import dice_svg
from src.engine.board import load_board_config


def render_game_board(game_state):
    """
    Render the game board with current game state.

    Args:
        game_state: Current game state object
    """
    # Load board configuration
    board_config = load_board_config()
    positions = board_config["positions"]
    connections = board_config["connections"]
    city_values = board_config["city_values"]

    # Board dimensions
    board_width = 2500
    board_height = 2500
    city_size = 80

    # Theme colors
    theme_colors = {
        "board_background": "#ffffff",
        "city_fill": "#000000",
        "city_text": "#ffffff",
        "delhi_fill": "#ff0000",
    }

    # Player colors for ownership display
    player_colors = ["#3366CC", "#DC3912", "#FF9900", "#109618", "#990099"]

    # Source/Destination highlighting
    SOURCE_COLOR = "#00C853"  # Green
    DEST_COLOR = "#D50000"  # Red

    # Create SVG drawing
    dwg = svgwrite.Drawing(size=(board_width, board_height))
    dwg.add(
        dwg.rect(
            insert=(0, 0),
            size=(board_width, board_height),
            fill=theme_colors["board_background"],
        )
    )

    # Get current source and destination cities if available
    source_city = None
    dest_city = None
    if hasattr(game_state, "current_source_dice") and game_state.current_source_dice:
        # Find source city by dice (simplified)
        source_city = _find_city_by_dice(game_state.current_source_dice, positions)
    if hasattr(game_state, "current_dest_dice") and game_state.current_dest_dice:
        # Find destination city by dice (simplified)
        dest_city = _find_city_by_dice(game_state.current_dest_dice, positions)

    # Draw connections (roads)
    drawn_connections = set()
    for city1, city2 in connections:
        key = tuple(sorted([city1, city2]))
        if key in drawn_connections:
            continue
        drawn_connections.add(key)

        x1, y1 = positions[city1]
        x2, y2 = positions[city2]

        # Draw black road base
        dwg.add(
            dwg.line(
                start=(x1, y1),
                end=(x2, y2),
                stroke="black",
                stroke_width=18,
                stroke_linecap="round",
            )
        )

        # Draw white dashed center line
        dwg.add(
            dwg.line(
                start=(x1, y1),
                end=(x2, y2),
                stroke="white",
                stroke_width=6,
                stroke_dasharray=[36, 36],
                stroke_linecap="round",
            )
        )

    # Draw path highlighting if source/dest are available
    if source_city and dest_city:
        _draw_path_highlighting(
            dwg,
            positions,
            source_city,
            dest_city,
            connections,
            SOURCE_COLOR,
            DEST_COLOR,
            city_size,
        )

    # Draw cities
    for city, (x, y) in positions.items():
        # Determine city appearance
        if city == source_city:
            color = theme_colors["city_fill"]
            stroke = SOURCE_COLOR
            stroke_width = max(10, city_size // 4)
        elif city == dest_city:
            color = theme_colors["city_fill"]
            stroke = DEST_COLOR
            stroke_width = max(10, city_size // 4)
        elif city == "Delhi NCT":
            color = theme_colors["delhi_fill"]
            stroke = theme_colors["city_text"]
            stroke_width = 4
        else:
            color = theme_colors["city_fill"]
            stroke = theme_colors["city_text"]
            stroke_width = 4

        # Check for city ownership
        owner = _get_city_owner(city, game_state)
        if owner:
            # Get player index for color
            player_index = next(
                (
                    i
                    for i, p in enumerate(game_state.players.values())
                    if p.player_id == owner
                ),
                0,
            )
            owner_color = player_colors[player_index % len(player_colors)]

            # Draw ownership ring
            dwg.add(
                dwg.circle(
                    center=(x, y),
                    r=city_size + 8,
                    fill="none",
                    stroke=owner_color,
                    stroke_width=6,
                )
            )

        # Check for muscle presence
        muscle_controller = _get_muscle_controller(city, game_state)
        if muscle_controller and muscle_controller != owner:
            # Draw muscle indicator (red ring)
            dwg.add(
                dwg.circle(
                    center=(x, y),
                    r=city_size + 15,
                    fill="none",
                    stroke="#ff4444",
                    stroke_width=4,
                    stroke_dasharray=[10, 5],
                )
            )

        # Draw city circle
        dwg.add(
            dwg.circle(
                center=(x, y),
                r=city_size,
                fill=color,
                stroke=stroke,
                stroke_width=stroke_width,
            )
        )

        # City name
        dwg.add(
            dwg.text(
                city,
                insert=(x, y - 15),
                text_anchor="middle",
                font_family="Arial, sans-serif",
                font_size=24,
                font_weight="bold",
                fill=theme_colors["city_text"],
            )
        )

        # City value
        if city != "Delhi NCT":  # Delhi doesn't show value
            dwg.add(
                dwg.text(
                    f"₹{city_values[city]}",
                    insert=(x, y + 10),
                    text_anchor="middle",
                    font_family="Arial, sans-serif",
                    font_size=20,
                    font_weight="bold",
                    fill=theme_colors["city_text"],
                )
            )

        # Muscle power indicator
        if muscle_controller:
            muscle_power = _get_muscle_power(city, game_state)
            if muscle_power > 0:
                dwg.add(
                    dwg.text(
                        f"⚔️{muscle_power}",
                        insert=(x, y + 35),
                        text_anchor="middle",
                        font_family="Arial, sans-serif",
                        font_size=16,
                        font_weight="bold",
                        fill="#ff4444",
                    )
                )

    # Convert SVG to PNG and display
    svg_str = dwg.tostring()
    try:
        png_bytes = cairosvg.svg2png(bytestring=svg_str.encode("utf-8"))
        image = Image.open(BytesIO(png_bytes))
        st.image(
            image, use_container_width=True, caption="28 Ways to Delhi - Game Board"
        )
    except Exception as e:
        st.error(f"Error rendering board: {e}")
        # Fallback: show SVG directly (might not work in all browsers)
        st.markdown(svg_str, unsafe_allow_html=True)


def _find_city_by_dice(dice_pair: Tuple[int, int], positions: Dict) -> Optional[str]:
    """Find city by dice pair (simplified implementation)."""
    # For now, return a random city based on dice
    # In full implementation, this would use the dice-to-city mapping
    city_names = [name for name in positions.keys() if name != "Delhi NCT"]
    if dice_pair[0] == dice_pair[1]:  # Doubles = Delhi
        return "Delhi NCT"
    # Simple mapping based on dice sum
    index = (dice_pair[0] + dice_pair[1]) % len(city_names)
    return city_names[index]


def _get_city_owner(city: str, game_state) -> Optional[str]:
    """Get the owner of a city."""
    for player in game_state.players.values():
        if city in player.cities_owned:
            return player.player_id
    return None


def _get_muscle_controller(city: str, game_state) -> Optional[str]:
    """Get the muscle controller of a city."""
    for player in game_state.players.values():
        if city in player.muscle_on_board:
            return player.player_id
    return None


def _get_muscle_power(city: str, game_state) -> int:
    """Get the total muscle power on a city."""
    for player in game_state.players.values():
        if city in player.muscle_on_board:
            muscle_stack = player.muscle_on_board[city]
            if isinstance(muscle_stack, dict):
                return sum(muscle_stack.values())
            return muscle_stack
    return 0


def _draw_path_highlighting(
    dwg,
    positions,
    source_city,
    dest_city,
    connections,
    source_color,
    dest_color,
    city_size,
):
    """Draw path highlighting from Delhi to source and destination cities."""
    # Simplified path highlighting - draw direct lines for now
    # In full implementation, this would calculate shortest paths

    delhi_pos = positions["Delhi NCT"]

    if source_city and source_city in positions:
        source_pos = positions[source_city]
        dwg.add(
            dwg.line(
                start=delhi_pos,
                end=source_pos,
                stroke=source_color,
                stroke_width=city_size // 2,
                stroke_linecap="round",
                stroke_opacity=0.7,
            )
        )

    if dest_city and dest_city in positions:
        dest_pos = positions[dest_city]
        dwg.add(
            dwg.line(
                start=delhi_pos,
                end=dest_pos,
                stroke=dest_color,
                stroke_width=city_size // 2,
                stroke_linecap="round",
                stroke_opacity=0.7,
            )
        )
