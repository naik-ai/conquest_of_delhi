from pydantic import BaseModel
from typing import List, Dict, Tuple, Optional


class City(BaseModel):
    """Represents a city on the game board"""

    name: str
    value: int
    position: Tuple[float, float]
    owner: Optional[str] = None
    development_level: int = 0
    max_development: int = 3
    rent_multipliers: List[float] = [1.0, 1.5, 2.0, 3.0]  # Base, Level 1, 2, 3

    def base_rent(self) -> int:
        """Calculate the base rent of this city"""
        return int(self.value * 0.1)  # 10% of value as base rent

    def current_rent(self) -> int:
        """Calculate the current rent based on development level"""
        return int(self.base_rent() * self.rent_multipliers[self.development_level])

    def purchase_price(self) -> int:
        """Calculate the purchase price of the city"""
        return self.value * 10  # Value * 10 for purchase price

    def development_cost(self) -> int:
        """Calculate the cost to develop this city to the next level"""
        if self.development_level >= self.max_development:
            return 0  # Already at max development
        return int(self.value * (0.5 + 0.5 * (self.development_level + 1)))

    def can_develop(self) -> bool:
        """Check if the city can be further developed"""
        return self.owner is not None and self.development_level < self.max_development

    def develop(self) -> bool:
        """Develop the city to the next level if possible"""
        if not self.can_develop():
            return False
        self.development_level += 1
        return True

    def auction_starting_price(self) -> int:
        """Calculate the starting price for an auction"""
        return int(self.purchase_price() * 0.5)  # 50% of purchase price

    def estimated_value(self) -> int:
        """Estimate the total value of the city including developments"""
        dev_value = sum(
            [self.development_cost() for _ in range(self.development_level)]
        )
        return self.purchase_price() + dev_value

    @staticmethod
    def from_dict(data: Dict) -> "City":
        """Create a City object from a dictionary"""
        return City(
            name=data["name"],
            value=data["value"],
            position=data["position"],
            owner=data.get("owner"),
            development_level=data.get("development_level", 0),
        )
