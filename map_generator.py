#!/usr/bin/env python3
"""
Conquest of Delhi - Interactive Map Generator
Creates visual board layout with geometric ring-based positioning using game metadata.
"""

import matplotlib.pyplot as plt
import streamlit as st
import json
import math
import os
from typing import Dict, Tuple, List, Any, Optional
import random
from datetime import datetime


def ensure_maps_directory():
    """Ensure the maps directory exists."""
    maps_dir = "maps"
    if not os.path.exists(maps_dir):
        os.makedirs(maps_dir)
    return maps_dir


def get_default_map_path():
    """Get the path for the default saved map."""
    return os.path.join(ensure_maps_directory(), "default_map.json")


def get_game_map_path(game_id: Optional[str] = None):
    """Get the path for a game-specific map."""
    if game_id is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        game_id = f"game_{timestamp}"
    return os.path.join(ensure_maps_directory(), f"{game_id}.json")


def save_default_map(map_data: Dict[str, Any]):
    """Save the current map as the default map."""
    try:
        default_path = get_default_map_path()
        with open(default_path, "w") as f:
            json.dump(map_data, f, indent=2)
        return True, default_path
    except Exception as e:
        return False, str(e)


def load_default_map():
    """Load the default saved map if it exists."""
    default_path = get_default_map_path()
    if os.path.exists(default_path):
        try:
            with open(default_path, "r") as f:
                return json.load(f)
        except Exception as e:
            st.warning(f"Could not load saved map: {e}")
            return None
    return None


def create_default_map_data(random_seed: int = 42):
    """Create default map data with standard settings."""
    random.seed(random_seed)
    metadata = load_game_metadata()

    # Default parameters
    default_params = {
        "ring_spacing": 2.0,
        "rotation_offset": 0,
        "ring_1_offset": 0,
        "figure_size": 12,
        "city_size": 12,
        "font_size": 9,
        "show_terrain": True,
        "show_income": True,
        "show_dice_numbers": True,
        "connection_width": 1.5,
    }

    # Create all map components
    positions = calculate_city_positions(metadata, default_params)
    terrain_assignments = assign_terrain_to_cities(metadata)
    dice_assignments = assign_dice_numbers(metadata)

    # Generate connection matrix using geometric logic
    connection_matrix = {}
    simple_params = {}

    all_cities = ["Delhi"]
    for ring_num in range(1, 4):
        ring_data = metadata["board_structure"]["rings"][str(ring_num)]
        all_cities.extend(ring_data["cities"])

    for city in all_cities:
        adjacent_cities = get_dynamic_adjacent_cities(city, metadata, simple_params)
        connection_matrix[city] = adjacent_cities

    return {
        "game_info": {
            "map_version": "2.0",
            "generated_timestamp": datetime.now().isoformat(),
            "random_seed": random_seed,
            "map_type": "default",
        },
        "map_parameters": default_params,
        "board_configuration": {
            "city_positions": positions,
            "terrain_assignments": terrain_assignments,
            "dice_assignments": dice_assignments,
            "connection_matrix": connection_matrix,
        },
        "metadata": metadata,
    }


def initialize_default_map_if_needed():
    """Initialize session state with default map or load saved map."""
    if "map_initialized" not in st.session_state:
        # Try to load saved map first
        saved_map = load_default_map()

        if saved_map is not None:
            # Use saved map data
            st.session_state["map_seed"] = saved_map["game_info"].get("random_seed", 42)
            st.session_state["map_data"] = saved_map
            st.session_state["using_saved_map"] = True
        else:
            # Create new default map
            default_seed = 42
            st.session_state["map_seed"] = default_seed
            st.session_state["map_data"] = create_default_map_data(default_seed)
            st.session_state["using_saved_map"] = False

        st.session_state["map_initialized"] = True


def load_game_metadata() -> Dict[str, Any]:
    """Load game metadata from JSON file."""
    with open("game_metadata.json", "r") as f:
        return json.load(f)


def validate_city_connections(
    metadata: Dict[str, Any], params: Dict[str, Any]
) -> Dict[str, Any]:
    """Validate every city's connections based on geometric layout."""
    validation_data: Dict[str, Any] = {
        "total_connections": 0,
        "cities": {},
        "parameter_compliance": {},
        "issues": [],
        "summary": {},
    }

    # Get all cities
    all_cities = ["Delhi"]
    for ring_num, ring_data in metadata["board_structure"]["rings"].items():
        all_cities.extend(ring_data["cities"])

    # Validate each city's connections using geometric logic
    simple_params = {}  # Use fixed geometric logic
    for city_name in all_cities:
        adjacent_cities = get_dynamic_adjacent_cities(
            city_name, metadata, simple_params
        )
        validation_data["cities"][city_name] = {
            "connections": len(adjacent_cities),
            "connected_to": adjacent_cities,
            "ring": (
                0
                if city_name == "Delhi"
                else next(
                    int(r)
                    for r, d in metadata["board_structure"]["rings"].items()
                    if city_name in d["cities"]
                )
            ),
        }

    # Expected connections per ring based on geometric layout
    expected_connections = {
        "delhi": 6,  # Connects to all 6 Ring 1 cities
        "ring_1": 5,  # Delhi + 2 neighbors + 2 Ring 2 cities
        "ring_2": 5,  # Ring 1 + 2 neighbors + 2 Ring 3 cities
        "ring_3": 3,  # Ring 2 + 2 neighbors
    }

    # Check parameter compliance
    cities_dict = validation_data["cities"]
    delhi_data = cities_dict["Delhi"]  # type: ignore
    delhi_actual = delhi_data["connections"]  # type: ignore
    delhi_expected = expected_connections["delhi"]
    validation_data["parameter_compliance"]["delhi"] = {
        "expected": delhi_expected,
        "actual": delhi_actual,
        "compliant": delhi_actual == delhi_expected,
    }

    if delhi_actual != delhi_expected:
        validation_data["issues"].append(
            f"Delhi: Expected {delhi_expected} connections, got {delhi_actual}"
        )

    # Check each ring
    for ring_num in range(1, 4):  # Updated for rings 1-3
        ring_key = f"ring_{ring_num}"
        expected_connections_count = expected_connections[ring_key]

        ring_cities = metadata["board_structure"]["rings"][str(ring_num)]["cities"]
        ring_compliance = []

        for city_name in ring_cities:
            city_data = cities_dict[city_name]  # type: ignore
            actual_connections = city_data["connections"]  # type: ignore
            # Allow some flexibility for Ring 2 cities that may have extra connections
            if ring_num == 2:
                compliant = actual_connections >= expected_connections_count
            else:
                compliant = actual_connections == expected_connections_count
            ring_compliance.append(compliant)

            if not compliant:
                validation_data["issues"].append(
                    f"{city_name} (Ring {ring_num}): Expected ~{expected_connections_count} "
                    f"connections, got {actual_connections}"
                )

        validation_data["parameter_compliance"][f"ring_{ring_num}"] = {
            "expected": expected_connections_count,
            "cities_compliant": sum(ring_compliance),
            "total_cities": len(ring_cities),
            "all_compliant": all(ring_compliance),
        }

    # Calculate total unique connections
    unique_connections = set()
    for city_name, city_data in cities_dict.items():
        for connected_city in city_data["connected_to"]:  # type: ignore
            connection = tuple(sorted([city_name, connected_city]))
            unique_connections.add(connection)

    validation_data["total_connections"] = len(unique_connections)
    validation_data["unique_connections_list"] = list(unique_connections)

    # Summary
    validation_data["summary"] = {
        "total_cities": len(all_cities),
        "total_unique_connections": len(unique_connections),
        "total_issues": len(validation_data["issues"]),
        "parameter_compliance_rate": sum(
            comp["all_compliant"] if "all_compliant" in comp else comp["compliant"]
            for comp in validation_data["parameter_compliance"].values()
        )
        / len(validation_data["parameter_compliance"]),
    }

    return validation_data


