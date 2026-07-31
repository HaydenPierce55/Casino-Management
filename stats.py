class Player:
    def __init__(self, balance):
        self.balance = float(balance)

        self.stats = {
            'total_wagered': 0.0,       # The cumulative sum of money bet from player balance
            'total_payout': 0.0,        # The cumulative sum of all winnings returned to the player
            'total_net_profit': 0.0,    # Total payouts minus total wagers
            'total_rounds_played': 0,   # Total number of Keno rounds completed by the player
            'total_player_wins': 0,     # Count of rounds where the payout was greater than the wager
            'total_casino_wins': 0,     # Count of rounds where the wager was greater than or equal to the payout
            'peak_balance': balance,    # Tracks the highest player balance amount
            'ruin_point': False         # Flags if the player went bankrupt
        }

        # Chronological stats log for each round played
        self.history = []

    def record_game(self, round_wager, round_payout, outcome=None):
        round_wager = float(round_wager)
        round_payout = float(round_payout)

        round_net_profit = round_payout - round_wager
        self.balance += round_net_profit

        if self.balance <= 0:
            self.stats["ruin_point"] = True

        if self.balance > self.stats["peak_balance"]:
            self.stats["peak_balance"] = self.balance

        if outcome is None:
            if round_payout > round_wager:
                outcome = "Win"
            else:
                outcome = "Loss"

        if outcome in ("Win", "Pull Out"):
            self.stats["total_player_wins"] += 1
        else:
            self.stats["total_casino_wins"] += 1

        self.stats["total_rounds_played"] += 1
        self.stats["total_wagered"] += round_wager
        self.stats["total_payout"] += round_payout
        self.stats["total_net_profit"] += round_net_profit

        round_snapshot = {
            'round_number': self.stats['total_rounds_played'],
            'round_wager': round_wager,
            'round_payout': round_payout,
            'round_net_profit': round_net_profit,
            'round_end_balance': self.balance,
            'round_outcome': outcome
        }
        self.history.append(round_snapshot)