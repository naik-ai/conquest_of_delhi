#!/usr/bin/env python3
"""
Run a complete Conquest of Delhi game simulation with random strategy weights.
Generates comprehensive game data and saves to CSV.
"""

import random
import pandas as pd
from datetime import datetime
from game_logic import GameState, simulate_player_turn, GameDataCollector, Strategy
import json
import os


def create_random_strategy_weights():
    """Create random strategy weights that sum to 1.0"""
    weights = [random.random() for _ in range(4)]
    total = sum(weights)
    normalized = [w / total for w in weights]

    return {
        Strategy.ECONOMIC_RUSH: normalized[0],
        Strategy.CENTRAL_PUSH: normalized[1],
        Strategy.TERRAIN_SPECIALIST: normalized[2],
        Strategy.BLUFF_MASTER: normalized[3],
    }


def assign_random_player_strategies(game_state):
    """Assign random strategy weights to all players"""
    print("🎭 Assigning Random Strategy Weights:")
    print("=" * 50)

    for i, player in enumerate(game_state.players):
        # Create random weights
        player.strategy_weights = create_random_strategy_weights()

        # Display strategy weights
        dominant = player.get_dominant_strategy()
        print(f"Player {i+1}: {player.name}")
        print(f"  Dominant Strategy: {dominant.value.replace('_', ' ').title()}")
        print("  Strategy Weights:")
        for strategy, weight in player.strategy_weights.items():
            percentage = weight * 100
            print(f"    {strategy.value.replace('_', ' ').title()}: {percentage:.1f}%")
        print()


def run_complete_game_simulation():
    """Run a complete game simulation from start to finish"""
    print("🎮 Starting Complete Game Simulation")
    print("=" * 60)

    # Create game state with 4 players
    num_players = 4
    game_state = GameState(num_players)

    # Assign random strategy weights
    assign_random_player_strategies(game_state)

    # Initialize data collector
    game_id = f"sim_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    data_collector = GameDataCollector(game_id)

    # Game loop
    round_num = 1
    max_rounds = 20

    print(f"🏁 Starting Game Loop (Max {max_rounds} rounds)")
    print("=" * 60)

    while not game_state.game_ended and round_num <= max_rounds:
        print(f"\n🔄 ROUND {round_num}")
        print("-" * 30)

        # Record pre-round data
        for player in game_state.players:
            data_collector.record_turn_data(
                game_state, "round_start", player, f"Round {round_num} begins"
            )

        # Player turns
        round_events = []
        for player in game_state.players:
            print(
                f"  {player.name} ({player.get_dominant_strategy().value.replace('_', ' ').title()}) turn..."
            )

            # Simulate player turn
            events = simulate_player_turn(game_state, player)
            round_events.extend(events)

            # Record turn data
            action_details = "; ".join(events[-3:]) if events else "No actions"
            data_collector.record_turn_data(
                game_state, "player_turn", player, action_details
            )

        # Gold payout phase
        print("  💰 Gold payout phase...")
        game_state._gold_payout_phase()

        # Record post-payout data
        for player in game_state.players:
            data_collector.record_turn_data(
                game_state, "gold_collection", player, "Gold collected"
            )

        # Advance turn and check victory
        game_state.advance_turn()
        game_state._check_victory_conditions()

        # Print round summary
        print(f"  📊 Round {round_num} Summary:")
        for player in game_state.players:
            cities = len(player.cities_controlled)
            wealth = player.gold + player.treasury
            battles = player.battles_won
            print(
                f"    {player.name}: {cities} cities, ${wealth} wealth, {battles} battles"
            )

        # Print events
        if round_events:
            print("  📝 Key Events:")
            for event in round_events[-5:]:  # Show last 5 events
                print(f"    • {event}")

        round_num += 1

    # Final data recording
    print(f"\n🏁 GAME ENDED after {round_num-1} rounds")
    print("=" * 60)

    if game_state.winner:
        winner = next(p for p in game_state.players if p.player_id == game_state.winner)
        print(f"🏆 WINNER: {winner.name}")
        print(
            f"   Strategy: {winner.get_dominant_strategy().value.replace('_', ' ').title()}"
        )
        print(f"   Cities: {len(winner.cities_controlled)}")
        print(f"   Battles: {winner.battles_won}")
        print(f"   Wealth: ${winner.gold + winner.treasury}")
    else:
        print("⏰ Game ended due to time limit")
        # Find leader by cities, then wealth
        leader = max(
            game_state.players,
            key=lambda p: (len(p.cities_controlled), p.gold + p.treasury),
        )
        print(f"📊 LEADER: {leader.name}")

    # Record final state
    for player in game_state.players:
        data_collector.record_turn_data(
            game_state, "game_end", player, "Final position"
        )

    return game_state, data_collector