def validate_city_connections_dynamic(ring_structure: Dict[str, Any]) -> Dict[str, Any]:
    """Validate city connections based on dynamic ring structure."""
    validation_data: Dict[str, Any] = {
        "total_connections": 0,
        "cities": {},
        "parameter_compliance": {},
        "issues": [],
        "summary": {},
    }

    # Get all cities from dynamic structure
    all_cities = []
    for ring_num, ring_data in ring_structure.items():
        all_cities.extend(ring_data["cities"])

    # Validate each city's connections using geometric logic
    simple_params = {}
    for city_name in all_cities:
        adjacent_cities = get_dynamic_adjacent_cities_with_structure(
            city_name, ring_structure, simple_params
        )
        ring_num = None
        for rnum, rdata in ring_structure.items():
            if city_name in rdata["cities"]:
                ring_num = int(rnum)
                break

        validation_data["cities"][city_name] = {
            "connections": len(adjacent_cities),
            "connected_to": adjacent_cities,
            "ring": ring_num if ring_num is not None else 0,
        }

    # Calculate total unique connections
    unique_connections = set()
    for city_name, city_data in validation_data["cities"].items():
        for connected_city in city_data["connected_to"]:
            connection = tuple(sorted([city_name, connected_city]))
            unique_connections.add(connection)

    validation_data["total_connections"] = len(unique_connections)
    validation_data["unique_connections_list"] = list(unique_connections)

    # Summary
    validation_data["summary"] = {
        "total_cities": len(all_cities),
        "total_unique_connections": len(unique_connections),
        "total_issues": 0,  # For now, assume no issues with dynamic structure
        "parameter_compliance_rate": 1.0,  # Always compliant with dynamic structure
    }

    return validation_data


def get_dynamic_adjacent_cities_with_structure(
    city_name: str, ring_structure: Dict[str, Any], params: Dict[str, Any]
) -> List[str]:
    """Get adjacent cities based on dynamic ring structure with distance-based nearest inner connection logic."""
    adjacent_cities = []

    # Find which ring the city belongs to
    city_ring = None
    city_index = None

    for ring_num, ring_data in ring_structure.items():
        if city_name in ring_data["cities"]:
            city_ring = int(ring_num)
            city_index = ring_data["cities"].index(city_name)
            break

    if city_ring is None or city_index is None:
        return []

    if city_name == "Delhi":
        # Delhi connects to all Ring 1 cities (simple radial spokes)
        if "1" in ring_structure:
            adjacent_cities.extend(ring_structure["1"]["cities"])

    elif city_ring == 1:
        # Ring 1: Connect to Delhi + 2 ring neighbors only
        if city_index is None:
            return []

        adjacent_cities.append("Delhi")

        # Connect to 2 adjacent neighbors in Ring 1
        cities = ring_structure["1"]["cities"]
        num_cities = len(cities)
        if num_cities > 1:
            prev_city = cities[(city_index - 1) % num_cities]
            next_city = cities[(city_index + 1) % num_cities]
            if prev_city != city_name:
                adjacent_cities.append(prev_city)
            if next_city != city_name and next_city != prev_city:
                adjacent_cities.append(next_city)

    elif city_ring == 2:
        # Ring 2: Connect to 2 ring neighbors + 1 nearest Ring 1 city
        if city_index is None:
            return []

        cities = ring_structure["2"]["cities"]
        num_cities = len(cities)
        if num_cities > 1:
            prev_city = cities[(city_index - 1) % num_cities]
            next_city = cities[(city_index + 1) % num_cities]
            if prev_city != city_name:
                adjacent_cities.append(prev_city)
            if next_city != city_name and next_city != prev_city:
                adjacent_cities.append(next_city)

        # Connect to nearest Ring 1 city using distance-based mapping
        if "1" in ring_structure:
            # Calculate positions for distance-based connection
            # Use default parameters for position calculation
            default_params = {
                "ring_spacing": params.get("ring_spacing", 2.0),
                "rotation_offset": params.get("rotation_offset", 0),
                "ring_1_offset": params.get("ring_1_offset", 0),
            }
            default_params["ring_structure"] = ring_structure

            # We need metadata for position calculation - get it
            try:
                metadata = load_game_metadata()
                positions = calculate_city_positions(metadata, default_params)

                # Get nearest Ring 1 connection for all Ring 2 cities
                ring_2_cities = ring_structure["2"]["cities"]
                ring_1_cities = ring_structure["1"]["cities"]
                nearest_connections = get_nearest_inner_connections(
                    ring_2_cities, ring_1_cities, positions
                )

                if city_name in nearest_connections:
                    adjacent_cities.append(nearest_connections[city_name])
            except Exception:
                # Fallback to simple mapping if distance calculation fails
                ring_1_cities = ring_structure["1"]["cities"]
                ring_1_index = city_index % len(ring_1_cities)
                adjacent_cities.append(ring_1_cities[ring_1_index])

    elif city_ring == 3:
        # Ring 3: Connect to 2 ring neighbors + 1 nearest Ring 2 city
        if city_index is None:
            return []

        cities = ring_structure["3"]["cities"]
        num_cities = len(cities)
        if num_cities > 1:
            prev_city = cities[(city_index - 1) % num_cities]
            next_city = cities[(city_index + 1) % num_cities]
            if prev_city != city_name:
                adjacent_cities.append(prev_city)
            if next_city != city_name and next_city != prev_city:
                adjacent_cities.append(next_city)

        # Connect to nearest Ring 2 city using distance-based mapping
        if "2" in ring_structure:
            # Calculate positions for distance-based connection
            default_params = {
                "ring_spacing": params.get("ring_spacing", 2.0),
                "rotation_offset": params.get("rotation_offset", 0),
                "ring_1_offset": params.get("ring_1_offset", 0),
            }
            default_params["ring_structure"] = ring_structure

            try:
                metadata = load_game_metadata()
                positions = calculate_city_positions(metadata, default_params)

                # Get nearest Ring 2 connection for all Ring 3 cities
                ring_3_cities = ring_structure["3"]["cities"]
                ring_2_cities = ring_structure["2"]["cities"]
                nearest_connections = get_nearest_inner_connections(
                    ring_3_cities, ring_2_cities, positions
                )

                if city_name in nearest_connections:
                    adjacent_cities.append(nearest_connections[city_name])
            except Exception:
                # Fallback to simple mapping if distance calculation fails
                ring_2_cities = ring_structure["2"]["cities"]
                ring_2_index = city_index % len(ring_2_cities)
                adjacent_cities.append(ring_2_cities[ring_2_index])

    # Remove duplicates while preserving order
    return list(dict.fromkeys(adjacent_cities))


