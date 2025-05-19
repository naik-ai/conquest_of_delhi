import streamlit as st

st.set_page_config(page_title="Indian Cities Board Game", page_icon="🗺️", layout="wide")

st.title("Indian Cities Board Game Suite")

st.markdown(
    """
## Welcome!
This suite contains two interactive tools for your custom board game:

- **Map Generator**: Generate a symmetric, layered city board for 25 or 30 cities (6 per layer, Delhi in the center).
- **Dice Path Game**: Play with dice-based city selection and animated shortest path highlighting.

### Game Rules & Notes
- **Board Sizes**: Choose between 25 or 30 cities. Each layer has 6 cities, Delhi is always at the center.
- **Dice Codes**: Each city (except Delhi) is mapped to a unique ordered dice pair (no doubles). For 25-city mode, the lowest-value cities/codes are omitted.
- **Shortest Path**: The dice game highlights the shortest path between two randomly selected cities.
- **Doubles**:  Doubles are delhi, if both source and destination are delhi then roll again.

---

### Navigation
- [Map Generator](./Map_Generator)
- [Dice Path Game](./Dice_Path_Game)

---

**Tip:** Use the sidebar in each tool to adjust board settings and visualize changes instantly.
"""
)
