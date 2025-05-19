import math
import pandas as pd
from typing import Dict, List, Tuple

# --- Board Config ---

CITY_PER_LAYER = 6


# Utility to get number of layers for a given city count (including Delhi)
def get_layers_for_city_count(city_count: int) -> int:
    if city_count == 25:
        return 4  # 4 layers of 6 + Delhi
    elif city_count == 30:
        return 5  # 5 layers of 6 + Delhi
    else:
        raise ValueError("Only 25 or 30 cities supported.")


# --- Board Logic ---
def calculate_positions(
    cities_data: pd.DataFrame,
    num_layers: int,
    city_per_layer: int,
    board_size: int,
    city_spacing: int,
) -> Dict[str, Tuple[float, float]]:
    """
    Place cities in concentric layers around Delhi.
    """
    positions = {}
    center_pos = (board_size / 2, board_size / 2)
    # Delhi always in center
    if "Delhi NCT" in cities_data["city"].values:
        positions["Delhi NCT"] = center_pos
        remaining_cities = cities_data[cities_data["city"] != "Delhi NCT"].copy()
    else:
        center_city = cities_data.iloc[0]["city"]
        positions[center_city] = center_pos
        remaining_cities = cities_data[cities_data["city"] != center_city].copy()
    remaining_cities = remaining_cities.sort_values("contribution", ascending=False)
    cities_used = 0
    for layer in range(1, num_layers + 1):
        layer_cities_count = min(city_per_layer, len(remaining_cities) - cities_used)
        if layer_cities_count <= 0:
            break
        start_idx = cities_used
        end_idx = start_idx + layer_cities_count
        layer_cities = remaining_cities.iloc[start_idx:end_idx]
        cities_used += layer_cities_count
        layer_radius = layer * city_spacing
        for i, (_, city) in enumerate(layer_cities.iterrows()):
            angle = 2 * math.pi * i / layer_cities_count
            if layer % 2 == 0:
                angle += math.pi / layer_cities_count
            x = center_pos[0] + layer_radius * math.cos(angle)
            y = center_pos[1] + layer_radius * math.sin(angle)
            positions[city["city"]] = (x, y)
    return positions


def generate_connections(
    positions: Dict[str, Tuple[float, float]], city_spacing: int
) -> List[Tuple[str, str]]:
    """
    Generate symmetric connections for all layers.
    """
    connections = set()
    center = next(iter(positions.keys()))
    center_pos = positions[center]
    # Group by layer
    layers = {}
    for city, pos in positions.items():
        if city == center:
            continue
        distance = math.sqrt(
            (pos[0] - center_pos[0]) ** 2 + (pos[1] - center_pos[1]) ** 2
        )
        layer = round(distance / city_spacing)
        if layer not in layers:
            layers[layer] = []
        layers[layer].append(city)
    # Sort by angle
    for layer, cities in layers.items():
        cities.sort(
            key=lambda city: math.atan2(
                positions[city][1] - center_pos[1], positions[city][0] - center_pos[0]
            )
        )
    # Center to inner
    if 1 in layers:
        for city in layers[1]:
            add_connection(connections, center, city)
    # Within layer
    for layer, cities in layers.items():
        n = len(cities)
        for i in range(n):
            add_connection(connections, cities[i], cities[(i + 1) % n])
    # Between layers
    sorted_layers = sorted(layers.keys())
    for i in range(1, len(sorted_layers)):
        outer = layers[sorted_layers[i]]
        inner = layers[sorted_layers[i - 1]]
        for j, city in enumerate(outer):
            add_connection(connections, city, inner[j % len(inner)])
    return list(connections)


def add_connection(connections: set, city1: str, city2: str):
    if city1 > city2:
        city1, city2 = city2, city1
    connections.add((city1, city2))


def calculate_city_values(
    positions: Dict[str, Tuple[float, float]],
    connections: List[Tuple[str, str]],
    city_spacing: int,
) -> Dict[str, int]:
    """
    Assign 100 to innermost, then decrease by 20 per layer, min 20. Delhi is 1000.
    """
    connection_dict = {}
    for a, b in connections:
        connection_dict.setdefault(a, []).append(b)
        connection_dict.setdefault(b, []).append(a)
    center = next(iter(positions.keys()))
    center_pos = positions[center]
    layers = {}
    for city, pos in positions.items():
        if city == center:
            continue
        distance = math.sqrt(
            (pos[0] - center_pos[0]) ** 2 + (pos[1] - center_pos[1]) ** 2
        )
        layer = round(distance / city_spacing)
        if layer not in layers:
            layers[layer] = []
        layers[layer].append(city)
    city_values = {center: 1000}
    sorted_layers = sorted(layers.keys())
    for i, layer in enumerate(sorted_layers):
        value = max(100 - i * 20, 20)
        for city in layers[layer]:
            city_values[city] = value
    return city_values
