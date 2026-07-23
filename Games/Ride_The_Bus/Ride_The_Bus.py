import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import random
import os
import sqlite3



#____________________________________________________________________________________________________
# SECTION 1: ASSET MANAGEMENT & PATHS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CARD_DIR = os.path.join(BASE_DIR, "assets", "cards")





#____________________________________________________________________________________________________
# SECTION 2: Ride The Bus Class Definition

class RideTheBus:
    def __init__(self, starting_balance, parent=None):
        self.parent = parent
        self.casino = None

        # Player Data
        self.balance = starting_balance
        self.current_bet = 0

        # Game State
        self.round = 1
        self.multiplier = 1
        self.deck = []
        self.current_card = None
        self.next_card = None

        # Session Stats
        self.starting_balance = starting_balance
        self.rounds_played = 0
        self.rounds_attempted = 0
        self.total_wagered = 0
        self.total_payout = 0
        self.peak_balance = starting_balance
        self.wins = 0
        self.losses = 0
        self.pull_outs = 0
        self.round_history = []
        

        # Card Data
        self.suits = ["S", "H", "D", "C"]
        self.ranks = [
            "A", "2", "3", "4", "5", "6",
            "7", "8", "9", "10",
            "J", "Q", "K"
        ]



    # Build and Shuffle Deck
    def build_deck(self):
        self.deck = []

        for suit in self.suits:
            for value in range(1, 14):

                if value == 1:
                    rank = "A"
                elif value == 11:
                    rank = "J"
                elif value == 12:
                    rank = "Q"
                elif value == 13:
                    rank = "K"
                else:
                    rank = str(value)

                self.deck.append({
                    "rank": rank,
                    "value": value,
                    "suit": suit
                })

        random.shuffle(self.deck)



    def draw_card(self):
        return self.deck.pop()
    


    def load_card_image(self, card):

        rank = card["rank"]

        # Your deck uses "10", but the filenames use "T"
        if rank == "10":
            rank = "T"

        filename = f"{rank}{card['suit']}.png"

        path = os.path.join(CARD_DIR, filename)

        image = Image.open(path)
        image = image.resize((110, 160), Image.LANCZOS)

        return ImageTk.PhotoImage(image)
    


    def show_cards(self, *cards):

        labels = [self.card1, self.card2, self.card3]

        for label in labels:
            label.configure(image="")
            label.image = None

        for label, card in zip(labels, cards):

            photo = self.load_card_image(card)

            label.configure(image=photo)
            label.image = photo



    # Create GUI
    def create_gui(self):

        ttk.Label(
            self.root,
            text="RIDE THE BUS",
            font=("Arial", 24, "bold")
        ).pack(pady=(20, 10))

        # Tk Variables
        self.balance_var = tk.StringVar(value=f"Balance: ${self.balance}")
        self.bet_var = tk.StringVar()
        self.status_var = tk.StringVar(
            value="Enter a bet and click Start Round."
        )
        self.round_var = tk.StringVar(value="Round 1 of 4")
        self.multiplier_var = tk.StringVar(value="Multiplier: x1")

        # Top Info
        top_frame = ttk.Frame(self.root, padding=10)
        top_frame.pack(fill="x")

        ttk.Label(
            top_frame,
            textvariable=self.balance_var,
            font=("Arial", 14, "bold")
        ).pack()

        ttk.Label(
            top_frame,
            textvariable=self.round_var,
            font=("Arial", 13)
        ).pack(pady=(5, 0))

        ttk.Label(
            top_frame,
            textvariable=self.multiplier_var,
            font=("Arial", 13)
        ).pack()

        # Card Display
        card_frame = ttk.Frame(self.root)
        card_frame.pack(pady=15)

        self.card1 = ttk.Label(card_frame)
        self.card2 = ttk.Label(card_frame)
        self.card3 = ttk.Label(card_frame)

        self.card1.grid(row=0, column=0, padx=15)
        self.card2.grid(row=0, column=1, padx=15)
        self.card3.grid(row=0, column=2, padx=15)

        # Status
        ttk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Arial", 12)
        ).pack(pady=10)

        # Betting
        bet_frame = ttk.Frame(self.root)
        bet_frame.pack(pady=10)

        ttk.Label(
            bet_frame,
            text="Bet:"
        ).grid(row=0, column=0, padx=5)

        self.bet_entry = ttk.Entry(
            bet_frame,
            textvariable=self.bet_var,
            width=10
        )
        self.bet_entry.grid(row=0, column=1)

        self.start_button = ttk.Button(
            bet_frame,
            text="Start Round",
            command=self.start_round
        )
        self.start_button.grid(row=0, column=2, padx=10)

        # Guess Buttons
        self.button_frame = ttk.Frame(self.root)
        self.button_frame.pack(pady=20)

        self.button1 = ttk.Button(
            self.button_frame,
            text="",
            width=15
        )

        self.button2 = ttk.Button(
            self.button_frame,
            text="",
            width=15
        )

        self.button3 = ttk.Button(
            self.button_frame,
            text="",
            width=15
        )

        self.button1.grid(row=0, column=0, padx=5)
        self.button2.grid(row=0, column=1, padx=5)
        self.button3.grid(row=0, column=2, padx=5)

        self.button1.grid_remove()
        self.button2.grid_remove()
        self.button3.grid_remove()
        
        # Return to Hub button
        self.return_button = ttk.Button(self.root, text="Return to Hub", command=lambda: self.on_close())
        self.return_button.pack(side="bottom", pady=25)



    # Start New Round
    def start_round(self):

        # Validate bet
        try:
            self.current_bet = int(self.bet_var.get())

            if self.current_bet <= 0:
                raise ValueError

            if self.current_bet > self.balance:
                messagebox.showerror(
                    "Invalid Bet",
                    "You don't have enough money."
                )
                return

        except ValueError:
            messagebox.showerror(
                "Invalid Bet",
                "Enter a valid bet."
            )
            return
        
        self.total_wagered += self.current_bet

        # Reset game
        self.round = 1
        self.multiplier = 1

        self.round_var.set("Round 1 of 4")
        self.multiplier_var.set("Multiplier: x1")

        self.build_deck()

        self.current_card = self.draw_card()

        self.show_cards(self.current_card)

        self.status_var.set(
            "Guess whether the next card is RED or BLACK."
        )

        self.show_red_black_buttons()



    # Round 1 Buttons
    def show_red_black_buttons(self):

        self.button1.config(
            text="RED",
            command=lambda: self.check_red_black("red")
        )

        self.button2.config(
            text="BLACK",
            command=lambda: self.check_red_black("black")
        )

        self.button3.grid_remove()

        self.button1.grid()
        self.button2.grid()



    # Round 1 Logic
    def check_red_black(self, guess):
        
        self.rounds_attempted += 1
        
        self.next_card = self.draw_card()

        self.show_cards(
            self.current_card,
            self.next_card
        )

        if self.next_card["suit"] in ["H", "D"]:
            actual = "red"
        else:
            actual = "black"

        if guess == actual:
            
            self.wins += 1

            self.current_card = self.next_card

            self.multiplier = 4

            self.round = 2

            self.round_var.set("Round 2 of 4")

            self.multiplier_var.set("Multiplier: x4")

            self.status_var.set(
                "Correct! Guess HIGHER or LOWER."
            )

            self.show_higher_lower_buttons()

        else:

            self.lose_round()



    # Round 2 Buttons
    def show_higher_lower_buttons(self):

        self.button1.config(
            text="HIGHER",
            command=lambda: self.check_higher_lower("higher")
        )

        self.button2.config(
            text="LOWER",
            command=lambda: self.check_higher_lower("lower")
        )

        self.button3.config(
            text="PULL OUT",
            command=self.pull_out
        )

        self.button1.grid()
        self.button2.grid()
        self.button3.grid()



    # Round 2 Logic
    def check_higher_lower(self, guess):
        
        self.rounds_attempted += 1
        
        self.next_card = self.draw_card()

        self.show_cards(
            self.current_card,
            self.next_card
        )

        current_value = self.current_card["value"]
        next_value = self.next_card["value"]

        if next_value > current_value:
            actual = "higher"
        elif next_value < current_value:
            actual = "lower"
        else:
            actual = "tie"

        if guess == actual:
            
            self.wins += 1

            self.current_card = self.next_card

            self.multiplier = 8

            self.round = 3

            self.round_var.set("Round 3 of 4")

            self.multiplier_var.set("Multiplier: x8")

            self.status_var.set(
                "Correct! Guess INSIDE or OUTSIDE."
            )

            self.show_inside_outside_buttons()

        else:

            self.lose_round()



    # Round 3 Buttons
    def show_inside_outside_buttons(self):

        self.button1.config(
            text="INSIDE",
            command=lambda: self.check_inside_outside("inside")
        )

        self.button2.config(
            text="OUTSIDE",
            command=lambda: self.check_inside_outside("outside")
        )

        self.button3.config(
            text="PULL OUT",
            command=self.pull_out
        )

        self.button1.grid()
        self.button2.grid()
        self.button3.grid()



    # Round 3 Logic
    def check_inside_outside(self, guess):

        self.rounds_attempted += 1

        self.next_card = self.draw_card()

        value1 = self.current_card["value"]
        value2 = self.next_card["value"]

        low = min(value1, value2)
        high = max(value1, value2)

        third_card = self.draw_card()
        
        self.show_cards(
            self.current_card,
            self.next_card,
            third_card
        )

        third_value = third_card["value"]

        if low < third_value < high:
            actual = "inside"
        else:
            actual = "outside"

        if guess == actual:

            self.wins += 1
            
            self.current_card = third_card

            self.multiplier = 16

            self.round = 4

            self.round_var.set("Round 4 of 4")

            self.multiplier_var.set("Multiplier: x16")


            self.status_var.set(
                "Correct! Guess the suit."
            )

            self.show_suit_buttons()

        else:

            self.lose_round()



    # Round 4 Buttons
    def show_suit_buttons(self):

        self.button1.config(
            text="♠",
            command=lambda: self.check_suit("S")
        )

        self.button2.config(
            text="♥",
            command=lambda: self.check_suit("H")
        )

        self.button3.config(
            text="♦",
            command=lambda: self.check_suit("D")
        )

        self.button1.grid()
        self.button2.grid()
        self.button3.grid()

        if hasattr(self, "button4"):
            self.button4.destroy()

        self.button4 = ttk.Button(
            self.button_frame,
            text="♣",
            width=15,
            command=lambda: self.check_suit("C")
        )

        self.button4.grid(row=0, column=3, padx=5)

        if hasattr(self, "pull_button"):
            self.pull_button.destroy()

        self.pull_button = ttk.Button(
            self.button_frame,
            text="PULL OUT",
            command=self.pull_out
        )

        self.pull_button.grid(row=1, column=0, columnspan=4, pady=10)



    # Round 4 Logic
    def check_suit(self, guess):

        self.rounds_attempted += 1
        
        final_card = self.draw_card()

        self.show_cards(
            self.current_card,
            self.next_card,
            final_card
        )

        if guess == final_card["suit"]:
            
            self.wins += 1

            self.win_round()

        else:

            self.lose_round()



    # Player Pulls Out
    def pull_out(self):

        winnings = self.current_bet * self.multiplier

        self.balance += winnings

        self.total_payout += winnings
        self.pull_outs += 1
        self.rounds_played += 1

        if self.balance > self.peak_balance:
            self.peak_balance = self.balance
            
        self.balance_var.set(f"Balance: ${self.balance}")

        self.print_round_data(
            outcome="Pull Out",
            payout=winnings
        )

        self.status_var.set(f"You pulled out and walked away with ${winnings}!")
        self.reset_game()



    # Player Wins All Four Rounds
    def win_round(self):

        winnings = self.current_bet * 32

        self.balance += winnings

        self.total_payout += winnings
        self.rounds_played += 1

        if self.balance > self.peak_balance:
            self.peak_balance = self.balance

        self.balance_var.set(f"Balance: ${self.balance}")
        
        self.print_round_data(
            outcome="Win",
            payout=winnings
        )

        self.status_var.set(f"Winner! You completed Ride the Bus and won ${winnings}!")
        self.reset_game()



    # Player Loses
    def lose_round(self):

        self.balance -= self.current_bet

        self.losses += 1
        self.rounds_played += 1

        self.balance_var.set(f"Balance: ${self.balance}")
        
        self.print_round_data(
            outcome="Loss",
            payout=0
        )

        self.status_var.set(f"Game Over! You lost ${self.current_bet}.")
        self.reset_game()



    # Reset GUI
    def reset_game(self):

        self.current_bet = 0

        self.bet_var.set("")

        self.round = 1
        self.multiplier = 1

        self.round_var.set("Round 1 of 4")
        self.multiplier_var.set("Multiplier: x1")

        self.show_cards()

        self.status_var.set(
            "Enter a bet and click Start Round."
        )

        self.balance_var.set(
            f"Balance: ${self.balance}"
        )

        self.button1.grid_remove()
        self.button2.grid_remove()
        self.button3.grid_remove()

        if hasattr(self, "button4"):
            self.button4.grid_remove()

        if hasattr(self, "pull_button"):
            self.pull_button.grid_remove()
    


    def print_round_data(self, outcome, payout):

        if outcome == "Loss":
            net = -self.current_bet
        else:
            net = payout

        print("\n" + "=" * 45)
        print(f"RIDE THE BUS - ROUND {self.rounds_played}")
        print("=" * 45)
        print(f"Outcome       : {outcome}")
        print(f"Wager         : ${self.current_bet}")
        print(f"Payout        : ${payout}")
        print(f"Net Profit    : ${net}")
        print(f"End Balance   : ${self.balance}")
        print(f"Multiplier    : x{self.multiplier}")
        print("=" * 45)
        
        self.round_history.append({
            "wager": self.current_bet,
            "payout": payout,
            "net": net,
            "balance": self.balance,
            "outcome": outcome
        })



    # Close Window
    def on_close(self):

        if self.casino:
            self.casino.player_balance = self.balance
            self.casino.update_balance()
            
        net_profit = self.balance - self.starting_balance

        win_rate = 0
        if self.rounds_attempted != 0:
            win_rate = (self.wins / self.rounds_attempted) * 100

        print("\n" + "=" * 50)
        print("RIDE THE BUS - END GAME DATA")
        print("=" * 50)
        print(f"Starting Balance : ${self.starting_balance}")
        print(f"Ending Balance   : ${self.balance}")
        print(f"Peak Balance     : ${self.peak_balance}")
        print(f"Rounds Played    : {self.rounds_played}")
        print(f"Wins             : {self.wins}")
        print(f"Losses           : {self.losses}")
        print(f"Pull Outs        : {self.pull_outs}")
        print(f"Total Wagered    : ${self.total_wagered}")
        print(f"Total Payout     : ${self.total_payout}")
        print(f"Net Profit       : ${net_profit}")
        print(f"Win Rate         : {win_rate:.1f}%")
        print("=" * 50 + "\n")

        self.root.destroy()
   