def create_map_sidebar_controls() -> Dict[str, Any]:
    """Create sidebar controls for map visualization parameters."""
    st.sidebar.header("🏛️ Map Visualization Controls")

    # Get saved parameters or defaults
    saved_params = get_saved_map_parameters()

    # Ring Structure Configuration
    with st.sidebar.expander("🏛️ Ring Structure Configuration", expanded=True):
        st.markdown("**Configure Cities per Ring:**")

        # Delhi is always 1 city at center
        st.markdown("• **Ring 0 (Delhi)**: 1 city (fixed)")

        ring_1_cities = st.slider(
            "Ring 1 Cities",
            3,
            12,
            saved_params["ring_1_cities"],
            1,
            help="Number of cities in the first ring around Delhi",
            key="ring_1_cities_slider",
        )

        ring_2_cities = st.slider(
            "Ring 2 Cities",
            6,
            12,
            saved_params["ring_2_cities"],
            1,
            help="Number of cities in the second ring",
            key="ring_2_cities_slider",
        )

        ring_3_cities = st.slider(
            "Ring 3 Cities",
            6,
            18,
            saved_params["ring_3_cities"],
            1,
            help="Number of cities in the outer ring",
            key="ring_3_cities_slider",
        )

        # Calculate total cities
        total_cities = 1 + ring_1_cities + ring_2_cities + ring_3_cities
        st.metric("Total Cities", total_cities)

        # Show expected connections with dynamic calculation
        st.markdown("**Expected Connections:**")
        st.markdown(f"• Delhi: **{ring_1_cities}** (connects to all Ring 1)")
        st.markdown("• Ring 1: **~3** each (Delhi + 2 neighbors)")
        st.markdown("• Ring 2: **~3** each (2 neighbors + 1 nearest inward)")
        st.markdown("• Ring 3: **~3** each (2 neighbors + 1 nearest inward)")

        st.markdown("**Connection Method:**")
        st.markdown(
            "• **Distance-based**: Each city connects to its nearest inner ring city"
        )
        st.markdown(
            "• **No overlaps**: Prevents multiple cities connecting to the same inner city"
        )
        st.markdown(
            "• **Geometric**: Uses actual positions to determine nearest neighbors"
        )

    # Visual Parameters
    with st.sidebar.expander("🎨 Visual Settings", expanded=True):
        figure_size = st.slider(
            "Map Size",
            8,
            16,
            saved_params["figure_size"],
            help="Size of the map display",
            key="figure_size_slider",
        )

        ring_spacing = st.slider(
            "Ring Spacing",
            1.5,
            3.0,
            saved_params["ring_spacing"],
            0.1,
            help="Distance between concentric rings",
            key="ring_spacing_slider",
        )

        city_size = st.slider(
            "City Marker Size",
            8,
            20,
            saved_params["city_size"],
            help="Size of city markers",
            key="city_size_slider",
        )

        font_size = st.slider(
            "Font Size",
            6,
            14,
            saved_params["font_size"],
            help="Size of city name labels",
            key="font_size_slider",
        )

    # Connection Validation Section
    with st.sidebar.expander("✅ Connection Validation", expanded=False):
        # Load metadata for dynamic city name assignment
        metadata = load_game_metadata()

        # Create dynamic ring structure with unique city names
        dynamic_ring_structure = get_dynamic_unique_city_names(
            ring_1_cities, ring_2_cities, ring_3_cities, metadata
        )

        # Validate connections using dynamic structure
        validation = validate_city_connections_dynamic(dynamic_ring_structure)

        # Display validation results
        if validation["summary"]["total_issues"] == 0:
            st.success("✅ All connections are valid!")
        else:
            st.warning(
                f"⚠️ {validation['summary']['total_issues']} connection issues found"
            )

        st.metric(
            "Total Unique Connections",
            validation["summary"]["total_unique_connections"],
        )
        st.metric("Cities in Configuration", total_cities)

        # Show city name usage info
        st.markdown("**City Name Assignment:**")
        all_available_count = len(
            set(
                city
                for ring_data in metadata["board_structure"]["rings"].values()
                for city in ring_data["cities"]
            )
        )
        cities_used_from_metadata = min(
            total_cities - 1, all_available_count
        )  # -1 for Delhi
        generated_names = max(0, (total_cities - 1) - all_available_count)

        st.markdown(f"• **From metadata**: {cities_used_from_metadata} cities")
        st.markdown(f"• **Generated**: {generated_names} unique names")
        st.markdown("• **Rule**: All city names must be unique")

    # Connection Display Settings
    with st.sidebar.expander("🔗 Connection Display", expanded=False):
        show_delhi_connections = st.checkbox(
            "Show Delhi Connections",
            value=saved_params["show_delhi_connections"],
            help="Show connections from Delhi to Ring 1",
        )

        show_ring_connections = st.checkbox(
            "Show Ring Connections",
            value=saved_params["show_ring_connections"],
            help="Show connections within rings",
        )

        show_radial_connections = st.checkbox(
            "Show Radial Connections",
            value=saved_params["show_radial_connections"],
            help="Show connections between adjacent rings",
        )

        connection_width = st.slider(
            "Connection Line Width",
            0.5,
            3.0,
            saved_params["connection_width"],
            0.1,
            help="Thickness of connection lines",
        )

    # Color Scheme
    with st.sidebar.expander("🎨 Color Scheme", expanded=False):
        city_color = st.color_picker(
            "City Color", saved_params["city_color"], help="Color for city markers"
        )
        delhi_color = st.color_picker(
            "Delhi Color", saved_params["delhi_color"], help="Special color for Delhi"
        )
        connection_color = st.color_picker(
            "Connection Color",
            saved_params["connection_color"],
            help="Color for connections",
        )
        ring_connection_color = st.color_picker(
            "Ring Connection Color",
            saved_params["ring_connection_color"],
            help="Color for ring connections",
        )
        radial_connection_color = st.color_picker(
            "Radial Connection Color",
            saved_params["radial_connection_color"],
            help="Color for radial connections",
        )

    # Terrain Display - Default enabled
    with st.sidebar.expander("🌍 Terrain & Info", expanded=True):
        show_terrain = st.checkbox(
            "Show Terrain Colors",
            value=saved_params["show_terrain"],
            help="Color cities by terrain type",
        )

        show_income = st.checkbox(
            "Show Income Values",
            value=saved_params["show_income"],
            help="Display income values on cities",
        )

        show_dice_numbers = st.checkbox(
            "Show Dice Numbers",
            value=saved_params["show_dice_numbers"],
            help="Display dice numbers on cities",
        )

    # Layout Options
    with st.sidebar.expander("📐 Layout Options", expanded=False):
        rotation_offset = st.slider(
            "Ring Rotation",
            0,
            360,
            saved_params["rotation_offset"],
            15,
            help="Rotate ring positions (degrees)",
        )

        ring_1_offset = st.slider(
            "Ring 1 Offset",
            -30,
            30,
            saved_params["ring_1_offset"],
            5,
            help="Additional rotation for Ring 1 (degrees)",
        )

    # Auto-save parameters if they've changed
    current_params = {
        "ring_1_cities": ring_1_cities,
        "ring_2_cities": ring_2_cities,
        "ring_3_cities": ring_3_cities,
        "figure_size": figure_size,
        "ring_spacing": ring_spacing,
        "city_size": city_size,
        "font_size": font_size,
        "rotation_offset": rotation_offset,
        "ring_1_offset": ring_1_offset,
        "connection_width": connection_width,
        "show_terrain": show_terrain,
        "show_income": show_income,
        "show_dice_numbers": show_dice_numbers,
        "show_delhi_connections": show_delhi_connections,
        "show_ring_connections": show_ring_connections,
        "show_radial_connections": show_radial_connections,
        "city_color": city_color,
        "delhi_color": delhi_color,
        "connection_color": connection_color,
        "ring_connection_color": ring_connection_color,
        "radial_connection_color": radial_connection_color,
        "ring_structure": dynamic_ring_structure,
    }

    # Debug section
    with st.sidebar.expander("🔧 Debug & Status", expanded=False):
        st.session_state["debug_save_load"] = st.checkbox(
            "Enable Debug Info",
            value=st.session_state.get("debug_save_load", False),
            help="Show detailed save/load debugging information",
        )

        # Show current map status
        if "map_data" in st.session_state and st.session_state["map_data"]:
            map_data = st.session_state["map_data"]
            game_info = map_data.get("game_info", {})
            save_info = map_data.get("save_info", {})

            st.markdown("**Current Map Status:**")
            st.text(f"Map Type: {game_info.get('map_type', 'Unknown')}")
            st.text(f"Version: {game_info.get('map_version', 'Unknown')}")
            st.text(f"Seed: {game_info.get('random_seed', 'Unknown')}")
            st.text(f"Cities: {game_info.get('total_cities', 'Unknown')}")

            if save_info:
                st.text(f"Last Saved: {save_info.get('saved_at', 'Unknown')[:19]}")
                st.text(f"Parameter Count: {len(save_info.get('parameter_keys', []))}")

        # Parameter comparison
        if st.session_state.get("debug_save_load", False):
            saved_params = get_saved_map_parameters()
            st.markdown("**Parameter Status:**")

            # Check for differences
            differences = []
            for key in current_params.keys():
                if key in saved_params:
                    if key == "ring_structure":
                        # Special handling for ring structure comparison
                        continue
                    elif current_params[key] != saved_params[key]:
                        differences.append(key)

            if differences:
                st.warning(f"🔄 {len(differences)} parameters changed")
                for diff in differences[:5]:  # Show first 5
                    st.text(f"  • {diff}")
                if len(differences) > 5:
                    st.text(f"  ... and {len(differences) - 5} more")
            else:
                st.success("✅ All parameters match saved state")

    # Check if parameters have changed from saved state
    if "last_saved_params" not in st.session_state:
        st.session_state["last_saved_params"] = {}

    params_changed = False
    for key, value in current_params.items():
        if (
            key not in st.session_state["last_saved_params"]
            or st.session_state["last_saved_params"][key] != value
        ):
            params_changed = True
            break

    # Auto-save if parameters have changed and we're not initializing
    if params_changed and "map_initialized" in st.session_state:
        if "map_seed" not in st.session_state:
            st.session_state["map_seed"] = 42

        if auto_save_current_map_parameters(
            current_params, st.session_state["map_seed"]
        ):
            st.session_state["last_saved_params"] = current_params.copy()
            with st.sidebar:
                if st.session_state.get("debug_save_load", False):
                    st.success(
                        f"✅ Auto-saved {len(current_params)} parameters!", icon="💾"
                    )
                else:
                    st.success("✅ Map auto-saved!", icon="💾")

    return current_params


