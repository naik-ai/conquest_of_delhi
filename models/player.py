from pydantic import BaseModel
from typing import List, Dict
import random


class Player(BaseModel):
    """Represents a player in the game"""

    id: str
    name: str
    money: int = 1500  # Starting money
    position: int = 0  # Starting position on the board
    owned_cities: List[str] = []  # List of city names owned by player

    def can_afford(self, amount: int) -> bool:
        """Check if player can afford a given amount"""
        return self.money >= amount

    def pay(self, amount: int) -> bool:
        """Deduct money from player if they can afford it"""
        if not self.can_afford(amount):
            return False
        self.money -= amount
        return True

    def receive(self, amount: int) -> None:
        """Add money to player's balance"""
        self.money += amount

    def move(self, steps: int, board_size: int) -> int:
        """Move player a certain number of steps around the board"""
        old_position = self.position
        self.position = (self.position + steps) % board_size

        # Check if player passed the starting point
        if self.position < old_position:
            # Player completed a full circuit
            return True
        return False

    def move_to(self, position: int, board_size: int) -> bool:
        """Move player to a specific position on the board"""
        old_position = self.position
        self.position = position % board_size

        # Check if player passed the starting point
        if self.position < old_position and old_position - self.position != 0:
            # Player completed a full circuit
            return True
        return False

    def net_worth(self, city_values: Dict[str, int]) -> int:
        """Calculate player's net worth including money and property values"""
        property_value = sum(city_values.get(city, 0) for city in self.owned_cities)
        return self.money + property_value

    def roll_dice(self, num_dice: int = 2, sides: int = 6) -> List[int]:
        """Roll dice and return the results"""
        return [random.randint(1, sides) for _ in range(num_dice)]

    def add_city(self, city_name: str) -> None:
        """Add a city to player's owned cities"""
        if city_name not in self.owned_cities:
            self.owned_cities.append(city_name)

    def remove_city(self, city_name: str) -> bool:
        """Remove a city from player's owned cities"""
        if city_name in self.owned_cities:
            self.owned_cities.remove(city_name)
            return True
        return False

    @staticmethod
    def from_dict(data: Dict) -> "Player":
        """Create a Player object from a dictionary"""
        return Player(
            id=data["id"],
            name=data["name"],
            money=data.get("money", 1500),
            position=data.get("position", 0),
            owned_cities=data.get("owned_cities", []),
        )
