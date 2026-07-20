import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import random
import os
import sqlite3

class Player:
    """Shared Player stat tracker"""
    def __init__(self, balance):
        self.balance = balance
        self.stats = {
            'total_wagered': 0.0, 'total_payout': 0.0, 'total_net_profit': 0.0,
            'total_rounds_played': 0, 'total_player_wins': 0, 'total_casino_wins': 0,
            'peak_balance': balance, 'ruin_point': False
        }
        self.history = []

    def record_game(self, round_wager, round_payout):
        round_net_profit = round_payout - round_wager
        self.balance += round_net_profit

        if self.balance <= 0:
            self.stats['ruin_point'] = True
        if self.balance > self.stats['peak_balance']:
            self.stats['peak_balance'] = self.balance

        round_outcome = "Win" if round_payout > round_wager else "Loss"
        if round_outcome == "Win":
            self.stats['total_player_wins'] += 1
        else:
            self.stats['total_casino_wins'] += 1

        self.stats['total_rounds_played'] += 1
        self.stats['total_wagered'] += round_wager
        self.stats['total_payout'] += round_payout
        self.stats['total_net_profit'] += round_net_profit

        self.history.append({
            'round_number': self.stats['total_rounds_played'],
            'round_wager': round_wager,
            'round_payout': round_payout,
            'round_net_profit': round_net_profit,
            'round_end_balance': self.balance,
            'round_outcome': round_outcome
        })


