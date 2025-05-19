import os
import sys
import json
import streamlit as st
import svgwrite
from io import BytesIO
from PIL import Image
import cairosvg
from utils import dice_svg, roll_dice_pair, dice_pair_svg

st.set_page_config(page_title="Dice Path Game", page_icon="🎲", layout="wide")
st.title("Dice Path Game: Source-Destination Shortest Path")

# --- Auto-load config ---
config = None
if os.path.exists("saved_map_config.json"):
    with open("saved_map_config.json", "r") as f:
        config = json.load(f)
else:
    st.warning(
        "No saved_map_config.json found. Please save a map config in the Map Generator page."
    )

if config:
    board_size = config["board_size"]
    city_spacing = config["city_spacing"]
    city_size = config["city_size"]
    num_layers = config["num_layers"]
    total_cities = config["total_cities"]
    theme_colors = config["theme_colors"]
    positions = config["positions"]
    connections = [tuple(x) for x in config["connections"]]
    city_values = config["city_values"]
    city_code_map = config["city_code_map"]
    dice_colors = config.get(
        "dice_colors", {"dice1": theme_colors["dice1"], "dice2": theme_colors["dice2"]}
    )
    city_text_size = config.get("city_text_size", 18)
    dice_svg_size = config.get("dice_svg_size", 20)
else:
    st.stop()

# --- Sidebar: Pathway visual only ---
with st.sidebar:
    st.header("Current Path Visual")

# --- Dice controls ---
if st.sidebar.button("Roll Dice", key="roll_both"):
    st.session_state.source_dice = roll_dice_pair()
    st.session_state.dest_dice = roll_dice_pair()
if "source_dice" not in st.session_state:
    st.session_state.source_dice = (1, 2)
if "dest_dice" not in st.session_state:
    st.session_state.dest_dice = (3, 4)

# Define colors to match board highlighting
SOURCE_COLOR = "#00C853"  # Green for source
DEST_COLOR = "#D50000"  # Red for destination

st.sidebar.markdown("**Source Dice**", unsafe_allow_html=True)
st.sidebar.markdown(
    dice_svg(
        st.session_state.source_dice[0],
        dice_colors["dice1"],
        border_color=SOURCE_COLOR,
        size=dice_svg_size,
    ),
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    dice_svg(
        st.session_state.source_dice[1],
        dice_colors["dice2"],
        border_color=SOURCE_COLOR,
        size=dice_svg_size,
    ),
    unsafe_allow_html=True,
)
st.sidebar.markdown("**Destination Dice**", unsafe_allow_html=True)
st.sidebar.markdown(
    dice_svg(
        st.session_state.dest_dice[0],
        dice_colors["dice1"],
        border_color=DEST_COLOR,
        size=dice_svg_size,
    ),
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    dice_svg(
        st.session_state.dest_dice[1],
        dice_colors["dice2"],
        border_color=DEST_COLOR,
        size=dice_svg_size,
    ),
    unsafe_allow_html=True,
)

print(
    f"[DEBUG] st.session_state.source_dice: {st.session_state.get('source_dice')}",
    file=sys.stderr,
)
print(
    f"[DEBUG] st.session_state.dest_dice: {st.session_state.get('dest_dice')}",
    file=sys.stderr,
)
print(f"[DEBUG] city_code_map: {city_code_map}", file=sys.stderr)


# --- Dice-to-city mapping logic ---
def find_city_by_code(code, city_code_map):
    code_list = list(code)  # Convert tuple to list
    for city, pair in city_code_map.items():
        if pair == code_list:
            return city
    print(
        f"[DEBUG] No city found for dice code {code} (as list: {code_list})",
        file=sys.stderr,
    )
    return None


source_city = find_city_by_code(st.session_state.source_dice, city_code_map)
dest_city = find_city_by_code(st.session_state.dest_dice, city_code_map)


# --- Shortest path calculation (BFS) ---
def shortest_path(connections, start, end):
    from collections import deque

    graph = {}
    for a, b in connections:
        graph.setdefault(a, []).append(b)
        graph.setdefault(b, []).append(a)
    queue = deque([(start, [start])])
    visited = set()
    while queue:
        node, path = queue.popleft()
        if node == end:
            return path
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    return []


path = []
if source_city and dest_city:
    path = shortest_path(connections, source_city, dest_city)

