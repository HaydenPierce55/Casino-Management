import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from pathlib import Path
import random
import os
import sqlite3



#____________________________________________________________________________________________________
# SECTION 1: ASSET MANAGEMENT & PATHS

DIR_SCRIPT = Path(__file__).parent.resolve()
FIGURES_DIR = DIR_SCRIPT / "Kla_Klok_Figures"

symbol_images = {
    "Crab": FIGURES_DIR / "Crab.png",
    "Fish": FIGURES_DIR / "Fish.png",
    "Tiger": FIGURES_DIR / "Kla(Tiger).png",
    "Gourd": FIGURES_DIR / "Klok(Gourd).png",
    "Hen": FIGURES_DIR / "Moarn(Hen).png",
    "Prawn": FIGURES_DIR / "Prawn.png"
}





#____________________________________________________________________________________________________
# SECTION 2: Player Class Definition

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





#____________________________________________________________________________________________________
# SECTION 3: Kla-Klok Game Frame Definition

class KlaKlokGameFrame(tk.Frame):
    target_state = 'zoomed'



    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # Initialize player with the balances
        initial_balance = float(getattr(self.master, 'user_balance', 100))
        self.player = Player(initial_balance)
        self.player_money = tk.StringVar(value=f"${self.player.balance:.2f}")

        self.status_var = tk.StringVar(value="Welcome to (ខ្លាឃ្លោក) Kla-Klok!")
        self.result_var = tk.StringVar(value="")
        self.dice_var = tk.StringVar(value="")

        # Game data
        self.symbols = ["Tiger", "Gourd", "Hen", "Fish", "Crab", "Prawn"]
        self.entries = {}
        self.photos = {}

        self.create_gui()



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

                # image
                try:
                    img_path = symbol_images[symbol]
                    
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

        # Round Result 
        result_frame = ttk.Frame(self)
        result_frame.grid(row=3, column=1, rowspan=4, sticky="n", padx=40, pady=15)
        ttk.Label(result_frame, textvariable=self.result_var, justify="left", 
                  font=("Arial", 12)).pack(anchor="w")

        # Roll Button
        ttk.Button(self, text="ROLL DICE", command=self.roll_dice, 
                   style="Accent.TButton").grid(row=4, column=0, pady=15)

        # Dice Result
        ttk.Label(self, text="Dice:", font=("Arial", 12, "bold")).grid(row=5, column=0)
        ttk.Label(self, textvariable=self.dice_var, font=("Arial", 16)).grid(row=6, column=0, pady=5)

        # Return Button
        ttk.Button(self, text="Return to Hub", command=self.return_to_hub).grid(row=7, column=0, pady=30)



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

        # Calculate the winnings result
        total_won = 0
        result_text = "=== ROUND RESULT ===\n\n"

        for symbol, bet_amount in bets.items():
            matches = dice.count(symbol)
            if matches > 0:
                profit = bet_amount * matches
                returned = bet_amount + profit
                total_won += returned
                result_text += f"{symbol}: Bet ${bet_amount}, {matches} match(es) → ${returned} returned\n"
            else:
                result_text += f"{symbol}: Bet ${bet_amount}, Lost ${bet_amount}\n"

        # Record game
        self.player.record_game(total_bet, total_won)

        # Update GUI result
        result_text += f"\nWagered: ${total_bet}\n"
        result_text += f"Payout: ${total_won}"
        self.result_var.set(result_text)

        # Update Live Balance Display
        self.player_money.set(f"${self.player.balance:.2f}")

        # Status
        latest = self.player.history[-1]
        net = latest['round_net_profit']
        if net > 0:
            self.status_var.set(f" You won ${net}!")
        elif net < 0:
            self.status_var.set(f" You lost ${-net}")
        else:
            self.status_var.set(" Break-even!")

        # Clear entries
        for entry in self.entries.values():
            entry.delete(0, tk.END)
            entry.insert(0, "0")



    def return_to_hub(self):
        # Print terminal stats 
        print("\n___________________________________")
        print("    KLA-KLOK FINAL SESSION STATS")
        print("___________________________________")
        print(f"Final Balance:   ${self.player.balance:.2f}")
        print(f"Peak Balance:    ${self.player.stats['peak_balance']:.2f}")
        print(f"Rounds Played:   {self.player.stats['total_rounds_played']}")
        print(f"Total Wagered:   ${self.player.stats['total_wagered']:.2f}")
        print(f"Total Payout:    ${self.player.stats['total_payout']:.2f}")
        
        profit = self.player.stats['total_net_profit']
        profit_str = f"${profit:.2f}" if profit >= 0 else f"-${abs(profit):.2f}"
        print(f"Net Profit:      {profit_str}")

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
                        INSERT INTO KLAKLOK_ROUNDS (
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



def simulate_klaklok_rounds(rounds=100, starting_balance=1000):
    player = Player(starting_balance)
    symbols = ["Tiger", "Gourd", "Hen", "Fish", "Crab", "Prawn"]
    
    for _ in range(rounds):
        wager = random.choice([5, 10, 20, 50])
        if wager > player.balance: break
        bet_symbol = random.choice(symbols)
        dice = [random.choice(symbols) for _ in range(3)]
        matches = dice.count(bet_symbol)
        payout = (wager + (wager * matches)) if matches > 0 else 0
        player.record_game(wager, payout)
    return player.stats, player.history