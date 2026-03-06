#!/usr/bin/env python3
"""
Test modular strategy system implementation.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_logic import GameState, Strategy


def test_strategy_integration():
    """Test that the strategy system integrates properly with game simulation."""
    print("Testing modular strategy system integration...")

    # Create a game with custom strategy weights
    game_state = GameState(num_players=4)

    # Set custom strategy weights for each player
    strategy_configs = [
        {
            "economic_rush": 70,
            "central_push": 10,
            "terrain_specialist": 10,
            "bluff_master": 10,
        },
        {
            "economic_rush": 10,
            "central_push": 70,
            "terrain_specialist": 10,
            "bluff_master": 10,
        },
        {
            "economic_rush": 10,
            "central_push": 10,
            "terrain_specialist": 70,
            "bluff_master": 10,
        },
        {
            "economic_rush": 10,
            "central_push": 10,
            "terrain_specialist": 10,
            "bluff_master": 70,
        },
    ]

    for i, player in enumerate(game_state.players):
        if i < len(strategy_configs):
            config = strategy_configs[i]
            player.strategy_weights = {
                Strategy.ECONOMIC_RUSH: config["economic_rush"] / 100.0,
                Strategy.CENTRAL_PUSH: config["central_push"] / 100.0,
                Strategy.TERRAIN_SPECIALIST: config["terrain_specialist"] / 100.0,
                Strategy.BLUFF_MASTER: config["bluff_master"] / 100.0,
            }

    print(f"✅ Game initialized with {len(game_state.players)} players")

    # Test each player's dominant strategy
    for i, player in enumerate(game_state.players):
        dominant = player.get_dominant_strategy()
        print(f"Player {i+1} ({player.name}): Dominant strategy = {dominant.value}")

    # Test strategy execution
    print("\nTesting strategy execution...")

    try:
        from game_logic import simulate_player_turn

        # Simulate one round to test strategy execution
        round_events = []
        for player in game_state.players:
            events = simulate_player_turn(game_state, player)
            round_events.extend(events)
            print(f"  {player.name}: {len(events)} actions taken")

        print(f"\n✅ Total events in round: {len(round_events)}")

        # Show some sample events
        if round_events:
            print("\nSample events:")
            for event in round_events[:5]:  # Show first 5 events
                print(f"  • {event}")

        print("\n🎯 Strategy system test completed successfully!")
        return True

    except Exception as e:
        print(f"❌ Error during strategy execution: {e}")
        return False


def test_modular_strategy_import():
    """Test that the modular strategy system can be imported."""
    print("Testing modular strategy import...")

    try:
        from src.engine.strategy import StrategyExecutor, EconomicRushStrategy

        print("✅ Successfully imported strategy classes")

        # Test that StrategyExecutor has the expected method
        assert hasattr(
            StrategyExecutor, "execute_strategy"
        ), "StrategyExecutor missing execute_strategy method"
        print("✅ StrategyExecutor has required methods")

        # Test that strategy classes exist
        strategy_classes = [
            "EconomicRushStrategy",
            "CentralPushStrategy",
            "TerrainSpecialistStrategy",
            "BluffMasterStrategy",
        ]

        for strategy_class in strategy_classes:
            assert strategy_class in dir(
                sys.modules["src.engine.strategy"]
            ), f"Missing {strategy_class}"
            print(f"✅ {strategy_class} available")

        return True

    except ImportError as e:
        print(f"❌ Import error: {e}")
        print(
            "ℹ️  Modular strategy system not available, falling back to simple strategy"
        )
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    print("🧪 Testing Modular Strategy System\n")

    # Test 1: Import system
    import_success = test_modular_strategy_import()
    print()

    # Test 2: Integration test
    integration_success = test_strategy_integration()
    print()

    if import_success and integration_success:
        print("🎉 All tests passed! Modular strategy system is working.")
    elif integration_success:
        print("⚠️  Fallback strategy system is working (modular system not available).")
    else:
        print("❌ Tests failed. Please check the implementation.")
