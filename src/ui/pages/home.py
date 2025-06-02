"""
Home page for 28 Ways to Delhi game.
"""

import streamlit as st


def show_home_page():
    """Show the home page with welcome message and game description."""
    st.title("Indian Cities Board Game Suite")

    st.markdown(
        """
    ## Welcome!
    This suite contains all you need to play "28 Ways to Delhi" board game:

    - **Map Generator**: Generate a symmetric, layered city board with 25 or 30 cities 
      (6 per layer, Delhi in the center).
    - **Dice Path Game**: Test dice-based city selection and animated shortest path highlighting.
    - **Full Game**: Play the complete "28 Ways to Delhi" board game with up to 5 players.

    ### Game Rules & Notes
    - 30 cities board has 5 layers of 6 cities each, Delhi in the center.
    - All routes go via Delhi. Source is represented by a blue line and destination is represented by a red line.
    - The outer layers have the most valuable cities (Mumbai, Chennai, etc.).
    - Each city has a 2-dice code that represents the city.
    - If both source and destination are Delhi, roll again.
    - Cities receive payouts based on the 50% cascade rule.

    ### How to Start
    1. Check the Map Generator to visualize the board
    2. Use the Dice Path Test to understand how city selection works
    3. Start a New Game with 1-5 players
    """
    )

    st.info(
        """
    **Quick Start:** Click the "New Game" button in the sidebar to start playing immediately.
    """
    )

    # Add an image of the game board if available
    try:
        st.image(
            "src/assets/board_preview.png",
            caption="Game Board Preview",
            use_column_width=True,
        )
    except Exception as e:
        st.warning(
            "Board preview image not found. Generate one in the Map Generator page."
        )
