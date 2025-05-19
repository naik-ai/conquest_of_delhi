from typing import Dict, List, Tuple, Optional, Callable
from models.city import City
from models.player import Player


class Auction:
    """Base class for auction mechanisms"""

    def __init__(self, city: City, players: List[Player]):
        self.city = city
        self.players = [
            p for p in players if p.can_afford(city.auction_starting_price())
        ]
        self.starting_price = city.auction_starting_price()
        self.current_price = self.starting_price
        self.winner: Optional[Player] = None
        self.bids: Dict[str, int] = {}  # player_id -> bid amount

    def get_participants(self) -> List[Player]:
        """Get list of players who can participate"""
        return [p for p in self.players if p.can_afford(self.current_price)]

    def place_bid(self, player_id: str, amount: int) -> bool:
        """Place a bid in the auction"""
        if amount <= self.current_price:
            return False

        player = next((p for p in self.players if p.id == player_id), None)
        if not player or not player.can_afford(amount):
            return False

        self.bids[player_id] = amount
        self.current_price = amount
        return True

    def end_auction(self) -> Optional[Player]:
        """End the auction and determine winner"""
        if not self.bids:
            return None

        winning_player_id = max(self.bids.items(), key=lambda x: x[1])[0]
        self.winner = next((p for p in self.players if p.id == winning_player_id), None)

        if self.winner:
            winning_bid = self.bids[winning_player_id]
            self.winner.pay(winning_bid)

        return self.winner


class EnglishAuction(Auction):
    """English auction - open ascending price auction"""

    def __init__(
        self, city: City, players: List[Player], increment_factor: float = 0.1
    ):
        super().__init__(city, players)
        self.min_increment = max(10, int(self.starting_price * increment_factor))
        self.rounds = 0
        self.max_rounds = 10

    def next_round(self) -> Tuple[bool, Dict[str, int]]:
        """Process the next round of bidding"""
        self.rounds += 1
        active_players = self.get_participants()

        # Auction ends if no players can afford or max rounds reached
        if not active_players or self.rounds > self.max_rounds:
            self.end_auction()  # Store the winner in self.winner
            return True, self.bids

        return False, self.bids

    def is_valid_bid(self, amount: int) -> bool:
        """Check if a bid is valid for this auction type"""
        return amount >= self.current_price + self.min_increment


class DutchAuction(Auction):
    """Dutch auction - descending price auction"""

    def __init__(
        self,
        city: City,
        players: List[Player],
        decrement_factor: float = 0.1,
        min_price_factor: float = 0.3,
    ):
        super().__init__(city, players)
        self.current_price = city.purchase_price()  # Start high
        self.decrement = int(self.current_price * decrement_factor)
        self.min_price = int(city.purchase_price() * min_price_factor)
        self.rounds = 0
        self.max_rounds = (
            int((self.current_price - self.min_price) / self.decrement) + 1
        )

    def next_round(self) -> Tuple[bool, int]:
        """Process the next round of price reduction"""
        self.rounds += 1

        # Lower the price
        self.current_price = max(self.min_price, self.current_price - self.decrement)

        # Check if any player accepts the current price
        active_players = self.get_participants()
        if not active_players or self.rounds >= self.max_rounds:
            return True, self.current_price

        return False, self.current_price

    def accept_price(self, player_id: str) -> bool:
        """Player accepts the current price"""
        player = next((p for p in self.players if p.id == player_id), None)
        if not player or not player.can_afford(self.current_price):
            return False

        self.bids[player_id] = self.current_price
        self.winner = player
        player.pay(self.current_price)
        return True


class BlindAuction(Auction):
    """Sealed-bid auction where all bids are private"""

    def __init__(self, city: City, players: List[Player], is_first_price: bool = True):
        super().__init__(city, players)
        self.is_first_price = is_first_price  # First price vs second price
        self.is_open = True

    def place_bid(self, player_id: str, amount: int) -> bool:
        """Place a sealed bid"""
        if not self.is_open:
            return False

        player = next((p for p in self.players if p.id == player_id), None)
        if not player or not player.can_afford(amount) or amount < self.starting_price:
            return False

        self.bids[player_id] = amount
        return True

    def close_bidding(self) -> Optional[Player]:
        """Close the bidding and determine winner"""
        self.is_open = False

        if not self.bids:
            return None

        # Sort bids by amount (descending)
        sorted_bids = sorted(self.bids.items(), key=lambda x: x[1], reverse=True)

        if not sorted_bids:
            return None

        winning_player_id = sorted_bids[0][0]
        self.winner = next((p for p in self.players if p.id == winning_player_id), None)

        if self.winner:
            if self.is_first_price:
                # First-price: pay your own bid
                winning_amount = sorted_bids[0][1]
            else:
                # Second-price: pay the second-highest bid
                winning_amount = (
                    sorted_bids[1][1] if len(sorted_bids) > 1 else self.starting_price
                )

            self.winner.pay(winning_amount)

        return self.winner


def run_ai_auction(
    auction_type: str,
    city: City,
    players: List[Player],
    ai_bid_strategy: Callable[[Player, City, int], int],
) -> Tuple[Optional[Player], int]:
    """Run an AI-simulated auction with automated bidding"""
    if auction_type == "english":
        auction = EnglishAuction(city, players)

        # Run rounds until auction ends
        is_ended = False
        while not is_ended:
            for player in auction.get_participants():
                bid_amount = ai_bid_strategy(player, city, auction.current_price)
                if bid_amount > auction.current_price:
                    auction.place_bid(player.id, bid_amount)

            is_ended, _ = auction.next_round()

        final_price = auction.current_price

    elif auction_type == "dutch":
        auction = DutchAuction(city, players)

        # Run rounds until auction ends or someone accepts
        is_ended = False
        while not is_ended:
            is_ended, current_price = auction.next_round()

            # Check if any AI wants to accept this price
            for player in auction.get_participants():
                max_bid = ai_bid_strategy(
                    player, city, 0
                )  # 0 means get max willingness
                if max_bid >= current_price:
                    auction.accept_price(player.id)
                    is_ended = True
                    break

        final_price = auction.current_price

    elif auction_type == "blind":
        auction = BlindAuction(city, players)

        # Each AI places a single bid
        for player in players:
            if player.can_afford(auction.starting_price):
                bid_amount = ai_bid_strategy(
                    player, city, 0
                )  # 0 means get max willingness
                auction.place_bid(player.id, bid_amount)

        auction.close_bidding()
        final_price = auction.current_price

    else:
        raise ValueError(f"Unknown auction type: {auction_type}")

    return auction.winner, final_price
