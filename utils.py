import random


def dice_svg(val, color, border_color=None, size=40, shadow=True):
    pip_map = {
        1: [(0.5, 0.5)],
        2: [(0.25, 0.25), (0.75, 0.75)],
        3: [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
        4: [(0.25, 0.25), (0.25, 0.75), (0.75, 0.25), (0.75, 0.75)],
        5: [(0.25, 0.25), (0.25, 0.75), (0.5, 0.5), (0.75, 0.25), (0.75, 0.75)],
        6: [
            (0.25, 0.25),
            (0.25, 0.5),
            (0.25, 0.75),
            (0.75, 0.25),
            (0.75, 0.5),
            (0.75, 0.75),
        ],
    }
    if border_color is None:
        border_color = color
    svg = f'<svg width="{size}" height="{size}" style="display:inline-block;vertical-align:middle;">'
    # Shadow for 3D effect
    if shadow:
        svg += f'<rect x="2" y="4" width="{size-4}" height="{size-4}" rx="8" fill="#888" opacity="0.18"/>'
    # Main die
    svg += f'<rect x="0" y="0" width="{size-4}" height="{size-4}" rx="8" fill="{color}" stroke="{border_color}" stroke-width="4"/>'
    for x, y in pip_map[val]:
        cx = x * (size - 4)
        cy = y * (size - 4)
        svg += f'<circle cx="{cx}" cy="{cy}" r="{size*0.1}" fill="white" />'
    svg += "</svg>"
    return svg


def dice_pair_svg(
    val1, val2, color1, color2, border1=None, border2=None, size=36, gap=4
):
    # Returns a single SVG string with two dice side by side, each with its own color
    total_width = size * 2 + gap
    svg = f'<svg width="{total_width}" height="{size}" style="display:inline-block;vertical-align:middle;">'
    # First die (left)
    svg += (
        '<g transform="translate(0,0)">'
        + dice_svg(val1, color1, border1, size=size)[4:-6]
        + "</g>"
    )
    # Second die (right)
    die2_svg = dice_svg(val2, color2, border2, size=size)[4:-6]
    svg += f'<g transform="translate({size+gap},0)">' + die2_svg + "</g>"
    svg += "</svg>"
    return svg


def roll_dice_pair():
    while True:
        a, b = random.randint(1, 6), random.randint(1, 6)
        if a != b:
            return (a, b)


def get_dice_pairs():
    pairs = [(i, j) for i in range(1, 7) for j in range(1, 7) if i != j]
    return pairs


def get_city_code_map(city_names):
    pairs = get_dice_pairs()
    return dict(zip(city_names, pairs))
