#!/usr/bin/env python3
"""
Force Game Simulation - Run complete game despite adjacency issues
Generates comprehensive log for loophole analysis.
"""

import sys
import os
from datetime import datetime
import random

# Add parent directory to path to import game_logic
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_logic import GameState, load_default_map_configuration


def create_game_with_fixes(num_players=4):
    """Create a game state with adjacency fixes."""
    print("🚀 Creating game state for full simulation...")

    # Load default map configuration
    map_config = load_default_map_configuration()

    if map_config:
        print("✅ Default map configuration loaded")
        game_state = GameState(num_players)
        game_state.map_config = map_config

        # Extract connection matrix
        if (
            "board_configuration" in map_config
            and "connection_matrix" in map_config["board_configuration"]
        ):
            game_state.board_config = {
                "connection_matrix": map_config["board_configuration"][
                    "connection_matrix"
                ]
            }
            print("✅ Connection matrix extracted")

        # Fix starting cities (ensure they have connections)
        fix_starting_assignments(game_state)

        return game_state
    else:
        print("❌ No map config - creating basic game")
        return GameState(num_players)


def fix_starting_assignments(game_state):
    """Fix starting city assignments to ensure expansion is possible."""
    print("🔧 Fixing starting city assignments...")

    # Get cities with connections
    connected_cities = []
    for city_name in game_state.cities.keys():
        adjacent = game_state.get_adjacent_cities(city_name)
        if adjacent and city_name != "Delhi":
            connected_cities.append(city_name)

    print(f"📊 Found {len(connected_cities)} connected cities")

    if len(connected_cities) >= len(game_state.players):
        # Clear current assignments
        for player in game_state.players:
            for city_name in player.cities_controlled.copy():
                city = game_state.cities[city_name]
                city.controller = None
                player.cities_controlled.remove(city_name)

        # Assign new connected cities
        selected_cities = random.sample(connected_cities, len(game_state.players))

        for i, player in enumerate(game_state.players):
            city_name = selected_cities[i]
            city = game_state.cities[city_name]
            city.controller = player.player_id
            player.cities_controlled.append(city_name)
            print(f"✅ {player.name} → {city_name} (Ring {city.ring})")


