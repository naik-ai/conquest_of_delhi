"""
AI Player system for 28 Ways to Delhi simulation.
Implements different strategies for automated decision making.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple
import random
import math

from src.engine.models import GameState, Player, City


class PlayerStrategy(Enum):
    """Available AI player strategies."""

    AGGRESSIVE = "Aggressive"
    DEFENSIVE = "Defensive"
    BALANCED = "Balanced"
    ECONOMIC = "Economic"
    OPPORTUNISTIC = "Opportunistic"


@dataclass
class DecisionContext:
    """Context information for AI decision making."""

    game_state: GameState
    player_id: str
    current_round: int
    remaining_rounds: int
    player_standings: List[Tuple[str, int]]  # (player_id, total_value)


class AIPlayer:
    """AI player that makes automated decisions based on strategy."""

    def __init__(self, player_id: str, strategy: PlayerStrategy):
        self.player_id = player_id
        self.strategy = strategy
        self.risk_tolerance = self._get_risk_tolerance()
        self.aggression_level = self._get_aggression_level()

    def _get_risk_tolerance(self) -> float:
        """Get risk tolerance based on strategy (0.0 = conservative, 1.0 = high risk)."""
        tolerance_map = {
            PlayerStrategy.AGGRESSIVE: 0.9,
            PlayerStrategy.DEFENSIVE: 0.1,
            PlayerStrategy.BALANCED: 0.5,
            PlayerStrategy.ECONOMIC: 0.3,
            PlayerStrategy.OPPORTUNISTIC: 0.6,
        }
        return tolerance_map[self.strategy]

    def _get_aggression_level(self) -> float:
        """Get aggression level for muscle actions (0.0 = passive, 1.0 = very aggressive)."""
        aggression_map = {
            PlayerStrategy.AGGRESSIVE: 0.8,
            PlayerStrategy.DEFENSIVE: 0.2,
            PlayerStrategy.BALANCED: 0.4,
            PlayerStrategy.ECONOMIC: 0.1,
            PlayerStrategy.OPPORTUNISTIC: 0.5,
        }
        return aggression_map[self.strategy]

    def decide_auction_bid(
        self, context: DecisionContext, city: str, current_high_bid: int
    ) -> int:
        """Decide how much to bid in a city auction."""
        player = context.game_state.players[self.player_id]
        city_obj = context.game_state.cities[city]

        # Base value assessment
        base_value = city_obj.face_value

        # Strategy-specific adjustments
        if self.strategy == PlayerStrategy.ECONOMIC:
            # Economic players bid conservatively, focus on value
            max_bid = min(base_value * 0.8, player.cash * 0.3)
        elif self.strategy == PlayerStrategy.AGGRESSIVE:
            # Aggressive players bid more, especially for strategic cities
            max_bid = min(base_value * 1.2, player.cash * 0.6)
        elif self.strategy == PlayerStrategy.DEFENSIVE:
            # Defensive players bid moderately to secure income
            max_bid = min(base_value * 0.9, player.cash * 0.4)
        else:  # Balanced, Opportunistic
            max_bid = min(base_value * 1.0, player.cash * 0.5)

        # Adjust based on game state
        if context.remaining_rounds < 5:
            # End game - be more aggressive
            max_bid *= 1.3

        # Position-based adjustment
        my_position = self._get_player_position(context)
        if my_position > 2:  # Behind - be more aggressive
            max_bid *= 1.2

        # Don't bid if we can't afford it
        if current_high_bid >= max_bid:
            return 0

        # Bid slightly above current high bid, but within our limit
        bid = min(current_high_bid + random.randint(5, 20), int(max_bid))
        return max(0, min(bid, player.cash))

    def decide_muscle_action(
        self, context: DecisionContext, available_targets: List[str]
    ) -> Optional[Tuple[str, str, List[int]]]:
        """Decide on muscle action: (action_type, target_city, chips_to_use)."""
        player = context.game_state.players[self.player_id]

        if not available_targets or player.cash < 5:
            return None

        # Strategy-specific decision making
        if self.strategy == PlayerStrategy.AGGRESSIVE:
            return self._aggressive_muscle_decision(context, available_targets)
        elif self.strategy == PlayerStrategy.DEFENSIVE:
            return self._defensive_muscle_decision(context, available_targets)
        elif self.strategy == PlayerStrategy.ECONOMIC:
            # Economic players rarely use muscle (wastes money)
            if random.random() < 0.1:
                return self._defensive_muscle_decision(context, available_targets)
            return None
        else:  # Balanced, Opportunistic
            return self._balanced_muscle_decision(context, available_targets)

    def _aggressive_muscle_decision(
        self, context: DecisionContext, targets: List[str]
    ) -> Optional[Tuple[str, str, List[int]]]:
        """Aggressive muscle strategy - attack valuable cities."""
        player = context.game_state.players[self.player_id]

        # Target high-value cities controlled by other players
        best_target = None
        best_value = 0

        for city in targets:
            if city in context.game_state.city_owners:
                owner = context.game_state.city_owners[city]
                if owner != self.player_id:
                    city_value = context.game_state.cities[city].face_value
                    if city_value > best_value:
                        best_target = city
                        best_value = city_value

        if best_target and random.random() < self.aggression_level:
            # Use high-value chips for attack
            chips_to_use = (
                [5, 5]
                if len([c for c in player.muscle_in_hand.get(5, [])]) >= 2
                else [5]
            )
            return ("attack", best_target, chips_to_use)

        return None

    def _defensive_muscle_decision(
        self, context: DecisionContext, targets: List[str]
    ) -> Optional[Tuple[str, str, List[int]]]:
        """Defensive muscle strategy - defend own cities."""
        player = context.game_state.players[self.player_id]

        # Defend our most valuable cities
        my_cities = [city for city in player.cities_owned if city in targets]
        if my_cities:
            # Find most valuable city to defend
            best_city = max(
                my_cities, key=lambda c: context.game_state.cities[c].face_value
            )

            if random.random() < 0.6:  # 60% chance to defend
                chips_to_use = [2] if player.muscle_in_hand.get(2, 0) > 0 else [1]
                return ("defend", best_city, chips_to_use)

        return None

    def _balanced_muscle_decision(
        self, context: DecisionContext, targets: List[str]
    ) -> Optional[Tuple[str, str, List[int]]]:
        """Balanced muscle strategy - mix of attack and defense."""
        if random.random() < 0.5:
            return self._aggressive_muscle_decision(context, targets)
        else:
            return self._defensive_muscle_decision(context, targets)

    def _get_player_position(self, context: DecisionContext) -> int:
        """Get current player position (1 = first place, higher = worse position)."""
        standings = context.player_standings
        for i, (player_id, _) in enumerate(standings):
            if player_id == self.player_id:
                return i + 1
        return len(standings)

    def evaluate_city_priority(self, context: DecisionContext, city: str) -> float:
        """Evaluate priority of acquiring a city (0.0 = low, 1.0 = high priority)."""
        city_obj = context.game_state.cities[city]

        # Base priority from city value
        max_city_value = max(c.face_value for c in context.game_state.cities.values())
        base_priority = city_obj.face_value / max_city_value

        # Strategy adjustments
        if self.strategy == PlayerStrategy.ECONOMIC:
            # Economic players prioritize high-value cities
            return base_priority
        elif self.strategy == PlayerStrategy.AGGRESSIVE:
            # Aggressive players consider strategic position
            strategic_bonus = 0.2 if city_obj.layer <= 2 else 0.0  # Prefer inner layers
            return min(1.0, base_priority + strategic_bonus)
        elif self.strategy == PlayerStrategy.DEFENSIVE:
            # Defensive players prefer outer, safer cities
            defensive_bonus = 0.1 if city_obj.layer >= 3 else 0.0
            return min(1.0, base_priority + defensive_bonus)
        else:
            return base_priority

    def should_buy_delhi(self, context: DecisionContext) -> bool:
        """Decide whether to buy Delhi for instant win."""
        player = context.game_state.players[self.player_id]

        # Need ₹1,000 to buy Delhi
        if player.cash < 1000:
            return False

        # Check if we're likely to win anyway
        my_position = self._get_player_position(context)

        # If we're winning and it's late game, consider buying Delhi
        if my_position == 1 and context.remaining_rounds < 3:
            return random.random() < 0.8

        # If we're behind and have the money, buy Delhi
        if my_position > 2:
            return random.random() < 0.9

        # Otherwise, continue playing normally
        return random.random() < 0.1


def create_ai_players(player_names: List[str], strategies: List[str]) -> List[AIPlayer]:
    """Create AI players with specified strategies."""
    ai_players = []

    for i, name in enumerate(player_names):
        strategy_name = strategies[i] if i < len(strategies) else "Balanced"
        strategy = PlayerStrategy(strategy_name)
        ai_players.append(AIPlayer(name, strategy))

    return ai_players


def get_strategy_description(strategy: PlayerStrategy) -> str:
    """Get description of a strategy."""
    descriptions = {
        PlayerStrategy.AGGRESSIVE: "High-risk, high-reward with focus on muscle warfare and territory control",
        PlayerStrategy.DEFENSIVE: "Conservative play focusing on city defense and steady income generation",
        PlayerStrategy.BALANCED: "Mixed approach balancing offensive and defensive strategies",
        PlayerStrategy.ECONOMIC: "Maximize cash flow and efficient city purchases, minimal muscle use",
        PlayerStrategy.OPPORTUNISTIC: "Adaptive strategy based on real-time game state analysis",
    }
    return descriptions[strategy]
