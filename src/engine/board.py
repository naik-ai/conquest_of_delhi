"""
Board configuration for 28 Ways to Delhi - PDR v1.2 (Outside-Rich Edition)
"""

import math
import pandas as pd
from typing import Dict, List, Tuple

# Board constants from PDR v1.2
CITY_PER_LAYER = 6
TOTAL_CITIES = 30  # 5 layers of 6 + Delhi
NUM_LAYERS = 5

# City values from PDR v1.2 - Outside-Rich Edition
LAYER_VALUES = {
    5: 100,  # L5 - Outer Ring (Mumbai, Chennai, etc.)
    4: 80,  # L4 - Mid-Outer (Pune, Surat, etc.)
    3: 60,  # L3 - Mid-Inner (Nagpur, Jaipur, etc.)
    2: 40,  # L2 - Inner Ring (Rajkot, Aurangabad, etc.)
    1: 0,  # Delhi NCT - Not purchasable
}

# Metropolitan cities for outer layers (from PDR)
METROPOLITAN_CITIES = {
    5: ["Mumbai", "Chennai", "Kolkata", "Bengaluru", "Hyderabad", "Ahmedabad"],
    4: ["Pune", "Surat", "Coimbatore", "Vadodara", "Gurgaon", "Visakhapatnam"],
    3: ["Nagpur", "Jaipur", "Patna", "Bhubaneswar", "Kochi", "Greater Noida"],
    2: ["Rajkot", "Aurangabad", "Ludhiana", "Salem", "Kollam", "Erode"],
}


def calculate_positions(
    cities_data: pd.DataFrame,
    num_layers: int,
    city_per_layer: int,
    board_size: int,
    city_spacing: int,
) -> Dict[str, Tuple[float, float]]:
    """
    Place cities in concentric layers around Delhi following PDR v1.2.
    Outside-Rich: Most valuable cities in outer layers.
    """
    positions = {}
    center_pos = (board_size / 2, board_size / 2)

    # Delhi always in center
    positions["Delhi NCT"] = center_pos

    # Sort cities by layer placement (outer = higher value)
    remaining_cities = cities_data[cities_data["city"] != "Delhi NCT"].copy()

    # Place cities layer by layer (outside to inside)
    cities_used = 0
    for layer in range(num_layers, 0, -1):  # Start from outermost layer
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
            # Alternate layer rotation for better aesthetics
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
    All roads are permanently open as per PDR.
    """
    connections = set()
    center = "Delhi NCT"
    center_pos = positions[center]

    # Group cities by layer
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

    # Sort cities in each layer by angle
    for layer, cities in layers.items():
        cities.sort(
            key=lambda city: math.atan2(
                positions[city][1] - center_pos[1], positions[city][0] - center_pos[0]
            )
        )

    # Connect Delhi to inner layer
    if 1 in layers:
        for city in layers[1]:
            add_connection(connections, center, city)

    # Connect within each layer (ring connections)
    for layer, cities in layers.items():
        n = len(cities)
        for i in range(n):
            add_connection(connections, cities[i], cities[(i + 1) % n])

    # Connect between layers (spoke connections)
    sorted_layers = sorted(layers.keys())
    for i in range(1, len(sorted_layers)):
        outer = layers[sorted_layers[i]]
        inner = layers[sorted_layers[i - 1]]
        for j, city in enumerate(outer):
            add_connection(connections, city, inner[j % len(inner)])

    return list(connections)


def add_connection(connections: set, city1: str, city2: str):
    """Add a bidirectional connection between two cities."""
    if city1 > city2:
        city1, city2 = city2, city1
    connections.add((city1, city2))


def calculate_city_values(
    positions: Dict[str, Tuple[float, float]],
    connections: List[Tuple[str, str]],
    city_spacing: int,
) -> Dict[str, int]:
    """
    Assign city values according to PDR v1.2 Outside-Rich model.
    L5 (Outer): ₹100, L4: ₹80, L3: ₹60, L2: ₹40, Delhi: Non-purchasable
    """
    center = "Delhi NCT"
    center_pos = positions[center]

    # Group cities by layer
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

    # Assign values according to PDR v1.2
    city_values = {center: 1000}  # Delhi special value for reference

    for layer, cities in layers.items():
        value = LAYER_VALUES.get(layer, 20)  # Default minimum value
        for city in cities:
            city_values[city] = value

    return city_values


def create_cities_from_config() -> pd.DataFrame:
    """
    Create the standard 30-city configuration from PDR v1.2.
    """
    cities_data = []

    # Add Delhi first
    cities_data.append({"city": "Delhi NCT", "contribution": 1000})

    # Add cities by layer (outside-rich order)
    for layer in range(5, 0, -1):
        if layer in METROPOLITAN_CITIES:
            for city in METROPOLITAN_CITIES[layer]:
                cities_data.append({"city": city, "contribution": LAYER_VALUES[layer]})

    return pd.DataFrame(cities_data)


def get_connections_from_config() -> List[Tuple[str, str]]:
    """Get standard connections for the PDR v1.2 board layout."""
    # This would be called with the standard city layout
    cities_data = create_cities_from_config()
    positions = calculate_positions(cities_data, NUM_LAYERS, CITY_PER_LAYER, 3000, 200)
    return generate_connections(positions, 200)


def load_board_config() -> Dict:
    """Load the standard PDR v1.2 board configuration."""
    cities_data = create_cities_from_config()
    positions = calculate_positions(cities_data, NUM_LAYERS, CITY_PER_LAYER, 3000, 200)
    connections = generate_connections(positions, 200)
    city_values = calculate_city_values(positions, connections, 200)

    return {
        "cities_data": cities_data,
        "positions": positions,
        "connections": connections,
        "city_values": city_values,
        "num_layers": NUM_LAYERS,
        "city_per_layer": CITY_PER_LAYER,
        "total_cities": TOTAL_CITIES,
    }
