"""
Board configuration utilities.
"""

import math
from typing import Dict, List, Tuple
import pandas as pd

# Constants
CITY_PER_LAYER = 6  # 6 cities per concentric layer


def calculate_positions(
    cities_data: pd.DataFrame,
    num_layers: int,
    city_per_layer: int,
    board_size: int,
    city_spacing: int,
) -> Dict[str, Tuple[int, int]]:
    """
    Calculate city positions in concentric layers.

    Args:
        cities_data: DataFrame with city names
        num_layers: Number of concentric layers
        city_per_layer: Number of cities per layer
        board_size: Size of the board in pixels
        city_spacing: Spacing between cities

    Returns:
        Dictionary mapping city names to (x, y) positions
    """
    positions = {}
    center_x, center_y = board_size // 2, board_size // 2

    # Place Delhi at the center
    delhi_row = cities_data[cities_data["city"] == "Delhi NCT"]
    if not delhi_row.empty:
        positions[delhi_row.iloc[0]["city"]] = (center_x, center_y)

    # Place other cities in concentric layers
    non_delhi = cities_data[cities_data["city"] != "Delhi NCT"]

    for layer in range(1, num_layers + 1):
        radius = layer * city_spacing

        # Get cities for this layer
        start_idx = (layer - 1) * city_per_layer
        end_idx = start_idx + city_per_layer
        layer_cities = non_delhi.iloc[start_idx:end_idx]

        # Place cities evenly around the circle
        for i, (_, row) in enumerate(layer_cities.iterrows()):
            angle = (i * 2 * math.pi) / city_per_layer
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            positions[row["city"]] = (int(x), int(y))

    return positions


def generate_connections(
    positions: Dict[str, Tuple[int, int]], city_spacing: int
) -> List[Tuple[str, str]]:
    """
    Generate connections between cities.

    Args:
        positions: Dictionary mapping city names to (x, y) positions
        city_spacing: Spacing between cities

    Returns:
        List of (city1, city2) tuples representing connections
    """
    connections = []
    cities = list(positions.keys())

    # Find Delhi
    delhi = next((city for city in cities if city == "Delhi NCT"), None)
    center_pos = positions[delhi] if delhi else None

    # Group cities by layer
    city_layers = {}
    for city, pos in positions.items():
        if city == delhi:
            city_layers[0] = [city]
            continue

        # Calculate layer based on distance from center
        if center_pos:
            distance = math.sqrt(
                (pos[0] - center_pos[0]) ** 2 + (pos[1] - center_pos[1]) ** 2
            )
            layer = round(distance / city_spacing)

            if layer not in city_layers:
                city_layers[layer] = []
            city_layers[layer].append(city)

    # Connect Delhi to the first layer
    if delhi and 1 in city_layers:
        for city in city_layers[1]:
            connections.append((delhi, city))

    # Connect adjacent cities in the same layer
    for layer, layer_cities in city_layers.items():
        if layer == 0:
            continue  # Skip Delhi

        for i, city1 in enumerate(layer_cities):
            # Connect to next city in the layer (circular)
            city2 = layer_cities[(i + 1) % len(layer_cities)]
            connections.append((city1, city2))

            # Connect to city in outer layer (if exists)
            if layer + 1 in city_layers:
                # Find nearest city in outer layer
                outer_cities = city_layers[layer + 1]
                if i < len(outer_cities):  # Simple mapping
                    connections.append((city1, outer_cities[i]))

    return connections


def calculate_city_values(
    positions: Dict[str, Tuple[int, int]],
    connections: List[Tuple[str, str]],
    city_spacing: int,
) -> Dict[str, int]:
    """
    Calculate city values based on layer.

    Args:
        positions: Dictionary mapping city names to (x, y) positions
        connections: List of (city1, city2) tuples representing connections
        city_spacing: Spacing between cities

    Returns:
        Dictionary mapping city names to values
    """
    # Find center (Delhi)
    delhi = next((city for city in positions.keys() if city == "Delhi NCT"), None)
    center_pos = positions[delhi] if delhi else None

    city_values = {}

    # Set values based on layer (distance from center)
    for city, pos in positions.items():
        if city == delhi:
            city_values[city] = 0  # Delhi has no purchasable value
            continue

        if center_pos:
            distance = math.sqrt(
                (pos[0] - center_pos[0]) ** 2 + (pos[1] - center_pos[1]) ** 2
            )
            layer = round(distance / city_spacing)

            # Outside-rich / inside-poor configuration
            value = 100 - (20 * (5 - layer)) if layer <= 5 else 0
            city_values[city] = value

    return city_values
