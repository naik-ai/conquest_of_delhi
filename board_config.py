"""
Board configuration for Conquest of Delhi
Defines cities, positions, terrain distribution, and connections.
Uses CSV data for dynamic city selection.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
import random
import math
import csv
from pathlib import Path

# Import from our models
from src.engine.models import TerrainType


@dataclass
class CityInfo:
    """Information about a city on the game board."""

    name: str
    position: Tuple[float, float]  # x, y coordinates for display
    terrain: TerrainType
    ring: int  # 0=Delhi, 1=Inner, 2=Middle, 3=Outer
    base_income: int  # Gold payout when selected by dice
    dice_face: int  # Which dice face (1-6) this city corresponds to in its ring


def load_cities_from_csv() -> List[Tuple[str, int]]:
    """Load cities and their contribution values from CSV file."""
    csv_path = Path("data/cities.csv")
    cities = []

    with open(csv_path, "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            city_name = row["city"].replace(" NCT", "")  # Clean Delhi NCT -> Delhi
            contribution = int(row["contribution"])
            cities.append((city_name, contribution))

    return cities


def select_cities_by_contribution() -> Dict[int, List[str]]:
    """
    Select 25 cities (24 + Delhi) organized by rings based on contribution.
    Returns dict mapping ring number to list of city names.
    """
    all_cities = load_cities_from_csv()

    # Separate Delhi and other cities
    delhi = None
    other_cities = []

    for city_name, contribution in all_cities:
        if city_name == "Delhi":
            delhi = city_name
    else:
        other_cities.append((city_name, contribution))

    # Sort by contribution (highest first) and take top 24
    other_cities.sort(key=lambda x: x[1], reverse=True)
    selected_cities = other_cities[:24]  # Take top 24 cities

    # Organize into rings (highest contribution = outer rings)
    rings = {0: [delhi]}  # Delhi in center

    # Distribute 24 cities into 4 rings of 6 each
    for ring in range(1, 5):
        start_idx = (ring - 1) * 6
        end_idx = ring * 6
        ring_cities = [city[0] for city in selected_cities[start_idx:end_idx]]
        rings[ring] = ring_cities

    return rings


def generate_systematic_positions(
    center_x: float = 400,
    center_y: float = 400,
    ring_radii: List[float] = [80, 160, 240, 320],
) -> Dict[str, Tuple[float, float]]:
    """
    Generate city positions in perfect concentric rings.
    """
    positions = {}
    ring_cities = select_cities_by_contribution()

    # Delhi at center
    positions[ring_cities[0][0]] = (center_x, center_y)

    # Generate positions for each ring
    for ring_num in range(1, 5):
        cities = ring_cities[ring_num]
        radius = ring_radii[ring_num - 1]
        num_cities = len(cities)

        for i, city in enumerate(cities):
            # Calculate angle for this city (evenly spaced around circle)
            angle = (2 * math.pi * i) / num_cities

            # Calculate position
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)

            positions[city] = (x, y)

    return positions


def generate_diamond_connections() -> List[Tuple[str, str]]:
    """
    Generate clean diamond-like connections where each city connects only to nearest neighbors.
    - Delhi connects to all Ring 1 cities
    - Each other city connects to 2 adjacent same-ring neighbors + nearest inner/outer neighbors
    """
    connections = []
    ring_cities = select_cities_by_contribution()

    # 1. Delhi connects to all Ring 1 cities
    delhi = ring_cities[0][0]
    for city in ring_cities[1]:
        connections.append((delhi, city))

    # 2. Same-ring connections (each city to its 2 adjacent neighbors)
    for ring_num in range(1, 5):
        cities = ring_cities[ring_num]
        num_cities = len(cities)

        for i, city in enumerate(cities):
            # Connect to next city in ring (circular)
            next_city = cities[(i + 1) % num_cities]
            connections.append((city, next_city))

    # 3. Ring-to-ring connections (clean diamond pattern)
    for ring_num in range(2, 5):  # Rings 2-4 connect to inner rings
        outer_cities = ring_cities[ring_num]
        inner_cities = ring_cities[ring_num - 1]

        num_inner = len(inner_cities)

        for i, outer_city in enumerate(outer_cities):
            # Connect to the nearest inner city (direct radial connection)
            inner_idx = i % num_inner
            connections.append((outer_city, inner_cities[inner_idx]))

    return connections


# Generate dynamic city positions and connections
CITY_POSITIONS = generate_systematic_positions()
CONNECTIONS = generate_diamond_connections()


def create_cities_with_random_terrain() -> Dict[str, CityInfo]:
    """Create all cities with randomly distributed terrain types."""
    ring_cities = select_cities_by_contribution()

    # Get all city names
    all_cities = []
    for ring_num in range(5):
        all_cities.extend(ring_cities[ring_num])

    terrain_types = list(TerrainType)

    # Calculate terrain distribution
    cities_per_terrain = len(all_cities) // len(terrain_types)
    remaining_cities = len(all_cities) % len(terrain_types)

    terrain_distribution = []
    for i, terrain in enumerate(terrain_types):
        count = cities_per_terrain
        if i < remaining_cities:
            count += 1
        terrain_distribution.extend([terrain] * count)

    random.shuffle(terrain_distribution)

    # Ring income mapping
    ring_income = {0: 0, 1: 7, 2: 5, 3: 3, 4: 2}

    # Create city objects
    cities = {}
    city_idx = 0

    for ring_num in range(5):
        for dice_face, city_name in enumerate(ring_cities[ring_num], 1):
            terrain = terrain_distribution[city_idx]
            position = CITY_POSITIONS[city_name]

            cities[city_name] = CityInfo(
                name=city_name,
                position=position,
                terrain=terrain,
                ring=ring_num,
                base_income=ring_income[ring_num],
                dice_face=dice_face if ring_num > 0 else 1,  # Delhi doesn't use dice
            )
            city_idx += 1

    return cities


# Create the cities with random terrain
CITIES = create_cities_with_random_terrain()


def get_cities_by_ring(ring: int) -> List[str]:
    """Get all city names in a specific ring."""
    return [name for name, info in CITIES.items() if info.ring == ring]


def get_cities_by_dice_face(ring: int, dice_face: int) -> List[str]:
    """Get cities that correspond to a specific dice face in a ring."""
    return [
        name
        for name, info in CITIES.items()
        if info.ring == ring and info.dice_face == dice_face
    ]


def get_adjacent_cities(city_name: str) -> List[str]:
    """Get all cities adjacent to the given city."""
    adjacent = []
    for city1, city2 in CONNECTIONS:
        if city1 == city_name:
            adjacent.append(city2)
        elif city2 == city_name:
            adjacent.append(city1)
    return adjacent


# Combat and economic constants
UNIT_COMBAT_VALUES = {
    "infantry": {"base": 2, "preferred_terrain": TerrainType.FOREST},
    "cavalry": {"base": 3, "preferred_terrain": TerrainType.DESERT},
    "artillery": {"base": 4, "preferred_terrain": TerrainType.PLAINS},
    "archers": {"base": 2, "preferred_terrain": TerrainType.HILLS},
    "dummy": {"base": 0, "preferred_terrain": None},
}

# Special Delhi defense requirement
DELHI_ATTACK_REQUIREMENT = 10  # Minimum attack power needed to capture Delhi
DELHI_VICTORY_INNER_CITIES = 4  # Must control 4 inner cities to attack Delhi

# Game duration
MAX_ROUNDS = 30  # Maximum rounds before victory by gold


def analyze_connections() -> Dict[str, Dict[str, any]]:
    """
    Analyze the connection pattern to verify it matches the intended design.
    Returns connection statistics for each city.
    """
    connection_stats = {}

    # Initialize stats for all cities
    for city in CITY_POSITIONS.keys():
        connection_stats[city] = {
            "total_connections": 0,
            "same_ring_connections": 0,
            "inner_ring_connections": 0,
            "outer_ring_connections": 0,
            "connected_to": [],
        }

    # Count connections
    for city1, city2 in CONNECTIONS:
        # Get ring info
        city1_ring = None
        city2_ring = None

        ring_info = {
            "Delhi": 0,
            "Vadodara": 1,
            "Ghaziabad": 1,
            "Ludhiana": 1,
            "Agra": 1,
            "Nashik": 1,
            "Faridabad": 1,
            "Indore": 2,
            "Thane": 2,
            "Bhopal": 2,
            "Visakhapatnam": 2,
            "Pimpri-Chinchwad": 2,
            "Patna": 2,
            "Pune": 3,
            "Surat": 3,
            "Jaipur": 3,
            "Lucknow": 3,
            "Kanpur": 3,
            "Nagpur": 3,
            "Mumbai": 4,
            "Kolkata": 4,
            "Chennai": 4,
            "Bengaluru": 4,
            "Hyderabad": 4,
            "Ahmedabad": 4,
        }

        city1_ring = ring_info[city1]
        city2_ring = ring_info[city2]

        # Update stats for both cities
        for city, other_city, city_ring, other_ring in [
            (city1, city2, city1_ring, city2_ring),
            (city2, city1, city2_ring, city1_ring),
        ]:
            stats = connection_stats[city]
            stats["total_connections"] += 1
            stats["connected_to"].append(other_city)

            if city_ring == other_ring:
                stats["same_ring_connections"] += 1
            elif other_ring < city_ring:
                stats["inner_ring_connections"] += 1
            else:
                stats["outer_ring_connections"] += 1

    return connection_stats


def print_connection_analysis():
    """Print connection analysis for debugging."""
    stats = analyze_connections()

    print("Connection Analysis:")
    print("=" * 50)

    for ring in range(5):
        ring_cities = [
            city
            for city, info in stats.items()
            if city == "Delhi"
            and ring == 0
            or city
            in ["Vadodara", "Ghaziabad", "Ludhiana", "Agra", "Nashik", "Faridabad"]
            and ring == 1
            or city
            in [
                "Indore",
                "Thane",
                "Bhopal",
                "Visakhapatnam",
                "Pimpri-Chinchwad",
                "Patna",
            ]
            and ring == 2
            or city in ["Pune", "Surat", "Jaipur", "Lucknow", "Kanpur", "Nagpur"]
            and ring == 3
            or city
            in ["Mumbai", "Kolkata", "Chennai", "Bengaluru", "Hyderabad", "Ahmedabad"]
            and ring == 4
        ]

        if ring_cities:
            print(f"\nRing {ring}:")
            for city in ring_cities:
                info = stats[city]
                print(
                    f"  {city}: {info['total_connections']} total ({info['same_ring_connections']} same-ring, "
                    f"{info['inner_ring_connections']} inner, {info['outer_ring_connections']} outer)"
                )


# Uncomment to see connection analysis
# print_connection_analysis()
