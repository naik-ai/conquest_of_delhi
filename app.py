#!/usr/bin/env python
"""
Conquest of Delhi - Strategic Board Game Simulation
Hidden deployment, bluffing mechanics, and political intrigue in the race for the throne.
"""

import streamlit as st
from src.ui.pages.home import show_home_page
from src.ui.pages.simulation import show_simulation_page

# Set page configuration
st.set_page_config(
    page_title="Conquest of Delhi - Strategic Board Game",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize session state
if "page" not in st.session_state:
    st.session_state.page = "simulation"


def main():
    """Main application entry point for Conquest of Delhi simulation."""

    # Sidebar-centric UI for simulation controls
    with st.sidebar:
        st.title("🏛️ Conquest of Delhi")
        st.caption("v2.0 - Strategic Board Game Simulation")

        # Navigation
        st.subheader("📊 Navigation")
        if st.button("🏠 Overview", use_container_width=True):
            st.session_state.page = "home"
        if st.button("🎯 Game Simulation", use_container_width=True):
            st.session_state.page = "simulation"

        # Game Overview
        with st.expander("🎭 Game Overview", expanded=False):
            st.markdown(
                """
            **Theme:** Former generals of the Delhi Empire compete for the throne after the Emperor's death
            
            **Core Mechanics:**
            - 🎭 Hidden troop deployment & bluffing
            - 🗺️ 30 cities in concentric rings around Delhi
            - ⚔️ Terrain-based combat with unit matchups
            - 👑 Loyalty system for city control
            - 🕵️ Scouting and espionage mechanics
            
            **Victory:** Capture Delhi and maintain territorial control
            
            **Rounds:** 30 rounds maximum (each round = all players take 1 turn)
            """
            )

    # Display current page
    if st.session_state.page == "home":
        show_home_page()
    elif st.session_state.page == "simulation":
        show_simulation_page()


if __name__ == "__main__":
    main()
