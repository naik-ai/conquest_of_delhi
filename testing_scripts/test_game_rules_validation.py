#!/usr/bin/env python3
"""
Game Rules Validation Test
Comprehensive test to validate all game mechanics according to game_metadata.json
"""

import json
from game_logic import GameState, simulate_player_turn, GAME_META
from map_generator import create_default_map_data
from datetime import datetime
import os


def run_comprehensive_game_test():
    """Run a complete game and validate all mechanics."""
    print("🎮 Starting Comprehensive Game Rules Validation")
    print("=" * 60)

    # Create game state
    game_state = GameState(4)
    print(f"✅ Game initialized with {len(game_state.players)} players")

    # Validate initial setup
    validate_initial_setup(game_state)

    # Run game simulation with detailed logging
    log_filename = (
        f"data/validation_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    os.makedirs("data", exist_ok=True)

    round_count = 0
    max_rounds = 10  # Limit for testing

    with open(log_filename, "w") as log_file:
        log_file.write(f"GAME VALIDATION TEST - {datetime.now()}\n")
        log_file.write("=" * 60 + "\n\n")

        while not game_state.game_ended and round_count < max_rounds:
            round_count += 1
            log_file.write(f"\n🔄 ROUND {round_count} START\n")
            log_file.write("-" * 40 + "\n")

            # Test dice mechanism
            print(f"\n🎲 Testing Round {round_count} - Dice & Income")
            dice_events = game_state._gold_payout_phase()
            for event in dice_events:
                print(f"  {event}")
                log_file.write(f"DICE: {event}\n")

            # Test regular income
            print(f"🏛️ Testing Regular Income Collection")
            income_events = game_state._collect_regular_income()
            for event in income_events:
                print(f"  {event}")
                log_file.write(f"INCOME: {event}\n")

            # Player turns
            print(f"👥 Testing Player Strategies")
            for player in game_state.players:
                print(f"\n  🎯 {player.name} ({player.get_dominant_strategy().value})")

                # Log player state before turn
                log_file.write(f"\nPLAYER: {player.name} TURN START\n")
                log_file.write(f"  Gold: {player.gold}, Treasury: {player.treasury}\n")
                log_file.write(
                    f"  Cities: {len(player.cities_controlled)} - {', '.join(player.cities_controlled)}\n"
                )
                log_file.write(f"  Capital: {player.capital_city or 'None'}\n")

                try:
                    player_events = simulate_player_turn(game_state, player)
                    for event in player_events:
                        print(f"    • {event}")
                        log_file.write(f"ACTION: {event}\n")

                except Exception as e:
                    error_msg = f"❌ ERROR in {player.name}'s turn: {e}"
                    print(f"    {error_msg}")
                    log_file.write(f"ERROR: {error_msg}\n")

            # Advance turn and check victory
            game_state.advance_turn()
            game_state._check_victory_conditions()

            # Log round summary
            log_file.write(f"\n📊 ROUND {round_count} SUMMARY\n")
            for player in game_state.players:
                total_wealth = player.gold + player.treasury
                log_file.write(
                    f"  {player.name}: {len(player.cities_controlled)} cities, "
                    f"${total_wealth} wealth, {player.battles_won} battles\n"
                )

            if game_state.game_ended:
                winner = next(
                    p for p in game_state.players if p.player_id == game_state.winner
                )
                victory_msg = f"🏆 GAME WON BY {winner.name}!"
                print(f"\n{victory_msg}")
                log_file.write(f"\n{victory_msg}\n")
                break

    print(f"\n📝 Detailed log saved to: {log_filename}")

    # Validate final state
    validate_final_state(game_state, round_count)

    return game_state, log_filename


def validate_initial_setup(game_state):
    """Validate initial game setup according to metadata."""
    print("\n🔍 Validating Initial Setup...")

    # Check player count
    assert (
        len(game_state.players) <= GAME_META["game_info"]["players"]["max"]
    ), "Too many players"
    assert (
        len(game_state.players) >= GAME_META["game_info"]["players"]["min"]
    ), "Too few players"
    print(f"✅ Player count: {len(game_state.players)} (valid)")

    # Check starting resources
    starting_gold = GAME_META["starting_resources"]["gold"]
    for player in game_state.players:
        assert (
            player.gold == starting_gold
        ), f"{player.name} has {player.gold} gold, expected {starting_gold}"
        assert (
            player.treasury == 0
        ), f"{player.name} has {player.treasury} treasury, expected 0"
        assert (
            len(player.cities_controlled) == 1
        ), f"{player.name} controls {len(player.cities_controlled)} cities, expected 1"
        assert (
            player.capital_city is None
        ), f"{player.name} has capital {player.capital_city}, expected None"
    print(
        f"✅ Starting resources: All players have {starting_gold} gold, 1 city, no capital"
    )

    # Check city count and rings
    total_cities = len(game_state.cities)
    expected_total = sum(
        len(ring["cities"]) for ring in GAME_META["board_structure"]["rings"].values()
    )
    assert (
        total_cities == expected_total
    ), f"Found {total_cities} cities, expected {expected_total}"
    print(f"✅ City count: {total_cities} cities (correct)")

    # Check ring distribution
    ring_counts = {}
    for city in game_state.cities.values():
        ring_counts[city.ring] = ring_counts.get(city.ring, 0) + 1

    for ring_num, ring_data in GAME_META["board_structure"]["rings"].items():
        ring_num = int(ring_num)
        expected_count = len(ring_data["cities"])
        actual_count = ring_counts.get(ring_num, 0)
        assert (
            actual_count == expected_count
        ), f"Ring {ring_num} has {actual_count} cities, expected {expected_count}"
    print(f"✅ Ring distribution: {ring_counts} (correct)")


def validate_final_state(game_state, rounds_played):
    """Validate final game state and mechanics."""
    print(f"\n🏁 Validating Final State (after {rounds_played} rounds)...")

    # Check that economics are working
    total_wealth = sum(p.gold + p.treasury for p in game_state.players)
    print(f"💰 Total player wealth: {total_wealth}")

    if (
        total_wealth
        == len(game_state.players) * GAME_META["starting_resources"]["gold"]
    ):
        print("⚠️  WARNING: Total wealth unchanged - income might not be working")
    else:
        print(
            f"✅ Wealth changed from initial {len(game_state.players) * GAME_META['starting_resources']['gold']} to {total_wealth}"
        )

    # Check expansion
    total_controlled = sum(len(p.cities_controlled) for p in game_state.players)
    if total_controlled == len(game_state.players):
        print("⚠️  WARNING: No expansion - each player still has 1 city")
    else:
        print(f"✅ Expansion occurred: {total_controlled} cities controlled by players")

    # Check battles
    total_battles = sum(p.battles_won for p in game_state.players)
    if total_battles == 0:
        print("⚠️  WARNING: No battles fought")
    else:
        print(f"✅ Combat occurred: {total_battles} total battles won")

    # Check capitals
    capitals_established = sum(1 for p in game_state.players if p.capital_city)
    print(f"🏛️  Capitals established: {capitals_established}/{len(game_state.players)}")


def analyze_game_balance():
    """Analyze if the game balance matches metadata specifications."""
    print("\n⚖️  Analyzing Game Balance...")

    # Check victory condition thresholds
    territorial_threshold = GAME_META["victory_conditions"]["territorial_control"][
        "threshold"
    ]
    battle_threshold = GAME_META["victory_conditions"]["battle_master"]["threshold"]

    print(f"🎯 Victory Conditions:")
    print(f"  • Territorial Control: {territorial_threshold} cities")
    print(f"  • Battle Master: {battle_threshold} battles")
    print(f"  • Delhi Conquest: Instant win")

    # Check cost balance
    print(f"\n💸 City Claim Costs:")
    costs = GAME_META["game_costs"]["city_claim"]["calculated_costs"]
    for ring, cost in costs.items():
        if isinstance(cost, int):
            print(f"  • {ring}: {cost} gold")
        else:
            print(f"  • {ring}: {cost}")


if __name__ == "__main__":
    # Run comprehensive test
    try:
        game_state, log_file = run_comprehensive_game_test()
        analyze_game_balance()

        print("\n" + "=" * 60)
        print("🎉 VALIDATION COMPLETE!")
        print(f"📁 Log file: {log_file}")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ VALIDATION FAILED: {e}")
        import traceback

        traceback.print_exc()