def run_complete_game_simulation():
    """Run a complete game simulation for loophole analysis."""
    print("🎮 RUNNING COMPLETE GAME SIMULATION FOR ANALYSIS")
    print("=" * 60)

    game_state = create_game_with_fixes(4)

    # Generate timestamped log
    log_filename = (
        f"data/complete_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    os.makedirs("data", exist_ok=True)

    game_stats = {
        "rounds_played": 0,
        "total_expansions": 0,
        "combat_events": 0,
        "economic_events": 0,
        "strategic_events": 0,
        "delhi_attempts": 0,
        "victory_achieved": False,
        "final_scores": {},
    }

    with open(log_filename, "w") as log_file:
        log_file.write(f"COMPLETE GAME ANALYSIS - {datetime.now()}\n")
        log_file.write("Full game simulation for loophole detection\n")
        log_file.write("=" * 60 + "\n\n")

        # Initial state
        log_file.write("INITIAL GAME STATE:\n")
        for player in game_state.players:
            log_file.write(
                f"{player.name}: {len(player.cities_controlled)} cities, "
                f"${player.gold} gold\n"
            )
        log_file.write("\n")

        # Run game loop
        round_count = 0
        max_rounds = 20  # Extended for analysis

        while not game_state.game_ended and round_count < max_rounds:
            round_count += 1
            game_stats["rounds_played"] = round_count

            log_file.write(f"\n{'='*20} ROUND {round_count} {'='*20}\n")

            # Income phase with detailed logging
            log_file.write("\n💰 INCOME PHASE:\n")
            for player in game_state.players:
                base_income = len(player.cities_controlled) * 5

                # Calculate bonus income from different sources
                ring_bonus = calculate_ring_bonus(player, game_state)
                special_income = calculate_special_income(player, game_state)

                total_income = base_income + ring_bonus + special_income
                player.gold += total_income

                log_file.write(f"{player.name}: +${base_income} base")
                if ring_bonus > 0:
                    log_file.write(f" +${ring_bonus} ring bonus")
                if special_income > 0:
                    log_file.write(f" +${special_income} special")
                log_file.write(f" = ${total_income} (total: ${player.gold})\n")

            # Player turns with strategic analysis
            log_file.write(f"\n🎯 PLAYER ACTIONS:\n")
            for player in game_state.players:
                log_file.write(f"\n--- {player.name} TURN ---\n")

                # Analyze available options
                options = analyze_player_options(game_state, player)
                log_file.write(
                    f"Available options: {len(options['expansion'])} expansions, "
                    f"{len(options['combat'])} combat, "
                    f"{len(options['economic'])} economic\n"
                )

                # Execute turn with detailed logging
                actions = execute_strategic_turn(
                    game_state, player, round_count, log_file
                )

                # Update statistics
                game_stats["total_expansions"] += actions.get("expansions", 0)
                game_stats["combat_events"] += actions.get("combat", 0)
                game_stats["economic_events"] += actions.get("economic", 0)
                game_stats["strategic_events"] += actions.get("strategic", 0)
                game_stats["delhi_attempts"] += actions.get("delhi_attempts", 0)

            # Victory check with detailed analysis
            victory_result = check_victory_with_analysis(game_state, log_file)
            if victory_result:
                game_stats["victory_achieved"] = True
                break

            # Round summary with strategic insights
            log_file.write(f"\n📊 ROUND {round_count} SUMMARY:\n")
            for player in game_state.players:
                cities = len(player.cities_controlled)
                wealth = player.gold
                position = analyze_player_position(player, game_state)

                log_file.write(
                    f"{player.name}: {cities} cities, ${wealth} gold - {position}\n"
                )

                # Record final scores for analysis
                game_stats["final_scores"][player.name] = {
                    "cities": cities,
                    "gold": wealth,
                    "position_strength": position,
                }

            # Detect potential loopholes each round
            loopholes = detect_round_loopholes(game_state, round_count, log_file)
            if loopholes:
                log_file.write(f"\n⚠️ POTENTIAL LOOPHOLES DETECTED:\n")
                for loophole in loopholes:
                    log_file.write(f"  - {loophole}\n")

        # Final analysis
        log_file.write(f"\n{'='*20} FINAL ANALYSIS {'='*20}\n")
        log_file.write(f"Game Duration: {game_stats['rounds_played']} rounds\n")
        log_file.write(f"Total Expansions: {game_stats['total_expansions']}\n")
        log_file.write(f"Combat Events: {game_stats['combat_events']}\n")
        log_file.write(f"Delhi Attempts: {game_stats['delhi_attempts']}\n")
        log_file.write(f"Victory Achieved: {game_stats['victory_achieved']}\n")

        # Strategic pattern analysis
        analyze_strategic_patterns(game_stats, log_file)

        # Loophole summary
        analyze_game_loopholes(game_state, game_stats, log_file)

    print(f"📝 Complete game log: {log_filename}")
    return log_filename, game_stats


def calculate_ring_bonus(player, game_state):
    """Calculate ring-based income bonuses."""
    ring_counts = {0: 0, 1: 0, 2: 0, 3: 0}
    for city_name in player.cities_controlled:
        city = game_state.cities[city_name]
        ring_counts[city.ring] += 1

    # Ring 1 cities give bonus income
    return ring_counts[1] * 2


def calculate_special_income(player, game_state):
    """Calculate special income from various sources."""
    special = 0

    # Delhi control bonus
    if "Delhi" in player.cities_controlled:
        special += 10

    # Multiple ring control bonus
    rings_controlled = set()
    for city_name in player.cities_controlled:
        rings_controlled.add(game_state.cities[city_name].ring)

    if len(rings_controlled) >= 3:
        special += 5  # Diversity bonus

    return special


def analyze_player_options(game_state, player):
    """Analyze all available options for a player."""
    from game_logic import _get_adjacent_neutral_cities

    options = {"expansion": [], "combat": [], "economic": []}

    # Expansion options
    adjacent_neutrals = _get_adjacent_neutral_cities(game_state, player)
    for city in adjacent_neutrals:
        if player.gold >= 10:  # Can afford expansion
            options["expansion"].append(city.name)

    # Combat options (adjacent enemy cities)
    for city_name in player.cities_controlled:
        adjacent_cities = game_state.get_adjacent_cities(city_name)
        for adj_city_name in adjacent_cities:
            adj_city = game_state.cities[adj_city_name]
            if (
                adj_city.controller
                and adj_city.controller != player.player_id
                and player.gold >= 15
            ):  # Can afford combat
                options["combat"].append(adj_city_name)

    # Economic options
    if player.gold >= 20:
        options["economic"].append("build_infrastructure")
    if player.gold >= 30:
        options["economic"].append("establish_trade_route")

    return options


def execute_strategic_turn(game_state, player, round_number, log_file):
    """Execute a strategic turn with detailed logging."""
    from game_logic import _get_adjacent_neutral_cities, _attempt_city_claim

    actions = {
        "expansions": 0,
        "combat": 0,
        "economic": 0,
        "strategic": 0,
        "delhi_attempts": 0,
    }

    # Priority 1: Try Delhi if accessible and strong enough
    if player.gold >= 25 and len(player.cities_controlled) >= 3:
        delhi_accessible = False
        for city_name in player.cities_controlled:
            if "Delhi" in game_state.get_adjacent_cities(city_name):
                delhi_accessible = True
                break

        if delhi_accessible:
            actions["delhi_attempts"] = 1
            log_file.write("🏛️ Attempting Delhi conquest... ")
            # Simulate Delhi attack (simplified)
            delhi_success = random.random() < 0.3  # 30% success rate
            if delhi_success:
                log_file.write("SUCCESS! Delhi conquered!\n")
                game_state.cities["Delhi"].controller = player.player_id
                player.cities_controlled.append("Delhi")
                player.gold -= 25
                actions["strategic"] = 1
                return actions
            else:
                log_file.write("FAILED - Delhi remains unconquered\n")
                player.gold -= 15  # Partial cost for failed attempt

    # Priority 2: Expand if possible
    adjacent_neutrals = _get_adjacent_neutral_cities(game_state, player)
    if adjacent_neutrals and player.gold >= 10:
        target_city = adjacent_neutrals[0]
        log_file.write(f"🏙️ Attempting to claim {target_city.name}... ")

        if _attempt_city_claim(game_state, player, target_city):
            actions["expansions"] = 1
            log_file.write("SUCCESS!\n")
        else:
            log_file.write("FAILED\n")

    # Priority 3: Economic development
    elif player.gold >= 20:
        log_file.write("💼 Investing in economic development... ")
        player.gold -= 20
        # Add future income bonus (simplified)
        actions["economic"] = 1
        log_file.write("Investment complete\n")

    # Priority 4: Military buildup
    elif player.gold >= 15:
        log_file.write("⚔️ Building military forces... ")
        player.gold -= 15
        actions["strategic"] = 1
        log_file.write("Forces strengthened\n")

    else:
        log_file.write("💰 Insufficient resources - saving gold\n")

    return actions


def check_victory_with_analysis(game_state, log_file):
    """Check victory conditions with detailed analysis."""
    from game_logic import GAME_META

    victory_conditions = GAME_META["victory_conditions"]
    territorial_threshold = victory_conditions["territorial_control"]["threshold"]

    for player in game_state.players:
        cities_controlled = len(player.cities_controlled)

        # Territorial victory check
        if cities_controlled >= territorial_threshold:
            log_file.write(
                f"\n🏆 VICTORY: {player.name} wins via Territorial Control!\n"
            )
            log_file.write(
                f"Cities controlled: {cities_controlled}/{territorial_threshold}\n"
            )
            game_state.game_ended = True
            game_state.winner = player.player_id
            return player.name

        # Delhi conquest victory
        if "Delhi" in player.cities_controlled:
            log_file.write(f"\n🏆 VICTORY: {player.name} wins via Delhi Conquest!\n")
            game_state.game_ended = True
            game_state.winner = player.player_id
            return player.name

        # Progress tracking
        if cities_controlled >= territorial_threshold * 0.7:
            log_file.write(
                f"⚠️ {player.name} is approaching victory ({cities_controlled}/{territorial_threshold} cities)\n"
            )

    return None


def analyze_player_position(player, game_state):
    """Analyze a player's strategic position."""
    cities = len(player.cities_controlled)
    wealth = player.gold

    # Calculate position strength
    if cities >= 10:
        return "DOMINANT"
    elif cities >= 6:
        return "STRONG"
    elif cities >= 3:
        return "COMPETITIVE"
    elif wealth >= 50:
        return "WEALTHY"
    else:
        return "STRUGGLING"


def detect_round_loopholes(game_state, round_number, log_file):
    """Detect potential loopholes each round."""
    loopholes = []

    # Check for economic imbalances
    gold_amounts = [player.gold for player in game_state.players]
    max_gold = max(gold_amounts)
    min_gold = min(gold_amounts)

    if max_gold > min_gold * 3 and round_number <= 10:
        loopholes.append(f"Wealth inequality: ${max_gold} vs ${min_gold} (3:1 ratio)")

    # Check for territorial dominance
    city_counts = [len(player.cities_controlled) for player in game_state.players]
    max_cities = max(city_counts)
    min_cities = min(city_counts)

    if max_cities > min_cities * 3:
        loopholes.append(f"Territorial dominance: {max_cities} vs {min_cities} cities")

    # Check for stagnant players
    stagnant_players = [
        p
        for p in game_state.players
        if len(p.cities_controlled) == 1 and round_number >= 8
    ]
    if len(stagnant_players) >= 2:
        loopholes.append(
            f"{len(stagnant_players)} players unable to expand after round 8"
        )

    return loopholes


def analyze_strategic_patterns(game_stats, log_file):
    """Analyze strategic patterns in the game."""
    log_file.write(f"\n🎯 STRATEGIC PATTERN ANALYSIS:\n")

    rounds = game_stats["rounds_played"]
    expansions = game_stats["total_expansions"]

    log_file.write(f"Expansion Rate: {expansions/rounds:.2f} per round\n")

    if expansions / rounds >= 1.0:
        log_file.write("✅ Healthy expansion rate - multiple territorial changes\n")
    elif expansions / rounds >= 0.5:
        log_file.write("⚠️ Moderate expansion rate - some stagnation possible\n")
    else:
        log_file.write("❌ Low expansion rate - game may be too static\n")

    # Combat analysis
    if game_stats["combat_events"] == 0:
        log_file.write("⚠️ No combat events - combat system underutilized\n")

    # Delhi attempts
    if game_stats["delhi_attempts"] == 0:
        log_file.write("⚠️ No Delhi attempts - victory condition may be too difficult\n")


def analyze_game_loopholes(game_state, game_stats, log_file):
    """Comprehensive loophole analysis."""
    log_file.write(f"\n⚠️ LOOPHOLE ANALYSIS:\n")

    # Economic loopholes
    final_wealth = [
        game_stats["final_scores"][name]["gold"] for name in game_stats["final_scores"]
    ]
    if max(final_wealth) > min(final_wealth) * 5:
        log_file.write("🚨 ECONOMIC LOOPHOLE: Excessive wealth inequality\n")

    # Expansion loopholes
    final_cities = [
        game_stats["final_scores"][name]["cities"]
        for name in game_stats["final_scores"]
    ]
    if max(final_cities) > min(final_cities) * 4:
        log_file.write("🚨 EXPANSION LOOPHOLE: Runaway territorial growth\n")

    # Static game loophole
    if game_stats["total_expansions"] < game_stats["rounds_played"] * 0.5:
        log_file.write("🚨 STAGNATION LOOPHOLE: Insufficient territorial dynamics\n")

    # Victory condition loophole
    if not game_stats["victory_achieved"] and game_stats["rounds_played"] >= 15:
        log_file.write("🚨 VICTORY LOOPHOLE: Game too long without resolution\n")


if __name__ == "__main__":
    try:
        log_file, stats = run_complete_game_simulation()
        print(f"\n✅ Complete game simulation finished!")
        print(f"📊 Game Statistics:")
        print(f"  Rounds: {stats['rounds_played']}")
        print(f"  Expansions: {stats['total_expansions']}")
        print(f"  Combat Events: {stats['combat_events']}")
        print(f"  Victory: {'Yes' if stats['victory_achieved'] else 'No'}")
        print(f"\n📝 Detailed analysis available in: {log_file}")

    except Exception as e:
        print(f"❌ Simulation failed: {e}")
        import traceback

        traceback.print_exc()