def save_simulation_results(game_state, data_collector):
    """Save simulation results to various formats"""
    print("\n💾 Saving Simulation Results")
    print("=" * 40)

    # Save CSV data
    csv_filename = data_collector.save_to_csv()
    print(f"✅ CSV data saved: {csv_filename}")

    # Save game state JSON
    json_filename = f"data/game_state_{data_collector.game_id}.json"
    os.makedirs("data", exist_ok=True)

    game_data = {
        "game_info": {
            "game_id": data_collector.game_id,
            "timestamp": datetime.now().isoformat(),
            "rounds": game_state.round_number - 1,
            "winner": game_state.winner,
            "game_ended": game_state.game_ended,
        },
        "players": [
            {
                "name": player.name,
                "strategy_weights": {
                    k.value: v for k, v in player.strategy_weights.items()
                },
                "dominant_strategy": player.get_dominant_strategy().value,
                "final_cities": len(player.cities_controlled),
                "final_wealth": player.gold + player.treasury,
                "battles_won": player.battles_won,
                "capital_city": player.capital_city,
            }
            for player in game_state.players
        ],
        "final_standings": sorted(
            [
                {
                    "player": player.name,
                    "cities": len(player.cities_controlled),
                    "wealth": player.gold + player.treasury,
                    "battles": player.battles_won,
                    "score": len(player.cities_controlled) * 100
                    + player.battles_won * 10
                    + (player.gold + player.treasury),
                }
                for player in game_state.players
            ],
            key=lambda x: x["score"],
            reverse=True,
        ),
    }

    with open(json_filename, "w") as f:
        json.dump(game_data, f, indent=2)

    print(f"✅ Game state saved: {json_filename}")

    return csv_filename, json_filename


def analyze_simulation_data(csv_filename):
    """Perform basic analysis on the simulation data"""
    print("\n📊 Simulation Analysis")
    print("=" * 30)

    # Load data
    df = pd.read_csv(csv_filename)

    # Basic statistics
    total_turns = len(df)
    unique_players = df["player_name"].nunique()
    total_rounds = df["round_number"].max()

    print(f"Total data points: {total_turns}")
    print(f"Players: {unique_players}")
    print(f"Rounds played: {total_rounds}")

    # Strategy effectiveness
    print("\n🎯 Strategy Performance:")
    strategy_stats = (
        df.groupby("dominant_strategy")
        .agg(
            {"cities_controlled": "mean", "total_wealth": "mean", "battles_won": "mean"}
        )
        .round(2)
    )

    print(strategy_stats)

    # Victory analysis
    final_data = df[df["phase"] == "game_end"]
    if not final_data.empty:
        print(f"\n🏆 Final Results: {len(final_data)} players completed the game")

    return df


def main():
    """Main simulation function"""
    print("🎲 Conquest of Delhi - Complete Game Simulation")
    print("=" * 60)
    print("Generating random strategy weights and running full game...")
    print()

    try:
        # Run simulation
        game_state, data_collector = run_complete_game_simulation()

        # Save results
        csv_file, json_file = save_simulation_results(game_state, data_collector)

        # Analyze data
        analyze_simulation_data(csv_file)

        print("\n✨ Simulation Complete!")
        print("📁 Files generated:")
        print(f"   • {csv_file}")
        print(f"   • {json_file}")
        print("\n🎮 Run this script again to generate more simulation data!")

        return True

    except Exception as e:
        print(f"❌ Error during simulation: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