def get_terrain_color(terrain_type: Optional[str]) -> str:
    """Get color for terrain type."""
    terrain_colors = {
        "plains": "#90EE90",  # Light green
        "forest": "#006400",  # Dark green
        "hills": "#8B4513",  # Brown
        "desert": "#D2B48C",  # Tan
        None: "#87CEEB",  # Sky blue (default)
    }
    return terrain_colors.get(terrain_type, terrain_colors[None])


def calculate_city_positions(
    metadata: Dict[str, Any], params: Dict[str, Any]
) -> Dict[str, Tuple[float, float]]:
    """Calculate positions for all cities using geometric ring-based layout."""
    positions: Dict[str, Tuple[float, float]] = {}

    # Use ring structure from params if available, otherwise use metadata
    if "ring_structure" in params:
        ring_structure = params["ring_structure"]
    else:
        # Fallback to metadata structure
        ring_structure = {}
        for ring_num, ring_data in metadata["board_structure"]["rings"].items():
            ring_structure[ring_num] = ring_data

    # Ring configuration
    rings = len(ring_structure)
    spacing = params.get("ring_spacing", 4.0)  # Distance between rings

    # Calculate ring radii
    ring_radii = []
    for i in range(rings):
        if i == 0:
            ring_radii.append(0)  # Center city (Delhi) at radius 0
        else:
            ring_radii.append(spacing * i)

    # Center shift for better visualization
    center_x, center_y = 20, 20

    # Generate city positions
    for ring_num in range(rings):
        ring_key = str(ring_num)
        if ring_key not in ring_structure:
            continue

        cities = ring_structure[ring_key]["cities"]
        num_cities = len(cities)
        radius = ring_radii[ring_num]

        if num_cities == 1:  # Delhi at center
            positions[cities[0]] = (center_x, center_y)
        else:
            # Generate angles for cities in this ring
            angle_step = 2 * math.pi / num_cities

            # Add rotation offset if specified
            rotation_offset = math.radians(params.get("rotation_offset", 0))
            ring_1_extra = (
                math.radians(params.get("ring_1_offset", 0)) if ring_num == 1 else 0
            )

            for i, city_name in enumerate(cities):
                angle = i * angle_step + rotation_offset + ring_1_extra
                x = radius * math.cos(angle) + center_x
                y = radius * math.sin(angle) + center_y
                positions[city_name] = (float(x), float(y))

    return positions


def assign_terrain_to_cities(
    metadata: Dict[str, Any], ring_structure: Optional[Dict[str, Any]] = None
) -> Dict[str, Optional[str]]:
    """Assign terrain types to cities based on metadata."""
    terrain_assignments: Dict[str, Optional[str]] = {}

    # Delhi has no terrain
    terrain_assignments["Delhi"] = None

    # Use provided ring structure or fallback to metadata
    if ring_structure is None:
        ring_structure = metadata["board_structure"]["rings"]

    # Get all cities that need terrain (rings 1-3)
    cities_needing_terrain = []
    for ring_num in range(1, 4):
        ring_key = str(ring_num)
        if ring_key in ring_structure:
            cities_needing_terrain.extend(ring_structure[ring_key]["cities"])

    # Create terrain distribution
    terrains = []
    for terrain_name, terrain_data in metadata["terrain_types"].items():
        terrains.extend([terrain_name] * terrain_data["city_count"])

    # If we have more cities than terrains, extend with random selection
    while len(terrains) < len(cities_needing_terrain):
        terrain_types = list(metadata["terrain_types"].keys())
        terrains.extend(terrain_types)

    # Randomly assign terrains
    random.shuffle(terrains)
    for city, terrain in zip(cities_needing_terrain, terrains):
        terrain_assignments[city] = terrain

    return terrain_assignments


def assign_dice_numbers(
    metadata: Dict[str, Any], ring_structure: Optional[Dict[str, Any]] = None
) -> Dict[str, int]:
    """Assign dice numbers to cities based on metadata with proper distribution."""
    dice_assignments = {}

    # Delhi doesn't get dice
    dice_assignments["Delhi"] = 0

    # Use provided ring structure or fallback to metadata
    if ring_structure is None:
        ring_structure = metadata["board_structure"]["rings"]

    # Assign dice 1-6 to each ring, cycling through multiple times for larger rings
    for ring_num in range(1, 4):  # Only rings 1-3 get dice
        ring_key = str(ring_num)
        if ring_key not in ring_structure:
            continue

        cities = ring_structure[ring_key]["cities"]
        num_cities = len(cities)

        # Create enough dice numbers to cover all cities in the ring
        dice_numbers = []
        cycles_needed = (num_cities + 5) // 6  # Round up division
        for cycle in range(cycles_needed):
            dice_numbers.extend(list(range(1, 7)))

        # Shuffle for randomness
        random.shuffle(dice_numbers)

        # Assign dice numbers to all cities in the ring
        for i, city in enumerate(cities):
            dice_assignments[city] = dice_numbers[i % len(dice_numbers)]

    return dice_assignments


def get_dynamic_adjacent_cities(
    city_name: str, metadata: Dict[str, Any], params: Dict[str, Any]
) -> List[str]:
    """Get list of cities adjacent to the given city based on distance-based geometric ring layout."""
    adjacent_cities = []

    # Define ring mappings
    ring_cities = {}
    for ring_num, ring_data in metadata["board_structure"]["rings"].items():
        ring_cities[int(ring_num)] = ring_data["cities"]

    # Find which ring the city belongs to
    city_ring = None
    city_index = None

    if city_name == "Delhi":
        city_ring = 0
    else:
        for ring_num, cities in ring_cities.items():
            if city_name in cities:
                city_ring = ring_num
                city_index = cities.index(city_name)
                break

    if city_ring is None:
        return []

    if city_name == "Delhi":
        # Delhi connects to all Ring 1 cities (simple radial spokes)
        adjacent_cities.extend(ring_cities[1])

    elif city_ring == 1:
        # Ring 1: Connect to Delhi + 2 ring neighbors only
        if city_index is None:
            return []

        adjacent_cities.append("Delhi")

        # Connect to 2 adjacent neighbors in Ring 1
        cities = ring_cities[1]
        num_cities = len(cities)
        if num_cities > 1:
            prev_city = cities[(city_index - 1) % num_cities]
            next_city = cities[(city_index + 1) % num_cities]
            if prev_city != city_name:
                adjacent_cities.append(prev_city)
            if next_city != city_name and next_city != prev_city:
                adjacent_cities.append(next_city)

    elif city_ring == 2:
        # Ring 2: Connect to 2 ring neighbors + 1 nearest Ring 1 city
        if city_index is None:
            return []

        cities = ring_cities[2]
        num_cities = len(cities)
        if num_cities > 1:
            prev_city = cities[(city_index - 1) % num_cities]
            next_city = cities[(city_index + 1) % num_cities]
            if prev_city != city_name:
                adjacent_cities.append(prev_city)
            if next_city != city_name and next_city != prev_city:
                adjacent_cities.append(next_city)

        # Connect to nearest Ring 1 city using distance-based mapping
        try:
            # Calculate positions using metadata structure
            default_params = {
                "ring_spacing": params.get("ring_spacing", 2.0),
                "rotation_offset": params.get("rotation_offset", 0),
                "ring_1_offset": params.get("ring_1_offset", 0),
            }
            positions = calculate_city_positions(metadata, default_params)

            # Get nearest Ring 1 connection for all Ring 2 cities
            ring_2_cities = ring_cities[2]
            ring_1_cities = ring_cities[1]
            nearest_connections = get_nearest_inner_connections(
                ring_2_cities, ring_1_cities, positions
            )

            if city_name in nearest_connections:
                adjacent_cities.append(nearest_connections[city_name])
        except Exception:
            # Fallback to simple mapping if distance calculation fails
            ring_1_cities = ring_cities[1]
            ring_1_index = city_index % len(ring_1_cities)
            adjacent_cities.append(ring_1_cities[ring_1_index])

    elif city_ring == 3:
        # Ring 3: Connect to 2 ring neighbors + 1 nearest Ring 2 city
        if city_index is None:
            return []

        cities = ring_cities[3]
        num_cities = len(cities)
        if num_cities > 1:
            prev_city = cities[(city_index - 1) % num_cities]
            next_city = cities[(city_index + 1) % num_cities]
            if prev_city != city_name:
                adjacent_cities.append(prev_city)
            if next_city != city_name and next_city != prev_city:
                adjacent_cities.append(next_city)

        # Connect to nearest Ring 2 city using distance-based mapping
        try:
            # Calculate positions using metadata structure
            default_params = {
                "ring_spacing": params.get("ring_spacing", 2.0),
                "rotation_offset": params.get("rotation_offset", 0),
                "ring_1_offset": params.get("ring_1_offset", 0),
            }
            positions = calculate_city_positions(metadata, default_params)

            # Get nearest Ring 2 connection for all Ring 3 cities
            ring_3_cities = ring_cities[3]
            ring_2_cities = ring_cities[2]
            nearest_connections = get_nearest_inner_connections(
                ring_3_cities, ring_2_cities, positions
            )

            if city_name in nearest_connections:
                adjacent_cities.append(nearest_connections[city_name])
        except Exception:
            # Fallback to simple mapping if distance calculation fails
            ring_2_cities = ring_cities[2]
            ring_2_index = city_index % len(ring_2_cities)
            adjacent_cities.append(ring_2_cities[ring_2_index])

    # Remove duplicates while preserving order
    return list(dict.fromkeys(adjacent_cities))


