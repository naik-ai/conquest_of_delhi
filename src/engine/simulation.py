"""
Simulation runner for 28 Ways to Delhi.
Coordinates automated gameplay with AI players and collects results.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
import asyncio
import time
import random
from datetime import datetime

from src.engine.models import GameState, Player, City
from src.engine.game import (
    initialize_game,
    roll_dice,
    get_city_by_dice,
    compute_payout_path,
    resolve_muscle,
    run_auction,
    check_end_conditions,
)
from src.engine.board import load_board_config
from src.engine.ai import AIPlayer, PlayerStrategy, DecisionContext, create_ai_players


@dataclass
class SimulationResults:
    """Results from a single game simulation."""

    simulation_id: int
    winner_id: str
    winner_strategy: str
    final_score: int
    rounds_played: int
    num_players: int
    game_duration_seconds: float
    timestamp: str
    player_results: List[Dict[str, Any]] = field(default_factory=list)
    game_events: List[str] = field(default_factory=list)


@dataclass
class BatchResults:
    """Results from a batch of simulations."""

    total_simulations: int
    completed_simulations: int
    results: List[SimulationResults] = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None


class SimulationRunner:
    """Runs automated game simulations with AI players."""

    def __init__(
        self,
        num_simulations: int,
        num_players: int,
        strategies: List[str],
        speed: str,
        enable_logging: bool = True,
        save_states: bool = False,
        randomize_strategies: bool = False,
    ):
        self.num_simulations = num_simulations
        self.num_players = num_players
        self.strategies = strategies
        self.speed = speed
        self.enable_logging = enable_logging
        self.save_states = save_states
        self.randomize_strategies = randomize_strategies

        # Speed settings (seconds between actions)
        self.speed_delays = {
            "Instant": 0.0,
            "Fast": 0.1,
            "Normal": 0.5,
            "Slow": 1.0,
            "Debug": 2.0,
        }
        self.delay = self.speed_delays.get(speed, 0.1)

    async def run_batch(self) -> BatchResults:
        """Run a batch of simulations."""
        batch_results = BatchResults(
            total_simulations=self.num_simulations, completed_simulations=0
        )

        for sim_id in range(1, self.num_simulations + 1):
            try:
                result = await self.run_single_simulation(sim_id)
                batch_results.results.append(result)
                batch_results.completed_simulations += 1

                if self.enable_logging:
                    print(
                        f"Simulation {sim_id}/{self.num_simulations} completed: "
                        f"Winner: {result.winner_id} ({result.winner_strategy}) "
                        f"Score: ₹{result.final_score} Rounds: {result.rounds_played}"
                    )

                # Small delay between simulations
                if self.delay > 0:
                    await asyncio.sleep(self.delay * 0.5)

            except Exception as e:
                if self.enable_logging:
                    print(f"Simulation {sim_id} failed: {e}")

        batch_results.end_time = datetime.now()
        return batch_results

    async def run_single_simulation(self, sim_id: int) -> SimulationResults:
        """Run a single game simulation."""
        start_time = time.time()

        # Setup game
        game_state, ai_players = self._setup_game(sim_id)

        # Track events
        events = []
        events.append(f"Game {sim_id} started with {self.num_players} players")

        # Main game loop
        round_count = 0
        max_rounds = 20

        while round_count < max_rounds and not game_state.game_over:
            round_count += 1
            events.append(f"Round {round_count} begins")

            # Process each player's turn
            for player_id in game_state.players.keys():
                if game_state.game_over:
                    break

                game_state.active_player_id = player_id
                await self._process_player_turn(game_state, ai_players, events)

                # Check win conditions
                game_ended, winner_id = check_end_conditions(game_state)
                if game_ended:
                    game_state.game_over = True
                    events.append(f"Game ended: {winner_id} wins!")
                    break

                if self.delay > 0:
                    await asyncio.sleep(self.delay)

        # Calculate final results
        end_time = time.time()
        winner_id, winner_strategy, final_score = self._calculate_winner(
            game_state, ai_players
        )

        # Create player results
        player_results = []
        for player_id, player in game_state.players.items():
            ai_player = next(ai for ai in ai_players if ai.player_id == player_id)
            total_value = self._calculate_player_value(player, game_state)

            player_results.append(
                {
                    "player_id": player_id,
                    "strategy": ai_player.strategy.value,
                    "final_cash": player.cash,
                    "cities_owned": len(player.cities_owned),
                    "total_value": total_value,
                    "muscle_power": player.total_power_in_hand
                    + player.total_power_on_board,
                }
            )

        return SimulationResults(
            simulation_id=sim_id,
            winner_id=winner_id,
            winner_strategy=winner_strategy,
            final_score=final_score,
            rounds_played=round_count,
            num_players=self.num_players,
            game_duration_seconds=end_time - start_time,
            timestamp=datetime.now().isoformat(),
            player_results=player_results,
            game_events=events if self.enable_logging else [],
        )

    def _setup_game(self, sim_id: int) -> tuple[GameState, List[AIPlayer]]:
        """Setup a new game with AI players."""
        # Create player names
        player_names = [f"AI_Player_{i+1}" for i in range(self.num_players)]

        # Determine strategies
        if self.randomize_strategies:
            available_strategies = [
                "Aggressive",
                "Defensive",
                "Balanced",
                "Economic",
                "Opportunistic",
            ]
            strategies = [
                random.choice(available_strategies) for _ in range(self.num_players)
            ]
        else:
            strategies = self.strategies[: self.num_players]
            # Pad with balanced if not enough strategies provided
            while len(strategies) < self.num_players:
                strategies.append("Balanced")

        # Create AI players
        ai_players = create_ai_players(player_names, strategies)

        # Setup game
        board_config = load_board_config()
        cities = {}

        for city_name, (x, y) in board_config["positions"].items():
            if city_name == "Delhi NCT":
                layer = 0
            else:
                delhi_pos = board_config["positions"]["Delhi NCT"]
                distance = ((x - delhi_pos[0]) ** 2 + (y - delhi_pos[1]) ** 2) ** 0.5
                layer = round(distance / 200)

            cities[city_name] = City(
                name=city_name,
                face_value=board_config["city_values"][city_name],
                layer=layer,
                position=(x, y),
                dice_code=None,
            )

        game_state = initialize_game(player_names, cities)

        return game_state, ai_players

    async def _process_player_turn(
        self, game_state: GameState, ai_players: List[AIPlayer], events: List[str]
    ):
        """Process a single player's turn."""
        current_player_id = game_state.active_player_id
        ai_player = next(ai for ai in ai_players if ai.player_id == current_player_id)

        # Create decision context
        context = DecisionContext(
            game_state=game_state,
            player_id=current_player_id,
            current_round=game_state.round,
            remaining_rounds=20 - game_state.round,
            player_standings=self._get_player_standings(game_state, ai_players),
        )

        # 1. Roll dice
        source_dice, dest_dice = roll_dice()
        game_state.source_dice = source_dice
        game_state.dest_dice = dest_dice

        source_city = get_city_by_dice(source_dice, game_state.cities)
        dest_city = get_city_by_dice(dest_dice, game_state.cities)

        events.append(
            f"{current_player_id}: Rolled {source_dice}→{source_city}, {dest_dice}→{dest_city}"
        )

        # 2. Calculate payout
        if source_city and dest_city:
            payout_path = compute_payout_path(game_state, source_city, dest_city)
            total_payout = sum(keep for _, keep, _ in payout_path)
            game_state.players[current_player_id].cash += total_payout
            events.append(f"{current_player_id}: Received ₹{total_payout} payout")

        # 3. Muscle action (if AI decides to)
        available_cities = list(game_state.cities.keys())
        muscle_decision = ai_player.decide_muscle_action(context, available_cities)

        if muscle_decision:
            action_type, target_city, chips = muscle_decision
            # Simplified muscle resolution
            if (
                action_type == "attack"
                and game_state.players[current_player_id].cash >= 5
            ):
                game_state.players[current_player_id].cash -= 5
                events.append(f"{current_player_id}: Muscle attack on {target_city}")
            elif action_type == "defend":
                events.append(f"{current_player_id}: Muscle defense on {target_city}")

        # 4. City auction (simplified - if unowned city was destination)
        if (
            dest_city
            and dest_city not in game_state.city_owners
            and dest_city != "Delhi NCT"
        ):
            city_value = game_state.cities[dest_city].face_value
            bid = ai_player.decide_auction_bid(context, dest_city, city_value // 2)

            if bid > 0 and game_state.players[current_player_id].cash >= bid:
                game_state.players[current_player_id].cash -= bid
                game_state.players[current_player_id].cities_owned.add(dest_city)
                game_state.city_owners[dest_city] = current_player_id
                events.append(f"{current_player_id}: Bought {dest_city} for ₹{bid}")

        # 5. Check if player wants to buy Delhi
        if ai_player.should_buy_delhi(context):
            if game_state.players[current_player_id].cash >= 1000:
                game_state.players[current_player_id].cash -= 1000
                game_state.game_over = True
                events.append(
                    f"{current_player_id}: Bought Delhi for ₹1,000 - INSTANT WIN!"
                )

    def _get_player_standings(
        self, game_state: GameState, ai_players: List[AIPlayer]
    ) -> List[tuple[str, int]]:
        """Get current player standings by total value."""
        standings = []

        for player_id, player in game_state.players.items():
            total_value = self._calculate_player_value(player, game_state)
            standings.append((player_id, total_value))

        # Sort by total value (descending)
        standings.sort(key=lambda x: x[1], reverse=True)
        return standings

    def _calculate_player_value(self, player: Player, game_state: GameState) -> int:
        """Calculate total value for a player."""
        city_value = sum(
            game_state.cities[city].face_value
            for city in player.cities_owned
            if city in game_state.cities
        )
        return player.cash + city_value

    def _calculate_winner(
        self, game_state: GameState, ai_players: List[AIPlayer]
    ) -> tuple[str, str, int]:
        """Calculate the winner and their details."""
        standings = self._get_player_standings(game_state, ai_players)

        if standings:
            winner_id, final_score = standings[0]
            ai_player = next(ai for ai in ai_players if ai.player_id == winner_id)
            return winner_id, ai_player.strategy.value, final_score

        return "Unknown", "Unknown", 0


# Utility functions for creating quick simulation batches
def run_quick_simulation(
    num_players: int = 3, strategies: List[str] = None
) -> SimulationResults:
    """Run a quick single simulation for testing."""
    if strategies is None:
        strategies = ["Aggressive", "Defensive", "Economic"]

    runner = SimulationRunner(
        num_simulations=1,
        num_players=num_players,
        strategies=strategies,
        speed="Instant",
        enable_logging=False,
    )

    # Run synchronously for testing
    import asyncio

    return asyncio.run(runner.run_single_simulation(1))