class KlaKlokGameFrame(tk.Frame):
    target_state = 'zoomed'

    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # Initialize player with main app balance
        initial_balance = float(getattr(self.master, 'user_balance', 100))
        self.player = Player(initial_balance)
        self.player_money = tk.StringVar(value=f"${self.player.balance:.2f}")

        self.status_var = tk.StringVar(value="Welcome to (ខ្លាឃ្លោក) Kla-Klok!")
        self.result_var = tk.StringVar(value="")
        self.dice_var = tk.StringVar(value="")
        self.stats_var = tk.StringVar()

        # Game data
        self.symbols = ["Tiger", "Gourd", "Hen", "Fish", "Crab", "Prawn"]
        self.entries = {}
        self.photos = {}

        # Dynamic paths
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.figures_dir = os.path.join(script_dir, "Kla-Klok figures")

        self.create_gui()
        self.update_stats_display()

    def create_gui(self):
        # Title
        ttk.Label(self, text="KLA-KLOK (ខ្លាឃ្លោក)", font=("Arial", 18, "bold")).grid(row=0, column=0, pady=10)

        # Balance
        balance_frame = ttk.Frame(self)
        balance_frame.grid(row=1, column=0, pady=5)
        ttk.Label(balance_frame, text="Balance: ", font=("Arial", 14, "bold")).pack(side="left")
        ttk.Label(balance_frame, textvariable=self.player_money, font=("Arial", 14, "bold")).pack(side="left")

        # Status
        ttk.Label(self, textvariable=self.status_var, font=("Arial", 14)).grid(row=2, column=0, pady=5)

        # Game Board
        board_frame = ttk.Frame(self)
        board_frame.grid(row=3, column=0, pady=15)

        layout = [
            ["Tiger", "Gourd", "Hen"],
            ["Prawn", "Crab", "Fish"]
        ]

        for row_idx in range(2):
            for col_idx in range(3):
                symbol = layout[row_idx][col_idx]
                cell = ttk.Frame(board_frame, padding=10)
                cell.grid(row=row_idx, column=col_idx, padx=15, pady=10)

                # Load image
                try:
                    img_path = os.path.join(self.figures_dir, 
                        f"{symbol}.png" if symbol in ["Fish", "Crab", "Prawn"] 
                        else f"Kla({symbol}).png" if symbol == "Tiger" 
                        else f"Klok({symbol}).png" if symbol == "Gourd" 
                        else f"Moarn({symbol}).png")
                    
                    pil_img = Image.open(img_path)
                    pil_img = pil_img.resize((120, 120))
                    photo = ImageTk.PhotoImage(pil_img)
                    self.photos[symbol] = photo

                    tk.Label(cell, image=photo).pack()
                except Exception as e:
                    print(f"Could not load image for {symbol}: {e}")
                    tk.Label(cell, text=symbol, font=("Arial", 12)).pack()

                # Bet entry
                entry = ttk.Entry(cell, width=12, justify="center", font=("Arial", 12))
                entry.insert(0, "0")
                entry.pack(pady=5)
                self.entries[symbol] = entry

        # Roll Button
        ttk.Button(self, text="ROLL DICE", command=self.roll_dice, 
                   style="Accent.TButton").grid(row=4, column=0, pady=15)

        # Dice Result
        ttk.Label(self, text="Dice:", font=("Arial", 12, "bold")).grid(row=5, column=0)
        ttk.Label(self, textvariable=self.dice_var, font=("Arial", 16)).grid(row=6, column=0, pady=5)

        # Round Result
        ttk.Label(self, textvariable=self.result_var, justify="left", 
                  font=("Arial", 11)).grid(row=7, column=0, pady=10, sticky="w", padx=40)

        # Stats Display
        stats_frame = ttk.LabelFrame(self, text="Session Stats", padding=10)
        stats_frame.grid(row=8, column=0, pady=10, padx=20, sticky="ew")
        ttk.Label(stats_frame, textvariable=self.stats_var, justify="left", 
                  font=("Courier", 10)).pack()

        # Return Button
        ttk.Button(self, text="← Return to Hub", 
                   command=self.return_to_hub).grid(row=9, column=0, pady=20)

    def update_stats_display(self):
        played = self.player.stats['total_rounds_played']
        wins = self.player.stats['total_player_wins']
        win_rate = (wins / played * 100) if played > 0 else 0

        self.stats_var.set(
            f"Games Played : {played}\n"
            f"Wins         : {wins}\n"
            f"Losses       : {self.player.stats['total_casino_wins']}\n"
            f"Win Rate     : {win_rate:.1f}%\n"
            f"Total Bet    : ${self.player.stats['total_wagered']:.2f}\n"
            f"Total Won    : ${self.player.stats['total_payout']:.2f}\n"
            f"Net Profit   : ${self.player.stats['total_net_profit']:.2f}\n"
            f"Peak Balance : ${self.player.stats['peak_balance']:.2f}\n"
            f"Bankrupt     : {'Yes' if self.player.stats['ruin_point'] else 'No'}"
        )
        self.player_money.set(f"${self.player.balance:.2f}")

    def roll_dice(self):
        bets = {}
        total_bet = 0

        for symbol in self.symbols:
            try:
                amount = int(self.entries[symbol].get())
                if amount > 0:
                    bets[symbol] = amount
                    total_bet += amount
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid numbers.")
                return

        if total_bet == 0:
            messagebox.showwarning("No Bet", "Place at least one bet!")
            return

        if total_bet > self.player.balance:
            messagebox.showerror("Insufficient Funds", "Not enough money!")
            return

        # Roll
        dice = [random.choice(self.symbols) for _ in range(3)]
        self.dice_var.set(" | ".join(dice))

        # Calculate winnings
        total_won = 0
        result_text = "=== ROUND RESULT ===\n\n"

        for symbol, bet_amount in bets.items():
            matches = dice.count(symbol)
            if matches > 0:
                profit = bet_amount * matches
                returned = bet_amount + profit
                total_won += returned
                result_text += f"{symbol}: {matches} match(es) → +${profit}\n"
            else:
                result_text += f"{symbol}: Lost ${bet_amount}\n"

        # Record game
        self.player.record_game(total_bet, total_won)

        # Update GUI
        result_text += f"\nTotal Returned: ${total_won}\n"
        result_text += f"Current Balance: ${self.player.balance:.2f}"
        self.result_var.set(result_text)

        # Status
        latest = self.player.history[-1]
        net = latest['round_net_profit']
        if net > 0:
            self.status_var.set(f" You won ${net}!")
        elif net < 0:
            self.status_var.set(f" You lost ${-net}")
        else:
            self.status_var.set(" Break-even!")

        self.update_stats_display()

        # Clear entries
        for entry in self.entries.values():
            entry.delete(0, tk.END)
            entry.insert(0, "0")

    def return_to_hub(self):
        # Database Logging
        if self.player.history:
            try:
                conn = sqlite3.connect("Casino_Data.db")
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO SESSION_STATS (
                        USERNAME, GAME_TYPE, ROUNDS_PLAYED, TOTAL_WAGERED, 
                        TOTAL_PAYOUT, NET_PROFIT, PEAK_BALANCE, FINAL_BALANCE
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    getattr(self.master, 'current_user', 'Guest'), "KlaKlok",
                    self.player.stats["total_rounds_played"],
                    self.player.stats["total_wagered"],
                    self.player.stats["total_payout"],
                    self.player.stats["total_net_profit"],
                    self.player.stats["peak_balance"],
                    self.player.balance
                ))

                session_id = cursor.lastrowid

                for rd in self.player.history:
                    cursor.execute("""
                        INSERT INTO KLALOK_ROUNDS (
                            SESSION_ID, USERNAME, WAGER, PAYOUT, NET_PROFIT, END_BALANCE, OUTCOME
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        session_id, getattr(self.master, 'current_user', 'Guest'),
                        rd["round_wager"], rd["round_payout"],
                        rd["round_net_profit"], rd["round_end_balance"],
                        rd["round_outcome"]
                    ))

                conn.commit()
                conn.close()
            except sqlite3.OperationalError as e:
                print(f"Database Error: {e}")

        # Sync balance and return
        if hasattr(self.master, 'user_balance'):
            self.master.user_balance = self.player.balance
            self.master.return_to_hub()
        else:
            self.master.destroy()