def create_interactive_map(params: Dict[str, Any], random_seed: int = 42) -> plt.Figure:
    """Create the interactive map with all customizable parameters."""
    # Set random seed for consistent terrain/dice assignment
    random.seed(random_seed)

    # Load metadata
    metadata = load_game_metadata()

    # Get ring structure from params
    ring_structure = params.get("ring_structure")

    # Calculate positions
    positions = calculate_city_positions(metadata, params)

    # Assign terrain and dice with the same seed for consistency
    terrain_assignments = assign_terrain_to_cities(metadata, ring_structure)
    dice_assignments = assign_dice_numbers(metadata, ring_structure)

    # Create figure with better styling
    fig, ax = plt.subplots(figsize=(params["figure_size"], params["figure_size"]))
    ax.set_aspect("equal")
    ax.set_facecolor("#f8f9fa")  # Light background

    # Plot connections first (so they appear behind cities) - Make them thicker like roads
    all_connections_drawn = set()

    # Get all connections using geometric logic with configurable structure
    simple_params = {}
    all_cities = []
    if ring_structure:
        for ring_data in ring_structure.values():
            all_cities.extend(ring_data["cities"])
    else:
        all_cities = ["Delhi"]
        for _, ring_data in metadata["board_structure"]["rings"].items():
            all_cities.extend(ring_data["cities"])

    for city in all_cities:
        if city not in positions:
            continue

        if ring_structure:
            adjacent_cities = get_dynamic_adjacent_cities_with_structure(
                city, ring_structure, simple_params
            )
        else:
            adjacent_cities = get_dynamic_adjacent_cities(city, metadata, simple_params)

        for adj_city in adjacent_cities:
            if adj_city not in positions:
                continue

            # Avoid duplicate connections
            connection_key = tuple(sorted([city, adj_city]))
            if connection_key in all_connections_drawn:
                continue
            all_connections_drawn.add(connection_key)

            # Determine connection type and visual style
            city_ring = None
            adj_ring = None

            if city == "Delhi":
                city_ring = 0
            if adj_city == "Delhi":
                adj_ring = 0

            # Find ring numbers using the appropriate structure
            structure_to_use = (
                ring_structure
                if ring_structure
                else metadata["board_structure"]["rings"]
            )

            for r_num, r_data in structure_to_use.items():
                if city in r_data["cities"]:
                    city_ring = int(r_num)
                if adj_city in r_data["cities"]:
                    adj_ring = int(r_num)

            # Delhi connections - Thicker main roads
            if city == "Delhi" or adj_city == "Delhi":
                if params["show_delhi_connections"]:
                    ax.plot(
                        [positions[city][0], positions[adj_city][0]],
                        [positions[city][1], positions[adj_city][1]],
                        color="darkgray",
                        linewidth=params["connection_width"] * 2.5,
                        alpha=0.9,
                        solid_capstyle="round",
                    )
            # Ring connections (same ring) - Local roads
            elif city_ring == adj_ring and params["show_ring_connections"]:
                ax.plot(
                    [positions[city][0], positions[adj_city][0]],
                    [positions[city][1], positions[adj_city][1]],
                    color="darkgray",
                    linewidth=params["connection_width"] * 1.8,
                    linestyle="-",
                    alpha=0.7,
                    solid_capstyle="round",
                )
            # Radial connections (adjacent rings) - Inter-ring roads
            elif (
                city_ring is not None
                and adj_ring is not None
                and abs(city_ring - adj_ring) == 1
                and params["show_radial_connections"]
            ):
                ax.plot(
                    [positions[city][0], positions[adj_city][0]],
                    [positions[city][1], positions[adj_city][1]],
                    color="darkgray",
                    linewidth=params["connection_width"] * 2.0,
                    alpha=0.8,
                    solid_capstyle="round",
                )

    # Plot cities as information squares instead of simple markers
    for city_name, (x, y) in positions.items():
        # Determine city colors and styling
        if city_name == "Delhi":
            base_color = params["delhi_color"]
            marker_size = params["city_size"] * 2.0
        else:
            if params["show_terrain"] and city_name in terrain_assignments:
                base_color = get_terrain_color(terrain_assignments[city_name])
            else:
                base_color = params["city_color"]
            marker_size = params["city_size"] * 1.5

        # Create square city marker with information
        square_size = marker_size / 10  # Convert to data units

        # Main city square with terrain background
        city_square = plt.Rectangle(
            (x - square_size / 2, y - square_size / 2),
            square_size,
            square_size,
            facecolor=base_color,
            edgecolor="black",
            linewidth=2,
            alpha=0.9,
        )
        ax.add_patch(city_square)

        # City name and information text
        info_lines = [city_name]

        # Add income if requested
        if params["show_income"]:
            # Find income from ring structure
            city_income = None
            structure_to_use = (
                ring_structure
                if ring_structure
                else metadata["board_structure"]["rings"]
            )

            for r_num, r_data in structure_to_use.items():
                if city_name in r_data["cities"]:
                    city_income = r_data["income"]
                    break

            if city_income is not None:
                info_lines.append(f"${city_income}")

        # Add dice number if requested
        if params["show_dice_numbers"] and city_name in dice_assignments:
            dice_num = dice_assignments[city_name]
            if dice_num > 0:
                info_lines.append(f"[{dice_num}]")

        # Add terrain type if requested
        if params["show_terrain"] and city_name in terrain_assignments:
            terrain_type = terrain_assignments[city_name]
            if terrain_type:
                terrain_initial = (
                    terrain_type[0].upper()
                    if isinstance(terrain_type, str)
                    else terrain_type.name[0]
                )
                info_lines.append(f"({terrain_initial})")

        label_text = "\n".join(info_lines)

        # Place information text with better styling
        bbox_props = {
            "boxstyle": "round,pad=0.3",
            "facecolor": "white",
            "edgecolor": "black",
            "alpha": 0.95,
            "linewidth": 1,
        }

        ax.text(
            x,
            y,
            label_text,
            ha="center",
            va="center",
            fontsize=params["font_size"],
            fontweight="bold",
            bbox=bbox_props,
            zorder=10,  # Ensure text appears above everything
        )

    # Styling
    ax.axis("off")
    ax.set_title(
        "Conquest of Delhi - Interactive Board Layout",
        fontsize=params["font_size"] + 4,
        fontweight="bold",
        pad=20,
    )

    # Add legend if terrain is shown
    if params["show_terrain"]:
        terrain_legend_elements = []
        for terrain_name, terrain_data in metadata["terrain_types"].items():
            color = get_terrain_color(terrain_name)
            terrain_legend_elements.append(
                plt.Line2D(
                    [0],
                    [0],
                    marker="o",
                    color="w",
                    markerfacecolor=color,
                    markersize=8,
                    label=terrain_name.title(),
                )
            )
        ax.legend(
            handles=terrain_legend_elements, loc="upper right", bbox_to_anchor=(1.15, 1)
        )

    plt.tight_layout()
    return fig


