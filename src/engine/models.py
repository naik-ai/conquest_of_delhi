"""
Core data models for Conquest of Delhi game engine.
Simplified strategic board game with dice-based income and terrain combat.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set
import random


class TerrainType(Enum):
    PLAINS = "plains"
    FOREST = "forest"
    HILLS = "hills"
    DESERT = "desert"


class UnitType(Enum):
    INFANTRY = "infantry"
    CAVALRY = "cavalry"
    ARTILLERY = "artillery"
    ARCHERS = "archers"
    DUMMY = "dummy"


class PlayerStrategy(Enum):
    ECONOMIC_RUSH = "economic_rush"
    CENTRAL_PUSH = "central_push"
    TERRAIN_SPECIALIST = "terrain_specialist"
    BLUFF_MASTER = "bluff_master"
    AGGRESSIVE_EXPANSION = "aggressive_expansion"
    DIPLOMATIC = "diplomatic"


@dataclass
class Unit:
    """Represents a military unit with terrain preferences."""

    unit_id: str
    unit_type: UnitType
    owner_id: str
    is_revealed: bool = False

    @property
    def base_power(self) -> int:
        """Base combat power before terrain bonuses."""
        power_map = {
            UnitType.INFANTRY: 2,
            UnitType.ARCHERS: 2,
            UnitType.CAVALRY: 3,
            UnitType.ARTILLERY: 4,
            UnitType.DUMMY: 0,
        }
        return power_map[self.unit_type]

    def get_combat_power(self, terrain: TerrainType) -> int:
        """Get combat power with terrain bonuses applied."""
        base = self.base_power

        # Double power in preferred terrain
        preferred_terrain = {
            UnitType.INFANTRY: TerrainType.FOREST,
            UnitType.CAVALRY: TerrainType.DESERT,
            UnitType.ARTILLERY: TerrainType.PLAINS,
            UnitType.ARCHERS: TerrainType.HILLS,
            UnitType.DUMMY: None,
        }

        if preferred_terrain[self.unit_type] == terrain:
            return base * 2
        return base


@dataclass
class CityState:
    """Represents the state of a city in the game."""

    name: str
    controller: Optional[str] = None  # Player ID who controls this city
    units: List[Unit] = field(default_factory=list)
    accumulated_gold: int = 0  # Gold that accumulates when city is unowned

    @property
    def is_neutral(self) -> bool:
        """Check if city is neutral (uncontrolled)."""
        return self.controller is None

    def add_unit(self, unit: Unit):
        """Add a unit to this city."""
        self.units.append(unit)

    def remove_unit(self, unit_id: str) -> Optional[Unit]:
        """Remove and return a unit by ID."""
        for i, unit in enumerate(self.units):
            if unit.unit_id == unit_id:
                return self.units.pop(i)
        return None

    def get_total_power(self, terrain: TerrainType) -> int:
        """Calculate total combat power of all units in this city."""
        return sum(unit.get_combat_power(terrain) for unit in self.units)


@dataclass
class Player:
    """Represents a player in the game."""

    player_id: str
    name: str
    strategy: PlayerStrategy
    treasury: int = 15  # Starting gold
    controlled_cities: Set[str] = field(default_factory=set)
    scout_tokens: int = 3  # For revealing enemy units
    actions_remaining: int = 4  # Actions per turn

    # Statistics
    battles_won: int = 0
    cities_captured: int = 0

    def can_afford(self, cost: int) -> bool:
        """Check if player can afford a purchase."""
        return self.treasury >= cost

    def spend_gold(self, amount: int) -> bool:
        """Spend gold if available. Returns True if successful."""
        if self.can_afford(amount):
            self.treasury -= amount
            return True
        return False

    def add_gold(self, amount: int):
        """Add gold to treasury."""
        self.treasury += amount

    def control_city(self, city_name: str):
        """Take control of a city."""
        self.controlled_cities.add(city_name)

    def lose_city(self, city_name: str):
        """Lose control of a city."""
        self.controlled_cities.discard(city_name)


@dataclass
class DiceRoll:
    """Represents dice rolls for each ring to determine gold payouts."""

    ring_1_result: int = 0  # Inner ring
    ring_2_result: int = 0  # Middle-Inner ring
    ring_3_result: int = 0  # Middle-Outer ring
    ring_4_result: int = 0  # Outer ring

    @classmethod
    def roll_all_dice(cls) -> "DiceRoll":
        """Roll dice for all rings."""
        return cls(
            ring_1_result=random.randint(1, 6),
            ring_2_result=random.randint(1, 6),
            ring_3_result=random.randint(1, 6),
            ring_4_result=random.randint(1, 6),
        )


@dataclass
class GameState:
    """Main game state container."""

    players: List[Player] = field(default_factory=list)
    cities: Dict[str, CityState] = field(default_factory=dict)
    current_player_index: int = 0
    round_number: int = 1
    game_ended: bool = False
    winner: Optional[str] = None
    last_dice_roll: Optional[DiceRoll] = None

    def get_player(self, player_id: str) -> Optional[Player]:
        """Get player by ID."""
        for player in self.players:
            if player.player_id == player_id:
                return player
        return None

    def get_current_player(self) -> Optional[Player]:
        """Get the current active player."""
        if 0 <= self.current_player_index < len(self.players):
            return self.players[self.current_player_index]
        return None

    def next_player(self):
        """Advance to next player, or next round if all players finished."""
        self.current_player_index = (self.current_player_index + 1) % len(self.players)

        # If we've cycled back to first player, start new round
        if self.current_player_index == 0:
            self.advance_round()

    def advance_round(self):
        """Advance to next round and handle end-of-round processing."""
        self.round_number += 1

        # Reset all players' actions
        for player in self.players:
            player.actions_remaining = 4

        # Roll dice and distribute gold
        self.process_dice_payouts()

        # Check victory conditions
        self.check_victory_conditions()

        # End game after 30 rounds if no winner
        if self.round_number > 30:
            self.determine_winner_by_points()

    def process_dice_payouts(self):
        """Roll dice and distribute gold based on results."""
        self.last_dice_roll = DiceRoll.roll_all_dice()

        # Process payouts for each ring (this would need city configuration)
        # Implementation depends on how cities are mapped to dice faces
        pass

    def check_victory_conditions(self):
        """Check if anyone has won the game."""
        for player in self.players:
            if self.check_delhi_victory(player):
                self.game_ended = True
                self.winner = player.player_id
                return

    def check_delhi_victory(self, player: Player) -> bool:
        """Check if player meets Delhi victory conditions."""
        # Must control Delhi
        if "Delhi" not in player.controlled_cities:
            return False

        # Must control 4 out of 6 inner ring cities (Ring 4 - closest to Delhi)
        # Import here to avoid circular imports
        from board_config import get_cities_by_ring

        inner_ring_cities = set(get_cities_by_ring(4))  # Ring 4 is now the inner ring
        controlled_inner = len(player.controlled_cities.intersection(inner_ring_cities))

        return controlled_inner >= 4

    def determine_winner_by_points(self):
        """Determine winner by gold if game goes to time limit."""
        if not self.players:
            return

        richest_player = max(self.players, key=lambda p: p.treasury)
        self.game_ended = True
        self.winner = richest_player.player_id

    def get_city_by_name(self, city_name: str) -> Optional[CityState]:
        """Get city state by name."""
        return self.cities.get(city_name)


# Game action constants
UNIT_COSTS = {
    UnitType.INFANTRY: 3,
    UnitType.ARCHERS: 3,
    UnitType.CAVALRY: 3,
    UnitType.ARTILLERY: 3,
    UnitType.DUMMY: 1,
}

CITY_CLAIM_COST = 3

RING_PAYOUTS = {"ring_1": 2, "ring_2": 3, "ring_3": 5, "ring_4": 7}


def create_starting_units(player_id: str) -> List[Unit]:
    """Create starting units for a player."""
    units = []
    unit_counter = 0

    # 2 Infantry, 1 Cavalry, 1 Archer, 2 Dummy
    starting_units = [
        (UnitType.INFANTRY, 2),
        (UnitType.CAVALRY, 1),
        (UnitType.ARCHERS, 1),
        (UnitType.DUMMY, 2),
    ]

    for unit_type, count in starting_units:
        for _ in range(count):
            units.append(
                Unit(
                    unit_id=f"{player_id}_unit_{unit_counter}",
                    unit_type=unit_type,
                    owner_id=player_id,
                )
            )
            unit_counter += 1

    return units


def calculate_battle_outcome(
    attacking_units: List[Unit], defending_units: List[Unit], terrain: TerrainType
) -> tuple[List[Unit], List[Unit], str]:
    """
    Calculate battle outcome based on unit powers and terrain.
    Returns (surviving_attackers, surviving_defenders, winner)
    """
    attacker_power = sum(unit.get_combat_power(terrain) for unit in attacking_units)
    defender_power = sum(unit.get_combat_power(terrain) for unit in defending_units)

    if attacker_power > defender_power:
        # Attacker wins
        winner = "attacker"
        surviving_attackers = attacking_units.copy()
        surviving_defenders = []

        # Attacker loses 1 unit if battle was close (within 2 power)
        if abs(attacker_power - defender_power) <= 2 and surviving_attackers:
            surviving_attackers.pop()  # Remove one unit

    elif defender_power > attacker_power:
        # Defender wins
        winner = "defender"
        surviving_attackers = []
        surviving_defenders = defending_units.copy()

        # Defender loses 1 unit if battle was close
        if abs(attacker_power - defender_power) <= 2 and surviving_defenders:
            surviving_defenders.pop()

    else:
        # Tie - defender wins (advantage)
        winner = "defender"
        surviving_attackers = []
        surviving_defenders = defending_units.copy()

    return surviving_attackers, surviving_defenders, winner
