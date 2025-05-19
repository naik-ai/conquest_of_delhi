import streamlit as st
import pandas as pd
import svgwrite
from board_config import (
    CITY_PER_LAYER,
    calculate_positions,
    generate_connections,
    calculate_city_values,
)
from io import BytesIO
from PIL import Image
import cairosvg
import json
from utils import dice_pair_svg
import random

st.set_page_config(page_title="Map Generator", page_icon="🗺️", layout="wide")
st.title("Map Generator: Indian Cities Board")

st.markdown(
    """
### Game Board Rules & Legend
- **Delhi** is always at the center (red).
- Each city token shows its name, value, and dice code.
- Connections (roads) are thick black lines with dashed white centers.
- All cities are placed in symmetric layers.
- City color: Red for Delhi, neutral blue for others.
"""
)

# Sidebar controls
with st.sidebar:
    st.header("Board Size")
    board_size_option = st.radio(
        "Choose Board Size",
        ["Standard (24 cities)", "Complex (30 cities)"],
        index=1,
        help="Standard: 4 layers of 6 + Delhi. Complex: 5 layers of 6 + Delhi.",
    )
    if board_size_option == "Standard (24 cities)":
        num_layers = 4
        total_cities = 1 + 4 * CITY_PER_LAYER
    else:
        num_layers = 5
        total_cities = 1 + 5 * CITY_PER_LAYER
    st.write(f"**Total Cities:** {total_cities}")
    board_size = st.slider("Board Size (pixels)", 1000, 5000, 3125)
    city_spacing = st.slider("City Spacing", 200, 800, 200)
    city_size = st.slider("City Token Size", 50, 200, 83)

    st.header("Theme Colors")
    CITY_TEXT_SIZE = 24
    DICE_SVG_SIZE = 28
    theme_colors = {
        "city_text": st.color_picker("City Text Color", "#ffffff"),
        "board_background": st.color_picker("Board Background Color", "#ffffff"),
        "city_fill": st.color_picker("City Fill Color", "#000000"),
        "connection_highlight": st.color_picker(
            "Connection Highlight Color", "#0098f0"
        ),
        "dice1": st.color_picker("Dice 1 Color (Blue)", "#0098f0"),
        "dice2": st.color_picker("Dice 2 Color (Red)", "#ff0000"),
    }

    save_config_flag = st.button("Save Map Config")


# Load city data
@st.cache_data
def load_cities():
    df = pd.read_csv("data/cities.csv")
    # Ensure Delhi is first
    delhi_row = df[df["city"] == "Delhi NCT"]
    other_rows = df[df["city"] != "Delhi NCT"]
    return pd.concat([delhi_row, other_rows])


cities_data = load_cities().head(total_cities)
cities_data = cities_data.sort_values("contribution", ascending=False)

# Generate board
positions = calculate_positions(
    cities_data, num_layers, CITY_PER_LAYER, board_size, city_spacing
)
connections = generate_connections(positions, city_spacing)
city_values = calculate_city_values(positions, connections, city_spacing)

# Generate dice codes for cities (Delhi excluded)
non_delhi_cities = [c for c in positions.keys() if c != "Delhi NCT"]
dice_pairs = [(i, j) for i in range(1, 7) for j in range(1, 7) if i != j]
random.seed(42)  # For reproducibility
random.shuffle(dice_pairs)
city_code_map = {city: dice_pairs[i] for i, city in enumerate(non_delhi_cities)}

# Save config after all variables are defined
if save_config_flag:
    config = {
        "positions": positions,
        "connections": connections,
        "city_values": city_values,
        "city_code_map": city_code_map,
        "dice_colors": {"dice1": theme_colors["dice1"], "dice2": theme_colors["dice2"]},
        "theme_colors": theme_colors,
        "board_size": board_size,
        "city_spacing": city_spacing,
        "city_size": city_size,
        "num_layers": num_layers,
        "total_cities": total_cities,
        "city_text_size": CITY_TEXT_SIZE,
        "dice_svg_size": DICE_SVG_SIZE,
    }
    with open("saved_map_config.json", "w") as f:
        json.dump(config, f, indent=2)
    st.success("Map configuration saved as saved_map_config.json!")

# Draw SVG
st.subheader("Board Preview")
dwg = svgwrite.Drawing(size=(board_size, board_size))
dwg.add(
    dwg.rect(
        insert=(0, 0),
        size=(board_size, board_size),
        fill=theme_colors["board_background"],
    )
)

# Draw connections (thick black with dashed white center)
drawn_connections = set()
for city1, city2 in connections:
    key = tuple(sorted([city1, city2]))
    if key in drawn_connections:
        continue
    drawn_connections.add(key)
    x1, y1 = positions[city1]
    x2, y2 = positions[city2]
    # Draw black road
    dwg.add(
        dwg.line(
            start=(x1, y1),
            end=(x2, y2),
            stroke="black",
            stroke_width=18,
            stroke_linecap="round",
        )
    )
    # Draw white dashed center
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
    # City circle
    color = "#FF0000" if city == "Delhi NCT" else theme_colors["city_fill"]
    dwg.add(
        dwg.circle(
            center=(x, y),
            r=city_size,
            fill=color,
            stroke=theme_colors["city_text"],
            stroke_width=4,
        )
    )

    # City name
    dwg.add(
        dwg.text(
            city,
            insert=(x, y - 10),
            text_anchor="middle",
            font_family="Roboto, Arial, sans-serif",
            font_size=CITY_TEXT_SIZE,
            font_weight="bold",
            fill=theme_colors["city_text"],
        )
    )

    # City value
    dwg.add(
        dwg.text(
            f"{city_values[city]}",
            insert=(x, y + 36),
            text_anchor="middle",
            font_family="Roboto, Arial, sans-serif",
            font_size=28,
            font_weight="bold",
            fill=theme_colors["city_text"],
        )
    )

    # Dice SVG (die 1 blue, die 2 red, both with border and 3D effect)
    if city in city_code_map:
        code = city_code_map[city]
        dice_svg_str = dice_pair_svg(
            code[0],
            code[1],
            theme_colors["dice1"],
            theme_colors["dice2"],
            border1=theme_colors["dice1"],
            border2=theme_colors["dice2"],
            size=DICE_SVG_SIZE,
            gap=4,
        )
        # Embed dice SVG as an image in the main SVG
        dwg.add(
            dwg.image(
                href=f"data:image/svg+xml;utf8,{dice_svg_str}",
                insert=(x - DICE_SVG_SIZE, y + 50),
                size=(DICE_SVG_SIZE * 2, DICE_SVG_SIZE),
            )
        )

svg_str = dwg.tostring()
# Convert SVG to PNG for Streamlit display
png_bytes = cairosvg.svg2png(bytestring=svg_str.encode("utf-8"))
st.image(Image.open(BytesIO(png_bytes)), use_container_width=True)

# Show city count and layer stats
center = next(iter(positions.keys()))
center_pos = positions[center]
layers = {}
for city, pos in positions.items():
    if city == center:
        continue
    distance = ((pos[0] - center_pos[0]) ** 2 + (pos[1] - center_pos[1]) ** 2) ** 0.5
    layer = round(distance / city_spacing)
    if layer not in layers:
        layers[layer] = []
    layers[layer].append(city)
st.write("**Cities per Layer:**")
for layer, cities in sorted(layers.items()):
    st.write(f"- Layer {layer}: {len(cities)} cities")