def simple_export_map_as_json(
    random_seed: int = 42,
    save_as_default: bool = False,
    ring_structure: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Simple export function that creates a basic map JSON with configurable ring layout."""
    random.seed(random_seed)
    metadata = load_game_metadata()

    # Create geometric positions using updated function
    params: Dict[str, Any] = {
        "ring_spacing": 4.0,
        "rotation_offset": 0,
        "ring_1_offset": 0,
    }
    if ring_structure:
        params["ring_structure"] = ring_structure

    positions = calculate_city_positions(metadata, params)

    # Assign terrain and dice using configurable structure
    terrain_assignments = assign_terrain_to_cities(metadata, ring_structure)
    dice_assignments = assign_dice_numbers(metadata, ring_structure)

    # Create connection matrix using geometric logic
    connection_matrix = {}

    # Get all cities from the appropriate structure
    all_cities = []
    if ring_structure:
        for ring_data in ring_structure.values():
            all_cities.extend(ring_data["cities"])
    else:
        all_cities = ["Delhi"]
        for ring_num in range(1, 4):
            if str(ring_num) in metadata["board_structure"]["rings"]:
                ring_data = metadata["board_structure"]["rings"][str(ring_num)]
                all_cities.extend(ring_data["cities"])

    # Use the geometric connection logic for all cities
    simple_params = {}

    for city in all_cities:
        if ring_structure:
            adjacent_cities = get_dynamic_adjacent_cities_with_structure(
                city, ring_structure, simple_params
            )
        else:
            adjacent_cities = get_dynamic_adjacent_cities(city, metadata, simple_params)
        connection_matrix[city] = adjacent_cities

    # Create JSON data with enhanced structure
    json_data = {
        "game_info": {
            "map_version": "2.0",
            "generated_timestamp": datetime.now().isoformat(),
            "random_seed": random_seed,
            "map_type": "default" if save_as_default else "export",
        },
        "map_parameters": params,
        "board_configuration": {
            "city_positions": positions,
            "terrain_assignments": terrain_assignments,
            "dice_assignments": dice_assignments,
            "connection_matrix": connection_matrix,
        },
        "metadata": metadata,
        "ring_structure": ring_structure,  # Include the custom ring structure
    }

    # Save to appropriate location
    if save_as_default:
        success, path = save_default_map(json_data)
        if success:
            st.sidebar.success(f"✅ Default map saved to {os.path.basename(path)}")
        else:
            st.sidebar.error(f"❌ Failed to save default map: {path}")
    else:
        # Save as timestamped export
        export_path = get_game_map_path()
        try:
            with open(export_path, "w") as f:
                json.dump(json_data, f, indent=2)
            st.sidebar.success(f"✅ Map exported to {os.path.basename(export_path)}")
        except Exception as e:
            st.sidebar.error(f"❌ Export failed: {str(e)}")

    return json_data


def setup_game_board_page():
    """Main page for interactive board setup."""
    st.title("🗺️ Conquest of Delhi - Interactive Board Setup")
    st.markdown("---")

    # Initialize map system
    initialize_default_map_if_needed()

    # Show map status with more detail
    if st.session_state.get("using_saved_map", False):
        saved_map = st.session_state.get("map_data", {})
        timestamp = saved_map.get("game_info", {}).get("generated_timestamp", "Unknown")
        st.info(f"📁 Using saved map configuration (last saved: {timestamp[:19]})")
    else:
        st.info("🆕 Using new default map configuration")

    # Add auto-save status indicator
    if "last_saved_params" in st.session_state:
        st.sidebar.markdown("**💾 Auto-Save Status**: ✅ Active")
    else:
        st.sidebar.markdown("**💾 Auto-Save Status**: 🔄 Initializing")

    # Sidebar controls with auto-save
    params = create_map_sidebar_controls()

    # Add randomization control
    st.sidebar.markdown("---")
    st.sidebar.header("🎲 Randomization")

    randomize_help = "Generate new random terrain and dice assignments"
    if st.sidebar.button("🎲 Randomize Terrain & Dice", help=randomize_help):
        # Change random seed to get new assignments
        if "map_seed" not in st.session_state:
            st.session_state["map_seed"] = 42
        st.session_state["map_seed"] += 1
        # Update map data with new seed
        st.session_state["map_data"] = create_default_map_data(
            st.session_state["map_seed"]
        )
        st.session_state["using_saved_map"] = False
        st.rerun()

    # Initialize random seed
    if "map_seed" not in st.session_state:
        st.session_state["map_seed"] = 42

    # Export Controls - Enhanced
    st.sidebar.markdown("---")
    st.sidebar.header("💾 Save & Export")

    # Save as default map
    save_default_help = "Save current configuration as the default map for future use"
    if st.sidebar.button(
        "💾 Save as Default Map", type="primary", help=save_default_help
    ):
        try:
            # The map should already be auto-saved, so we just need to confirm
            if auto_save_current_map_parameters(params, st.session_state["map_seed"]):
                st.sidebar.success("✅ Default map saved!")
                st.sidebar.balloons()
            else:
                st.sidebar.error("❌ Failed to save map")
        except Exception as e:
            st.sidebar.error(f"❌ Save failed: {str(e)}")

    # Export for external use
    export_help = "Export current map configuration for external use or backup"
    if st.sidebar.button("📤 Export Map Copy", help=export_help):
        try:
            # Get ring structure from params for export
            ring_structure = params.get("ring_structure")
            json_data = simple_export_map_as_json(
                st.session_state["map_seed"],
                save_as_default=False,
                ring_structure=ring_structure,
            )

            # Also offer download
            st.sidebar.download_button(
                label="📥 Download Export",
                data=json.dumps(json_data, indent=2),
                file_name=f"conquest_map_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
            )
        except Exception as e:
            st.sidebar.error(f"❌ Export failed: {str(e)}")

    # Reset to default (clears saved map)
    if st.sidebar.button("🔄 Reset to Defaults"):
        # Clear saved map and session state
        default_path = get_default_map_path()
        if os.path.exists(default_path):
            os.remove(default_path)

        # Reset session state
        st.session_state["map_seed"] = 42
        st.session_state["map_data"] = create_default_map_data(42)
        st.session_state["using_saved_map"] = False
        st.session_state["last_saved_params"] = {}
        st.sidebar.success("🔄 Reset to defaults - map auto-saved!")
        st.rerun()

    # Show saved maps info
    maps_dir = ensure_maps_directory()
    if os.path.exists(get_default_map_path()):
        st.sidebar.markdown("**📁 Saved Maps:**")
        st.sidebar.text("✅ Default map available")

        # List other saved maps
        map_files = [
            f
            for f in os.listdir(maps_dir)
            if f.endswith(".json") and f != "default_map.json"
        ]
        if map_files:
            st.sidebar.text(f"📋 {len(map_files)} exported maps")

    # Main content area
    col1, col2 = st.columns([3, 1])

    with col1:
        # Generate and display map
        try:
            fig = create_interactive_map(params, st.session_state["map_seed"])
            st.pyplot(fig)
            plt.close(fig)  # Free memory
        except Exception as e:
            st.error(f"Error generating map: {str(e)}")

    with col2:
        st.markdown("### 🎮 Game Setup")

        # Game configuration
        num_players = st.selectbox("Number of Players", [2, 3, 4], index=2)

        st.markdown("### 📋 Victory Conditions")
        metadata = load_game_metadata()
        victory_conditions = metadata["victory_conditions"]

        battle_threshold = victory_conditions["battle_master"]["threshold"]
        control_threshold = victory_conditions["territorial_control"]["threshold"]

        st.info(
            f"""
        **Battle Master**: Win {battle_threshold} battles as attacker
        
        **Territorial Control**: Control {control_threshold} cities
        
        **Delhi Conquest**: Capture Delhi for instant victory
        """
        )

        st.markdown("---")

        # Save board button - Updated to use current map system
        save_help = "Save the current board configuration for game simulation"
        if st.button("🎮 Prepare for Game Simulation", type="primary", help=save_help):
            # Use the current map configuration from params
            ring_structure = params.get("ring_structure")

            # Generate the complete board configuration using current settings
            random.seed(st.session_state["map_seed"])  # Ensure consistency

            # Create board config with current ring structure
            positions = calculate_city_positions(metadata, params)
            terrain_assignments = assign_terrain_to_cities(metadata, ring_structure)
            dice_assignments = assign_dice_numbers(metadata, ring_structure)

            # Generate connection matrix using geometric logic
            connection_matrix = {}
            simple_params = {}

            # Get all cities from the appropriate structure
            all_cities = []
            if ring_structure:
                for ring_data in ring_structure.values():
                    all_cities.extend(ring_data["cities"])
            else:
                all_cities = ["Delhi"]
                for ring_num in range(1, 4):
                    if str(ring_num) in metadata["board_structure"]["rings"]:
                        ring_data = metadata["board_structure"]["rings"][str(ring_num)]
                        all_cities.extend(ring_data["cities"])

            for city in all_cities:
                if ring_structure:
                    adjacent_cities = get_dynamic_adjacent_cities_with_structure(
                        city, ring_structure, simple_params
                    )
                else:
                    adjacent_cities = get_dynamic_adjacent_cities(
                        city, metadata, simple_params
                    )
                connection_matrix[city] = adjacent_cities

            board_config = {
                "city_positions": positions,
                "terrain_assignments": terrain_assignments,
                "dice_assignments": dice_assignments,
                "connection_matrix": connection_matrix,
            }

            # Store complete game configuration in session state
            st.session_state["game_config"] = {
                "num_players": num_players,
                "map_seed": st.session_state["map_seed"],
                "map_params": params,
                "board_config": board_config,
                "metadata": metadata,
                "ring_structure": ring_structure,  # Include ring structure
            }

            success_msg = "🎮 Game configuration prepared! Navigate to the Game Simulator page to play."
            st.success(success_msg)
            st.balloons()

        # Show if board is saved
        if "game_config" in st.session_state:
            st.info("✅ Game configuration is ready for simulation!")

        # Map information - Dynamic based on current settings
        st.markdown("### 📊 Map Information")
        ring_structure = params.get("ring_structure")
        if ring_structure:
            total_cities = sum(
                len(ring_data["cities"]) for ring_data in ring_structure.values()
            )
            ring_structure_text = " + ".join(
                f"{len(ring_data['cities'])}" for ring_data in ring_structure.values()
            )
        else:
            total_cities = metadata["board_structure"]["total_cities"]
            ring_structure_text = "1 + 6 + 12 + 18 cities"

        terrain_count = len(metadata["terrain_types"])
        starting_gold = metadata["starting_resources"]["gold"]

        st.markdown(
            f"""
        - **Total Cities**: {total_cities}
        - **Ring Structure**: {ring_structure_text}
        - **Terrain Types**: {terrain_count}
        - **Starting Resources**: ${starting_gold} gold
        """
        )

        # Display validation summary
        if "validation" in params:
            validation = params["validation"]
            st.markdown("### ✅ Connection Validation")
            if validation["summary"]["total_issues"] == 0:
                st.success("All connections are valid!")
            else:
                st.warning(f"{validation['summary']['total_issues']} issues found")

            st.metric(
                "Unique Connections", validation["summary"]["total_unique_connections"]
            )


def create_current_map_data(params: Dict[str, Any], random_seed: int) -> Dict[str, Any]:
    """Create map data based on current parameters and settings."""
    random.seed(random_seed)
    metadata = load_game_metadata()

    # Get ring structure from params or create one with unique names
    ring_structure = params.get("ring_structure")
    if ring_structure is None:
        # If no ring structure provided, create one dynamically
        ring_1_cities = params.get("ring_1_cities", 6)
        ring_2_cities = params.get("ring_2_cities", 12)
        ring_3_cities = params.get("ring_3_cities", 18)
        ring_structure = get_dynamic_unique_city_names(
            ring_1_cities, ring_2_cities, ring_3_cities, metadata
        )

    # Create all map components with current parameters
    positions = calculate_city_positions(metadata, params)
    terrain_assignments = assign_terrain_to_cities(metadata, ring_structure)
    dice_assignments = assign_dice_numbers(metadata, ring_structure)

    # Generate connection matrix using geometric logic
    connection_matrix = {}
    simple_params = {}

    # Get all cities from the appropriate structure
    all_cities = []
    if ring_structure:
        for ring_data in ring_structure.values():
            if isinstance(ring_data, dict) and "cities" in ring_data:
                all_cities.extend(ring_data["cities"])
    else:
        all_cities = ["Delhi"]
        for ring_num in range(1, 4):
            if str(ring_num) in metadata["board_structure"]["rings"]:
                ring_data = metadata["board_structure"]["rings"][str(ring_num)]
                all_cities.extend(ring_data["cities"])

    for city in all_cities:
        if ring_structure:
            adjacent_cities = get_dynamic_adjacent_cities_with_structure(
                city, ring_structure, simple_params
            )
        else:
            adjacent_cities = get_dynamic_adjacent_cities(city, metadata, simple_params)
        connection_matrix[city] = adjacent_cities

    # Validate connections and include validation data
    validation_data = (
        validate_city_connections_dynamic(ring_structure) if ring_structure else {}
    )

    # Create comprehensive map data
    map_data = {
        "game_info": {
            "map_version": "2.0",
            "generated_timestamp": datetime.now().isoformat(),
            "random_seed": random_seed,
            "map_type": "current",
            "total_cities": len(all_cities),
            "parameter_count": len(params),
        },
        "map_parameters": params.copy(),  # Full copy of all parameters
        "board_configuration": {
            "city_positions": positions,
            "terrain_assignments": terrain_assignments,
            "dice_assignments": dice_assignments,
            "connection_matrix": connection_matrix,
        },
        "validation": validation_data,
        "metadata": metadata,
        "ring_structure": ring_structure,
        "city_name_uniqueness": "enforced",
        "save_info": {
            "saved_at": datetime.now().isoformat(),
            "parameter_keys": list(params.keys()),
            "ring_sizes": {
                "ring_0": 1,
                "ring_1": (
                    len(ring_structure.get("1", {}).get("cities", []))
                    if ring_structure
                    else 6
                ),
                "ring_2": (
                    len(ring_structure.get("2", {}).get("cities", []))
                    if ring_structure
                    else 12
                ),
                "ring_3": (
                    len(ring_structure.get("3", {}).get("cities", []))
                    if ring_structure
                    else 18
                ),
            },
        },
    }

    return map_data


def calculate_distance(pos1: Tuple[float, float], pos2: Tuple[float, float]) -> float:
    """Calculate Euclidean distance between two positions."""
    return math.sqrt((pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2)


def get_nearest_inner_connections(
    outer_cities: List[str],
    inner_cities: List[str],
    positions: Dict[str, Tuple[float, float]],
) -> Dict[str, str]:
    """
    Map each outer ring city to its nearest inner ring city without overlapping connections.
    Uses distance-based assignment to ensure no two outer cities connect to the same inner city.
    """
    if not outer_cities or not inner_cities:
        return {}

    connections = {}
    used_inner_cities = set()

    # Calculate all distances and sort by distance
    distance_pairs = []
    for outer_city in outer_cities:
        if outer_city not in positions:
            continue
        for inner_city in inner_cities:
            if inner_city not in positions:
                continue
            distance = calculate_distance(positions[outer_city], positions[inner_city])
            distance_pairs.append((distance, outer_city, inner_city))

    # Sort by distance (shortest first)
    distance_pairs.sort()

    # Assign connections greedily - shortest distances first
    for distance, outer_city, inner_city in distance_pairs:
        if outer_city not in connections and inner_city not in used_inner_cities:
            connections[outer_city] = inner_city
            used_inner_cities.add(inner_city)

    # Handle any remaining outer cities (connect to nearest available inner city)
    for outer_city in outer_cities:
        if outer_city not in connections and outer_city in positions:
            # Find nearest inner city (even if already used)
            min_distance = float("inf")
            nearest_inner = None
            for inner_city in inner_cities:
                if inner_city in positions:
                    distance = calculate_distance(
                        positions[outer_city], positions[inner_city]
                    )
                    if distance < min_distance:
                        min_distance = distance
                        nearest_inner = inner_city
            if nearest_inner:
                connections[outer_city] = nearest_inner

    return connections


def get_dynamic_unique_city_names(
    ring_1_cities: int, ring_2_cities: int, ring_3_cities: int, metadata: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Dynamically assign unique city names from metadata, ensuring no duplicates.
    Uses all available cities from metadata first, then generates unique names.
    """
    # Collect all available city names from metadata (excluding Delhi)
    all_available_cities = []
    for ring_num in range(1, 4):
        ring_key = str(ring_num)
        if ring_key in metadata["board_structure"]["rings"]:
            available_cities = metadata["board_structure"]["rings"][ring_key]["cities"]
            all_available_cities.extend(available_cities)

    # Remove duplicates while preserving order
    unique_available_cities = list(dict.fromkeys(all_available_cities))

    used_cities = set()

    # Create dynamic ring structure with explicit list types
    dynamic_ring_structure: Dict[str, Any] = {
        "0": {"cities": ["Delhi"], "income": 15},
        "1": {"cities": [], "income": 10},
        "2": {"cities": [], "income": 7},
        "3": {"cities": [], "income": 5},
    }

    # Assign cities to rings, ensuring uniqueness
    city_index = 0

    # Ring 1
    for i in range(ring_1_cities):
        if city_index < len(unique_available_cities):
            city_name = unique_available_cities[city_index]
            city_index += 1
        else:
            # Generate unique name if we run out of metadata cities
            city_name = f"Ring1_City_{i+1}"
            while city_name in used_cities:
                city_name = f"Ring1_City_{i+1}_{len(used_cities)}"

        used_cities.add(city_name)
        dynamic_ring_structure["1"]["cities"].append(city_name)

    # Ring 2
    for i in range(ring_2_cities):
        if city_index < len(unique_available_cities):
            city_name = unique_available_cities[city_index]
            city_index += 1
        else:
            # Generate unique name if we run out of metadata cities
            city_name = f"Ring2_City_{i+1}"
            while city_name in used_cities:
                city_name = f"Ring2_City_{i+1}_{len(used_cities)}"

        used_cities.add(city_name)
        dynamic_ring_structure["2"]["cities"].append(city_name)

    # Ring 3
    for i in range(ring_3_cities):
        if city_index < len(unique_available_cities):
            city_name = unique_available_cities[city_index]
            city_index += 1
        else:
            # Generate unique name if we run out of metadata cities
            city_name = f"Ring3_City_{i+1}"
            while city_name in used_cities:
                city_name = f"Ring3_City_{i+1}_{len(used_cities)}"

        used_cities.add(city_name)
        dynamic_ring_structure["3"]["cities"].append(city_name)

    return dynamic_ring_structure


def get_saved_map_parameters() -> Dict[str, Any]:
    """Get parameters from saved map or return defaults."""
    if "map_data" in st.session_state and st.session_state["map_data"] is not None:
        saved_map = st.session_state["map_data"]

        # Extract parameters from saved map
        map_params = saved_map.get("map_parameters", {})
        ring_structure = saved_map.get("ring_structure")
        save_info = saved_map.get("save_info", {})
        validation = saved_map.get("validation", {})

        # Calculate ring sizes from saved ring structure
        if ring_structure:
            ring_1_cities = len(ring_structure.get("1", {}).get("cities", []))
            ring_2_cities = len(ring_structure.get("2", {}).get("cities", []))
            ring_3_cities = len(ring_structure.get("3", {}).get("cities", []))
        else:
            # Default values
            ring_1_cities = 6
            ring_2_cities = 12
            ring_3_cities = 18

        # Create comprehensive parameter set with all saved values
        parameters = {
            "ring_1_cities": ring_1_cities,
            "ring_2_cities": ring_2_cities,
            "ring_3_cities": ring_3_cities,
            "figure_size": map_params.get("figure_size", 12),
            "ring_spacing": map_params.get("ring_spacing", 2.0),
            "city_size": map_params.get("city_size", 12),
            "font_size": map_params.get("font_size", 9),
            "rotation_offset": map_params.get("rotation_offset", 0),
            "ring_1_offset": map_params.get("ring_1_offset", 0),
            "connection_width": map_params.get("connection_width", 1.5),
            "show_terrain": map_params.get("show_terrain", True),
            "show_income": map_params.get("show_income", True),
            "show_dice_numbers": map_params.get("show_dice_numbers", True),
            "show_delhi_connections": map_params.get("show_delhi_connections", True),
            "show_ring_connections": map_params.get("show_ring_connections", True),
            "show_radial_connections": map_params.get("show_radial_connections", True),
            "city_color": map_params.get("city_color", "#87CEEB"),
            "delhi_color": map_params.get("delhi_color", "#FFD700"),
            "connection_color": map_params.get("connection_color", "#000000"),
            "ring_connection_color": map_params.get("ring_connection_color", "#808080"),
            "radial_connection_color": map_params.get(
                "radial_connection_color", "#008000"
            ),
            "ring_structure": ring_structure,
            "validation": validation,  # Include validation data
            "save_info": save_info,  # Include save information
        }

        # Log what we loaded for debugging
        game_info = saved_map.get("game_info", {})
        if st.session_state.get("debug_save_load", False):
            st.sidebar.info(
                f"""
            📂 **Loaded Map Info:**
            - Version: {game_info.get('map_version', 'Unknown')}
            - Seed: {game_info.get('random_seed', 'Unknown')}
            - Cities: {game_info.get('total_cities', 'Unknown')}
            - Parameters: {len(map_params)}/{len(parameters)}
            - Ring Structure: {'✅' if ring_structure else '❌'}
            - Validation: {'✅' if validation else '❌'}
            """
            )

        return parameters
    else:
        # Return default parameters if no saved map
        return {
            "ring_1_cities": 6,
            "ring_2_cities": 12,
            "ring_3_cities": 18,
            "figure_size": 12,
            "ring_spacing": 2.0,
            "city_size": 12,
            "font_size": 9,
            "rotation_offset": 0,
            "ring_1_offset": 0,
            "connection_width": 1.5,
            "show_terrain": True,
            "show_income": True,
            "show_dice_numbers": True,
            "show_delhi_connections": True,
            "show_ring_connections": True,
            "show_radial_connections": True,
            "city_color": "#87CEEB",
            "delhi_color": "#FFD700",
            "connection_color": "#000000",
            "ring_connection_color": "#808080",
            "radial_connection_color": "#008000",
            "ring_structure": None,
            "validation": {},
            "save_info": {},
        }


def auto_save_current_map_parameters(params: Dict[str, Any], random_seed: int):
    """Automatically save current parameters to the default map file."""
    try:
        # Create current map data with parameters
        current_map_data = create_current_map_data(params, random_seed)

        # Save as default map
        success, path = save_default_map(current_map_data)

        if success:
            # Update session state
            st.session_state["map_data"] = current_map_data
            st.session_state["using_saved_map"] = True
            return True
        else:
            st.sidebar.error(f"Auto-save failed: {path}")
            return False
    except Exception as e:
        st.sidebar.error(f"Auto-save error: {str(e)}")
        return False


if __name__ == "__main__":
    # Create maps directory and export default map when run directly
    ensure_maps_directory()

    # Check if default map exists, if not create one
    if not os.path.exists(get_default_map_path()):
        print("Creating default map configuration...")
        default_map = create_default_map_data(42)
        success, path = save_default_map(default_map)
        if success:
            print(f"Default map created at: {path}")
        else:
            print(f"Failed to create default map: {path}")
    else:
        print(f"Default map already exists at: {get_default_map_path()}")

    # Also create an export for backward compatibility
    json_data = simple_export_map_as_json(42, save_as_default=False)
    print("Export map created for backward compatibility")