# --- Pathway visual in sidebar ---
if path:
    mini_dwg = svgwrite.Drawing(size=(120, 120))
    # Draw path as a polyline
    points = [positions[city] for city in path]
    # Normalize to fit in 120x120
    if points:
        min_x = min(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_x = max(p[0] for p in points)
        max_y = max(p[1] for p in points)
        scale = min(100 / max(1, max_x - min_x), 100 / max(1, max_y - min_y))
        norm_points = [
            ((x - min_x) * scale + 10, (y - min_y) * scale + 10) for x, y in points
        ]
        mini_dwg.add(
            mini_dwg.polyline(
                points=norm_points,
                stroke=dice_colors["dice1"],
                fill="none",
                stroke_width=6,
            )
        )
        mini_svg_str = mini_dwg.tostring()
        st.sidebar.image(
            BytesIO(cairosvg.svg2png(bytestring=mini_svg_str.encode("utf-8"))),
            width=120,
        )

# --- Board visualization ---
st.subheader("Game Board (with Dice Codes)")
dwg = svgwrite.Drawing(size=(board_size, board_size))
dwg.add(
    dwg.rect(
        insert=(0, 0),
        size=(board_size, board_size),
        fill=theme_colors["board_background"],
    )
)

PATH_COLOR = "#FFD600"  # Yellow for path
SOURCE_COLOR = "#00C853"  # Green for source
DEST_COLOR = "#D50000"  # Red for destination

# Log path, source, and destination for debugging
print(f"[DEBUG] Source city: {source_city}", file=sys.stderr)
print(f"[DEBUG] Destination city: {dest_city}", file=sys.stderr)
print(f"[DEBUG] Path: {path}", file=sys.stderr)

# Draw path highlight (under roads)
if path and len(path) > 1 and source_city and dest_city:
    path_points = [positions[city] for city in path]
    print(f"[DEBUG] Drawing path polyline with points: {path_points}", file=sys.stderr)
    dwg.add(
        dwg.polyline(
            points=path_points,
            stroke=PATH_COLOR,
            stroke_width=city_size // 2,
            stroke_linecap="round",
            stroke_opacity=0.7,
            fill="none",
        )
    )
else:
    print("[DEBUG] No path polyline drawn.", file=sys.stderr)

# Draw connections
for city1, city2 in connections:
    x1, y1 = positions[city1]
    x2, y2 = positions[city2]
    dwg.add(
        dwg.line(
            start=(x1, y1),
            end=(x2, y2),
            stroke="black",
            stroke_width=18,
            stroke_linecap="round",
        )
    )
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

# Draw cities
for city, (x, y) in positions.items():
    if city == source_city:
        color = theme_colors["city_fill"]
        stroke = SOURCE_COLOR
        stroke_width = max(10, city_size // 4)
    elif city == dest_city:
        color = theme_colors["city_fill"]
        stroke = DEST_COLOR
        stroke_width = max(10, city_size // 4)
    elif city == "Delhi NCT":
        color = "#FF0000"
        stroke = theme_colors["city_text"]
        stroke_width = 2
    else:
        color = theme_colors["city_fill"]
        stroke = theme_colors["city_text"]
        stroke_width = 2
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
            insert=(x, y - 10),
            text_anchor="middle",
            font_family="Arial",
            font_size=city_text_size,
            font_weight="bold",
            fill=theme_colors["city_text"],
        )
    )
    # City value
    dwg.add(
        dwg.text(
            f"{city_values[city]}",
            insert=(x, y + 24),
            text_anchor="middle",
            font_family="Arial",
            font_size=city_text_size - 6,
            font_weight="bold",
            fill=theme_colors["city_text"],
        )
    )
    # Dice SVG (use dice1/dice2 colors from config)
    if city in city_code_map:
        code = city_code_map[city]
        dice_svg_str = dice_pair_svg(
            code[0],
            code[1],
            dice_colors["dice1"],
            dice_colors["dice2"],
            border1=dice_colors["dice1"],
            border2=dice_colors["dice2"],
            size=dice_svg_size,
            gap=2,
        )
        dwg.add(
            dwg.image(
                href=f"data:image/svg+xml;utf8,{dice_svg_str}",
                insert=(x - dice_svg_size, y + 32),
                size=(dice_svg_size * 2, dice_svg_size),
            )
        )

svg_str = dwg.tostring()
png_bytes = cairosvg.svg2png(bytestring=svg_str.encode("utf-8"))
st.image(Image.open(BytesIO(png_bytes)), use_container_width=True)

# TODO:
# - Render the board with city nodes, dice codes, and dice pips
# - Highlight source/destination cities with colored borders
# - Animate the shortest path
# - Mark Delhi as double-roll node
# - Support 24-city mode by removing lowest-value cities and their codes
