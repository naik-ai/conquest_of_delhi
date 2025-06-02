"""
Dice components for the game UI.
"""

import random
import streamlit as st
from typing import Dict, Tuple, Optional


def roll_dice_pair() -> Tuple[int, int]:
    """
    Roll a pair of dice.

    Returns:
        A tuple of two integers representing the dice values
    """
    return (random.randint(1, 6), random.randint(1, 6))


def dice_svg(
    value: int,
    color: str = "#2196F3",
    border_color: Optional[str] = None,
    size: int = 40,
) -> str:
    """
    Generate an SVG for a single die.

    Args:
        value: Die value (1-6)
        color: Die color
        border_color: Optional border color
        size: Die size in pixels

    Returns:
        SVG string
    """
    border = border_color if border_color else color
    dot_color = "#FFFFFF"  # White dots

    # Die face with dots
    svg = f"""
    <svg width="{size}" height="{size}" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
      <rect x="5" y="5" width="90" height="90" rx="15" fill="{color}" stroke="{border}" stroke-width="5"/>
    """

    # Add dots based on value
    if value in [1, 3, 5]:
        # Center dot
        svg += f'<circle cx="50" cy="50" r="10" fill="{dot_color}"/>'

    if value in [2, 3, 4, 5, 6]:
        # Top-left and bottom-right dots
        svg += f'<circle cx="25" cy="25" r="10" fill="{dot_color}"/>'
        svg += f'<circle cx="75" cy="75" r="10" fill="{dot_color}"/>'

    if value in [4, 5, 6]:
        # Top-right and bottom-left dots
        svg += f'<circle cx="75" cy="25" r="10" fill="{dot_color}"/>'
        svg += f'<circle cx="25" cy="75" r="10" fill="{dot_color}"/>'

    if value == 6:
        # Middle left and right dots
        svg += f'<circle cx="25" cy="50" r="10" fill="{dot_color}"/>'
        svg += f'<circle cx="75" cy="50" r="10" fill="{dot_color}"/>'

    svg += "</svg>"
    return svg


def dice_pair_svg(
    value1: int,
    value2: int,
    color1: str = "#2196F3",
    color2: str = "#F44336",
    border1: Optional[str] = None,
    border2: Optional[str] = None,
    size: int = 40,
    gap: int = 5,
) -> str:
    """
    Generate an SVG for a pair of dice.

    Args:
        value1: First die value (1-6)
        value2: Second die value (1-6)
        color1: First die color
        color2: Second die color
        border1: Optional first die border color
        border2: Optional second die border color
        size: Die size in pixels
        gap: Gap between dice in pixels

    Returns:
        SVG string
    """
    total_width = size * 2 + gap
    svg = f"""
    <svg width="{total_width}" height="{size}" xmlns="http://www.w3.org/2000/svg">
      <g transform="translate(0, 0)">
        {dice_svg(value1, color1, border1, size)}
      </g>
      <g transform="translate({size + gap}, 0)">
        {dice_svg(value2, color2, border2, size)}
      </g>
    </svg>
    """
    return svg


def display_dice_roll(
    source_dice: Tuple[int, int],
    dest_dice: Tuple[int, int],
    dice_colors: Dict[str, str],
    caption: str = "Dice Roll",
):
    """
    Display the dice roll in the Streamlit app.

    Args:
        source_dice: Source dice values
        dest_dice: Destination dice values
        dice_colors: Dictionary with color values
        caption: Caption for the dice display
    """
    st.subheader(caption)

    # Set default colors if not provided
    source_color = dice_colors.get("dice1", "#2196F3")
    dest_color = dice_colors.get("dice2", "#F44336")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Source Dice**")
        st.markdown(
            dice_svg(
                source_dice[0],
                source_color,
                border_color="#00C853",  # Green border
                size=60,
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            dice_svg(
                source_dice[1],
                source_color,
                border_color="#00C853",  # Green border
                size=60,
            ),
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown("**Destination Dice**")
        st.markdown(
            dice_svg(
                dest_dice[0],
                dest_color,
                border_color="#D50000",  # Red border
                size=60,
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            dice_svg(
                dest_dice[1],
                dest_color,
                border_color="#D50000",  # Red border
                size=60,
            ),
            unsafe_allow_html=True,
        )