#____________________________________________________________________________________________________
# SECTION 3: Ride the Bus Game Frame Class Definition

class RideTheBusGameFrame(ttk.Frame):

    target_state = "zoomed"



    def __init__(self, master):
        super().__init__(master)
        
        
        self.master = master

        self.game = RideTheBus(
            starting_balance=master.user_balance,
            parent=master
        )

        # Build Ride The Bus inside this frame
        self.game.root = self
        self.game.create_gui()

        # Redirect the old close method to the frame version
        self.game.on_close = self.close_game



    def save_session_to_database(self):

        # Do not create an empty database session
        if self.game.rounds_played == 0:
            return

        net_profit = (
            self.game.balance -
            self.game.starting_balance
        )

        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO SESSION_STATS (
                    USERNAME,
                    GAME_TYPE,
                    ROUNDS_PLAYED,
                    TOTAL_WAGERED,
                    TOTAL_PAYOUT,
                    NET_PROFIT,
                    PEAK_BALANCE,
                    FINAL_BALANCE
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                self.master.current_user,
                "Ride The Bus",
                self.game.rounds_played,
                self.game.total_wagered,
                self.game.total_payout,
                net_profit,
                self.game.peak_balance,
                self.game.balance
            ))

            session_id = cursor.lastrowid

            for round_data in self.game.round_history:
                cursor.execute("""
                    INSERT INTO RIDETHEBUS_ROUNDS (
                        SESSION_ID,
                        USERNAME,
                        WAGER,
                        PAYOUT,
                        NET_PROFIT,
                        END_BALANCE,
                        OUTCOME
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    session_id,
                    self.master.current_user,
                    round_data["wager"],
                    round_data["payout"],
                    round_data["net"],
                    round_data["balance"],
                    round_data["outcome"]
                ))

            conn.commit()
            conn.close()

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Ride The Bus data could not be saved:\n{error}"
            )



    def print_end_game_data(self):

        net_profit = (
            self.game.balance -
            self.game.starting_balance
        )

        win_rate = 0

        if self.game.rounds_attempted != 0:
            win_rate = (
                self.game.wins /
                self.game.rounds_attempted
            ) * 100

        print("\n" + "=" * 50)
        print("RIDE THE BUS - END GAME DATA")
        print("=" * 50)
        print(
            f"Starting Balance : "
            f"${self.game.starting_balance}"
        )
        print(
            f"Ending Balance   : "
            f"${self.game.balance}"
        )
        print(
            f"Peak Balance     : "
            f"${self.game.peak_balance}"
        )
        print(
            f"Rounds Played    : "
            f"{self.game.rounds_played}"
        )
        print(f"Wins             : {self.game.wins}")
        print(f"Losses           : {self.game.losses}")
        print(
            f"Pull Outs        : "
            f"{self.game.pull_outs}"
        )
        print(
            f"Total Wagered    : "
            f"${self.game.total_wagered}"
        )
        print(
            f"Total Payout     : "
            f"${self.game.total_payout}"
        )
        print(f"Net Profit       : ${net_profit}")
        print(f"Win Rate         : {win_rate:.1f}%")
        print("=" * 50 + "\n")



    def close_game(self):

        # Transfer the updated balance back to main.py
        self.master.user_balance = self.game.balance

        # Update the current runtime balance cache
        if self.master.current_user:
            self.master.session_balances[
                self.master.current_user
            ] = self.game.balance

        # Save and print the session
        self.save_session_to_database()
        self.print_end_game_data()

        # Return to the player hub
        self.master.return_to_hub()


        
def open_game(parent, casino):

    game = RideTheBus(
        starting_balance=casino.player_balance,
        parent=parent
    )

    game.casino = casino

    game.root = tk.Toplevel(parent)
    game.root.title("Ride The Bus")
    game.root.geometry("700x600")
    game.root.protocol("WM_DELETE_WINDOW", game.on_close)
    game.root.transient(parent)
    game.root.grab_set()

    game.create_gui()



def simulate_ride_the_bus_rounds(rounds=100, starting_balance=1000):
    stats = {
        'total_wagered': 0.0, 'total_payout': 0.0, 'total_net_profit': 0.0,
        'total_rounds_played': 0, 'peak_balance': starting_balance
    }
    history = []
    balance = starting_balance
    
    for _ in range(rounds):
        wager = random.choice([5, 10, 20, 50])
        if wager > balance: break
        
        rng = random.random()
        if rng < 0.50: payout = 0
        elif rng < 0.70: payout = 0
        elif rng < 0.85: payout = wager * 4
        elif rng < 0.92: payout = 0
        elif rng < 0.96: payout = wager * 8
        elif rng < 0.99: payout = 0
        else: payout = wager * 32
        
        net = payout - wager
        balance += net
        
        if balance > stats['peak_balance']:
            stats['peak_balance'] = balance
            
        stats['total_rounds_played'] += 1
        stats['total_wagered'] += wager
        stats['total_payout'] += payout
        stats['total_net_profit'] += net
        
        history.append({
            'round_wager': wager, 'round_payout': payout,
            'round_net_profit': net, 'round_end_balance': balance,
            'round_outcome': "Win" if payout > wager else "Loss"
        })
        
    return stats, history