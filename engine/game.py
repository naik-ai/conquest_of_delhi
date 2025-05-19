from typing import List, Dict, Optional, Tuple, Any, Callable
import random
import json
from models.city import City
from models.player import Player
from engine.auction import EnglishAuction, DutchAuction, BlindAuction, run_ai_auction
from utils.old_map_generator import generate_game_board
import os
from pathlib import Path


class GameEngine:
    """Main game simulation engine"""

    def __init__(self, config: Dict = None):
        """Initialize the game engine with configuration"""
        self.config = config or self._default_config()
        self.players: List[Player] = []
        self.cities: Dict[str, City] = {}
        self.board_size = 0
        self.current_player_index = 0
        self.current_turn = 0
        self.max_turns = self.config.get("max_turns", 100)
        self.events: List[Dict[str, Any]] = []
        self.game_over = False
        self.board_data = None

        # Generate board if config says so
        if self.config.get("generate_board", True):
            self._generate_board()

    def _default_config(self) -> Dict:
        """Get default game configuration"""
        return {
            "starting_money": 1500,
            "salary": 200,  # Money for passing start
            "max_turns": 100,
            "dice_count": 2,
            "dice_sides": 6,
            "max_players": 6,
            "min_players": 2,
            "generate_board": True,
            "board_theme": "indian",
            "auction_types": ["english", "dutch", "blind_first", "blind_second"],
            "trading_enabled": True,
            "ai_enabled": True,
        }

    def _generate_board(self) -> None:
        """Generate the game board and city data"""
        # Create directories if they don't exist
        Path("static").mkdir(exist_ok=True)

        # Generate the board
        theme = self.config.get("board_theme", "indian")
        self.board_data = generate_game_board(f"static/game_board_{theme}.svg", theme)

        # Initialize city objects from the board data
        for name, data in self.board_data["cities"].items():
            self.cities[name] = City(
                name=name, value=data["value"], position=data["position"]
            )

        # Set board size based on number of cities
        self.board_size = len(self.cities)

    def add_player(self, name: str, player_id: str = None) -> Player:
        """Add a player to the game"""
        if len(self.players) >= self.config.get("max_players", 6):
            raise ValueError("Maximum number of players reached")

        if not player_id:
            player_id = f"player_{len(self.players) + 1}"

        player = Player(
            id=player_id, name=name, money=self.config.get("starting_money", 1500)
        )

        self.players.append(player)
        return player

    def add_ai_player(self, name: str = None) -> Player:
        """Add an AI player to the game"""
        if not name:
            name = f"AI Player {len(self.players) + 1}"

        return self.add_player(name, f"ai_{len(self.players) + 1}")

    def start_game(self) -> bool:
        """Start the game if minimum number of players reached"""
        min_players = self.config.get("min_players", 2)
        if len(self.players) < min_players:
            return False

        # Shuffle player order
        random.shuffle(self.players)

        # Set up game state
        self.current_player_index = 0
        self.current_turn = 0
        self.game_over = False

        # Log game start event
        self._add_event(
            "game_start",
            {"players": [p.name for p in self.players], "num_cities": len(self.cities)},
        )

        return True

    def get_current_player(self) -> Player:
        """Get the player whose turn it is"""
        return self.players[self.current_player_index]

    def roll_dice(self) -> List[int]:
        """Roll dice for the current player's move"""
        player = self.get_current_player()
        dice_count = self.config.get("dice_count", 2)
        dice_sides = self.config.get("dice_sides", 6)

        dice_values = player.roll_dice(dice_count, dice_sides)

        self._add_event(
            "dice_roll",
            {"player": player.name, "dice": dice_values, "sum": sum(dice_values)},
        )

        return dice_values

    def move_current_player(self, steps: int) -> Dict[str, Any]:
        """Move the current player a number of steps"""
        player = self.get_current_player()
        old_position = player.position

        # Check if player passes start
        passed_start = player.move(steps, self.board_size)

        # Pay salary if player passes start
        if passed_start:
            salary = self.config.get("salary", 200)
            player.receive(salary)
            self._add_event(
                "passed_start",
                {"player": player.name, "salary": salary, "new_balance": player.money},
            )

        new_position = player.position

        # Get the city where the player landed
        city_name = self._get_city_at_position(new_position)

        self._add_event(
            "player_move",
            {
                "player": player.name,
                "from_position": old_position,
                "to_position": new_position,
                "steps": steps,
                "city": city_name,
            },
        )

        # Return information about the landing spot
        return {
            "player": player.name,
            "new_position": new_position,
            "city": city_name,
            "passed_start": passed_start,
        }

    def _get_city_at_position(self, position: int) -> Optional[str]:
        """Get the city name at a given board position"""
        city_names = list(self.cities.keys())
        if position < len(city_names):
            return city_names[position]
        return None

    def get_city_owner(self, city_name: str) -> Optional[Player]:
        """Get the owner of a city"""
        for player in self.players:
            if city_name in player.owned_cities:
                return player
        return None

    def buy_city(self, city_name: str, player: Player = None) -> bool:
        """Player attempts to buy a city"""
        if not player:
            player = self.get_current_player()

        if city_name not in self.cities:
            return False

        city = self.cities[city_name]

        # Check if city already has an owner
        owner = self.get_city_owner(city_name)
        if owner:
            return False

        # Check if player can afford it
        price = city.purchase_price()
        if not player.can_afford(price):
            return False

        # Buy the city
        player.pay(price)
        player.add_city(city_name)
        city.owner = player.id

        self._add_event(
            "city_purchase",
            {
                "player": player.name,
                "city": city_name,
                "price": price,
                "new_balance": player.money,
            },
        )

        return True

    def pay_rent(self, city_name: str, player: Player = None) -> bool:
        """Player pays rent for landing on a city"""
        if not player:
            player = self.get_current_player()

        if city_name not in self.cities:
            return False

        city = self.cities[city_name]

        # Get city owner
        owner = self.get_city_owner(city_name)

        # No owner or player is the owner
        if not owner or owner.id == player.id:
            return False

        # Calculate and pay rent
        rent = city.current_rent()
        if not player.can_afford(rent):
            # Player cannot afford - bankruptcy rules could be applied here
            remaining = player.money
            player.pay(remaining)
            owner.receive(remaining)

            self._add_event(
                "bankruptcy",
                {
                    "player": player.name,
                    "creditor": owner.name,
                    "debt": rent,
                    "paid": remaining,
                },
            )

            # Transfer all properties to the creditor
            for city_name in player.owned_cities[
                :
            ]:  # Make a copy to avoid modification during iteration
                self.cities[city_name].owner = owner.id
                owner.add_city(city_name)
                player.remove_city(city_name)

            # Mark player as bankrupt
            player.money = 0

            return False
        else:
            # Normal rent payment
            player.pay(rent)
            owner.receive(rent)

            self._add_event(
                "rent_payment",
                {
                    "player": player.name,
                    "owner": owner.name,
                    "city": city_name,
                    "rent": rent,
                    "player_balance": player.money,
                    "owner_balance": owner.money,
                },
            )

            return True

    def develop_city(self, city_name: str, player: Player = None) -> bool:
        """Player attempts to develop a city"""
        if not player:
            player = self.get_current_player()

        if city_name not in self.cities:
            return False

        city = self.cities[city_name]

        # Check if player owns this city
        if city.owner != player.id:
            return False

        # Check if city can be developed
        if not city.can_develop():
            return False

        # Check if player can afford development
        cost = city.development_cost()
        if not player.can_afford(cost):
            return False

        # Develop the city
        player.pay(cost)
        city.develop()

        self._add_event(
            "city_development",
            {
                "player": player.name,
                "city": city_name,
                "new_level": city.development_level,
                "cost": cost,
                "new_balance": player.money,
            },
        )

        return True

    def run_auction(self, city_name: str, auction_type: str = None) -> Dict[str, Any]:
        """Run an auction for a city"""
        if city_name not in self.cities:
            return {"success": False, "error": "City not found"}

        city = self.cities[city_name]

        # Check if city already has an owner
        owner = self.get_city_owner(city_name)
        if owner:
            return {"success": False, "error": "City already owned"}

        # Select auction type if not specified
        if not auction_type:
            available_types = self.config.get("auction_types", ["english"])
            auction_type = random.choice(available_types)

        # Run the appropriate auction
        if auction_type == "english":
            auction = EnglishAuction(city, self.players)

            # (In a real implementation, this would interact with players)
            # For simulation, we'll use AI bidding
            if self.config.get("ai_enabled", True):
                winner, final_price = run_ai_auction(
                    "english", city, self.players, self._ai_bid_strategy
                )
            else:
                # Placeholder for manual bidding process
                winner = None
                final_price = city.auction_starting_price()

        elif auction_type == "dutch":
            auction = DutchAuction(city, self.players)

            # For simulation
            if self.config.get("ai_enabled", True):
                winner, final_price = run_ai_auction(
                    "dutch", city, self.players, self._ai_bid_strategy
                )
            else:
                winner = None
                final_price = city.auction_starting_price()

        elif auction_type.startswith("blind"):
            is_first_price = "first" in auction_type
            auction = BlindAuction(city, self.players, is_first_price)

            # For simulation
            if self.config.get("ai_enabled", True):
                winner, final_price = run_ai_auction(
                    "blind", city, self.players, self._ai_bid_strategy
                )
            else:
                winner = None
                final_price = city.auction_starting_price()
        else:
            return {"success": False, "error": f"Unknown auction type: {auction_type}"}

        # Process results
        if winner:
            city.owner = winner.id
            winner.add_city(city_name)

            self._add_event(
                "auction_completed",
                {
                    "city": city_name,
                    "winner": winner.name,
                    "price": final_price,
                    "auction_type": auction_type,
                },
            )

            return {
                "success": True,
                "winner": winner.name,
                "price": final_price,
                "auction_type": auction_type,
            }
        else:
            self._add_event(
                "auction_failed",
                {
                    "city": city_name,
                    "auction_type": auction_type,
                    "starting_price": city.auction_starting_price(),
                },
            )

            return {
                "success": False,
                "error": "No winner in auction",
                "auction_type": auction_type,
            }

    def trade_proposal(
        self,
        from_player: Player,
        to_player: Player,
        offer_cities: List[str],
        request_cities: List[str],
        offer_money: int = 0,
        request_money: int = 0,
    ) -> Dict[str, Any]:
        """Process a trade proposal between players"""
        # Validate the trade
        if from_player.id == to_player.id:
            return {"success": False, "error": "Cannot trade with yourself"}

        # Check if all offered cities belong to the from_player
        for city in offer_cities:
            if city not in from_player.owned_cities:
                return {
                    "success": False,
                    "error": f"{from_player.name} doesn't own {city}",
                }

        # Check if all requested cities belong to the to_player
        for city in request_cities:
            if city not in to_player.owned_cities:
                return {
                    "success": False,
                    "error": f"{to_player.name} doesn't own {city}",
                }

        # Check if players can afford the money part of the trade
        if not from_player.can_afford(offer_money):
            return {
                "success": False,
                "error": f"{from_player.name} cannot afford to pay {offer_money}",
            }

        if not to_player.can_afford(request_money):
            return {
                "success": False,
                "error": f"{to_player.name} cannot afford to pay {request_money}",
            }

        # For simulation, auto-accept if it seems like a fair trade
        # In real implementation, this would wait for player decision
        accepted = self._ai_evaluate_trade(
            from_player,
            to_player,
            offer_cities,
            request_cities,
            offer_money,
            request_money,
        )

        if accepted:
            # Execute the trade
            # 1. Transfer cities
            for city in offer_cities:
                self.cities[city].owner = to_player.id
                from_player.remove_city(city)
                to_player.add_city(city)

            for city in request_cities:
                self.cities[city].owner = from_player.id
                to_player.remove_city(city)
                from_player.add_city(city)

            # 2. Transfer money
            if offer_money > 0:
                from_player.pay(offer_money)
                to_player.receive(offer_money)

            if request_money > 0:
                to_player.pay(request_money)
                from_player.receive(request_money)

            self._add_event(
                "trade_accepted",
                {
                    "from_player": from_player.name,
                    "to_player": to_player.name,
                    "offer_cities": offer_cities,
                    "request_cities": request_cities,
                    "offer_money": offer_money,
                    "request_money": request_money,
                },
            )

            return {"success": True, "accepted": True}
        else:
            self._add_event(
                "trade_rejected",
                {
                    "from_player": from_player.name,
                    "to_player": to_player.name,
                    "offer_cities": offer_cities,
                    "request_cities": request_cities,
                    "offer_money": offer_money,
                    "request_money": request_money,
                },
            )

            return {"success": True, "accepted": False}

    def next_turn(self) -> bool:
        """Advance to the next player's turn"""
        # Check if game is over
        if self.game_over:
            return False

        # Move to the next player
        self.current_player_index = (self.current_player_index + 1) % len(self.players)

        # If we've gone through all players, increment the turn counter
        if self.current_player_index == 0:
            self.current_turn += 1

            # Check if we've reached the max turns
            if self.current_turn >= self.max_turns:
                self.end_game()
                return False

        return True

    def end_game(self) -> Dict[str, Any]:
        """End the game and determine the winner"""
        self.game_over = True

        # Calculate final net worth for each player
        city_values = {
            name: city.estimated_value() for name, city in self.cities.items()
        }
        player_worth = [
            (player, player.net_worth(city_values)) for player in self.players
        ]

        # Sort by net worth (descending)
        player_worth.sort(key=lambda x: x[1], reverse=True)

        winner, winning_worth = player_worth[0]

        self._add_event(
            "game_end",
            {
                "winner": winner.name,
                "net_worth": winning_worth,
                "rankings": [(p.name, w) for p, w in player_worth],
            },
        )

        return {
            "winner": winner.name,
            "net_worth": winning_worth,
            "rankings": [(p.name, w) for p, w in player_worth],
            "total_turns": self.current_turn,
        }

    def _add_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Add an event to the game log"""
        event = {
            "type": event_type,
            "turn": self.current_turn,
            "timestamp": random.randint(
                1000000000, 9999999999
            ),  # Placeholder for real timestamp
            "data": data,
        }
        self.events.append(event)

    def get_game_state(self) -> Dict[str, Any]:
        """Get the complete game state"""
        return {
            "current_turn": self.current_turn,
            "current_player": (
                self.players[self.current_player_index].name if self.players else None
            ),
            "players": [p.dict() for p in self.players],
            "cities": {name: city.dict() for name, city in self.cities.items()},
            "game_over": self.game_over,
            "events": self.events[-10:],  # Last 10 events
            "config": self.config,
        }

    def save_game(self, filename: str) -> bool:
        """Save the game state to a file"""
        try:
            with open(filename, "w") as f:
                json.dump(self.get_game_state(), f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving game: {e}")
            return False

    @staticmethod
    def load_game(filename: str) -> "GameEngine":
        """Load a game from a saved file"""
        try:
            with open(filename, "r") as f:
                state = json.load(f)

            game = GameEngine(state.get("config", {}))

            # Load players
            for player_data in state.get("players", []):
                player = Player.from_dict(player_data)
                game.players.append(player)

            # Load cities
            for name, city_data in state.get("cities", {}).items():
                game.cities[name] = City.from_dict(city_data)

            # Load game state
            game.current_turn = state.get("current_turn", 0)
            game.current_player_index = 0
            for i, player in enumerate(game.players):
                if player.name == state.get("current_player"):
                    game.current_player_index = i
                    break

            game.game_over = state.get("game_over", False)
            game.events = state.get("events", [])

            return game
        except Exception as e:
            print(f"Error loading game: {e}")
            return None

    def _ai_bid_strategy(self, player: Player, city: City, current_price: int) -> int:
        """Simple AI bidding strategy"""
        # Base value estimate
        base_value = city.purchase_price()

        # Adjust based on player's finances
        max_affordable = player.money * 0.7  # Don't spend more than 70% of money

        # Random factor for some unpredictability
        factor = random.uniform(0.9, 1.2)

        # Calculate bid
        if current_price == 0:  # Asking for maximum willingness to pay
            return min(int(base_value * factor), int(max_affordable))
        else:
            return min(int(current_price * 1.1), int(max_affordable))  # 10% increase

    def _ai_evaluate_trade(
        self,
        from_player: Player,
        to_player: Player,
        offer_cities: List[str],
        request_cities: List[str],
        offer_money: int,
        request_money: int,
    ) -> bool:
        """Simple AI trade evaluation"""
        # Calculate value of offered cities
        offer_value = sum(self.cities[city].estimated_value() for city in offer_cities)
        offer_value += offer_money

        # Calculate value of requested cities
        request_value = sum(
            self.cities[city].estimated_value() for city in request_cities
        )
        request_value += request_money

        # Check if the deal seems fair (with some random variance)
        ratio = offer_value / request_value if request_value > 0 else float("inf")
        fair_range = (0.8, 1.2)  # Consider 20% variance as fair

        # Incorporate random acceptance based on how close to fair the deal is
        if fair_range[0] <= ratio <= fair_range[1]:
            return True
        elif 0.6 <= ratio < fair_range[0] or fair_range[1] < ratio <= 1.4:
            # Less fair deals have a smaller chance of acceptance
            return random.random() < 0.3
        else:
            # Very unfair deals are rejected
            return False
