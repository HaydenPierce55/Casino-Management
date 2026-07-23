import random
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import playsound3
import os



#____________________________________________________________________________________________________
# SECTION 1: Player Class Definition

class Player:
    """Local stat tracker integrated with the casino hub"""
    def __init__(self, balance):
        self.balance = balance
        self.stats = {
            'total_wagered': 0.0, 'total_payout': 0.0, 'total_net_profit': 0.0,
            'total_rounds_played': 0, 'total_player_wins': 0, 'total_casino_wins': 0,
            'peak_balance': balance, 'ruin_point': False
        }
        self.history = []



    def record_round(self, round_wager, round_payout, outcome="Loss"):
        net = round_payout - round_wager
        self.balance += net
        if self.balance <= 0:
            self.stats['ruin_point'] = True
        if self.balance > self.stats['peak_balance']:
            self.stats['peak_balance'] = self.balance
            
        if outcome == "Win":
            self.stats['total_player_wins'] += 1
        else:
            self.stats['total_casino_wins'] += 1

        self.stats['total_rounds_played'] += 1
        self.stats['total_wagered'] += round_wager
        self.stats['total_payout'] += round_payout
        self.stats['total_net_profit'] += net

        self.history.append({
            'round_wager': round_wager, 
            'round_payout': round_payout,
            'round_net_profit': net, 
            'round_end_balance': self.balance,
            'round_outcome': outcome
        })





#____________________________________________________________________________________________________
# SECTION 2: Bingo Game Class Definiton

class BingoGameFrame(tk.Frame):
    target_state = 'zoomed'



    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # Initialize player with main app balance
        initial_balance = float(getattr(self.master, 'user_balance', 1000))
        self.player = Player(initial_balance)
        self.player_money = tk.IntVar(value=int(self.player.balance))

        # Game constants
        self.BUY_IN_AMOUNT = 50
        self.PRIZE_POOL = 500

        # Game state
        self.game_active = False
        self.generated_numbers = set()
        self.grid_buttons = []
        self.cpu_board = []
        self.cpu_marked = []

        self.create_gui()



    def create_gui(self):
        # Title
        ttk.Label(self, text="CASINO BINGO", font=("Arial", 18, "bold")).grid(row=0, column=0, pady=10)

        # Top info (Balance + Prize)
        top_frame = ttk.Frame(self)
        top_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=5)

        ttk.Label(top_frame, text="Balance: $", font=("Arial", 14, "bold")).pack(side="left")
        ttk.Label(top_frame, textvariable=self.player_money, font=("Arial", 14, "bold")).pack(side="left")

        ttk.Label(top_frame, text=f" | Buy-in: ${self.BUY_IN_AMOUNT} | Jackpot: ${self.PRIZE_POOL}",
                  font=("Arial", 12)).pack(side="right")

        # Result label
        self.result_label = ttk.Label(self, text="Result: --", font=("Arial", 16, "bold"))
        self.result_label.grid(row=2, column=0, pady=5)

        self.cpu_status_label = ttk.Label(self, text="CPU Status: Waiting...", font=("Arial", 12))
        self.cpu_status_label.grid(row=3, column=0, pady=2)

        # Bingo Header
        ttk.Label(self, text="B        I        N        G        O", 
                  font=("Arial", 28, "bold"), foreground="red").grid(row=4, column=0, pady=10)

        # Player Board
        self.buttonframe = ttk.Frame(self)
        self.buttonframe.grid(row=5, column=0, pady=10)

        self.create_player_board()

        # Action Buttons
        action_frame = ttk.Frame(self)
        action_frame.grid(row=6, column=0, pady=15)

        ttk.Button(action_frame, text=f"Start New Round (${self.BUY_IN_AMOUNT})", command=self.start_new_round).pack(side="left", padx=10)
        
        ttk.Button(action_frame, text="Call BINGO!", command=self.show_message).pack(side="left", padx=10)
        
        ttk.Button(action_frame, text="Generate Number", command=self.generate_number).pack(side="left", padx=10)

        # Return Button
        ttk.Button(self, text="Return to Hub", command=self.return_to_hub).grid(row=7, column=0, pady=7)



    def create_player_board(self):
        """Create the 5x5 player bingo board with range labels underneath"""
        col_ranges = ["1-15", "16-30", "31-45", "46-60", "61-75"]
        col_nums = [random.sample(range(1 + i*15, 16 + i*15), 5) for i in range(5)]
        self.grid_buttons = [[None for _ in range(5)] for _ in range(5)]

        for r in range(5):
            for c in range(5):
                val = "FREE" if r == 2 and c == 2 else str(col_nums[c][r])
                btn = tk.Button(self.buttonframe, text=val, font=('Arial', 18, 'bold'),
                               width=6, height=2, bg="SystemButtonFace")
                btn.config(command=lambda b=btn: self.toggle_mark(b))
                btn.grid(row=r, column=c, padx=3, pady=3)
                self.grid_buttons[r][c] = btn

        # Add the range indicator row at the bottom
        for c, text_range in enumerate(col_ranges):
            lbl = ttk.Label(self.buttonframe, text=text_range, font=('Arial', 11, 'bold'), 
                            anchor="center", justify="center")
            lbl.grid(row=5, column=c, padx=3, pady=(5, 0), sticky="nsew")



    def toggle_mark(self, button):
        """Toggle mark on player board"""
        if (button.cget("bg") == "red"):
            button.config(bg="SystemButtonFace")
        else:
            button.config(bg="red")



    def start_new_round(self):
        if self.game_active:
            messagebox.showwarning("Round in Progress", "You must finish the current round before starting a new one.")
            return

        if self.player.balance < self.BUY_IN_AMOUNT:
            messagebox.showerror("Insufficient Funds", "You don't have enough money!")
            return

        self.game_active = True
        self.generated_numbers.clear()
        self.result_label.config(text="Result: --")
        self.cpu_status_label.config(text="CPU Status: Waiting...", foreground="gray")

        self.create_player_board()          # Reset player board
        self.generate_cpu_board()



    def generate_number(self):
        if (not self.game_active):
            messagebox.showwarning("Inactive Round", "Start a new round first!")
            return

        while True:
            num = random.randint(1, 75)
            if (num not in self.generated_numbers):
                self.generated_numbers.add(num)
                break

        if (num >= 1 and num <= 15):
            self.result_label.config(text=f"Result: B-{num}")
        elif(num >= 16 and num <= 30):
            self.result_label.config(text=f"Result: I-{num}")
        elif(num >= 31 and num <= 45): 
            self.result_label.config(text=f"Result: N-{num}")
        elif(num >= 46 and num <= 60):
            self.result_label.config(text=f"Result: G-{num}")
        elif(num >= 61 and num <= 75):
            self.result_label.config(text=f"Result: O-{num}")
        else:
            self.result_label.config(text=f"Result: {num}")

        # Update CPU's board
        for r in range(5):
            for c in range(5):
                if (self.cpu_board[r][c] == num):
                    self.cpu_marked[r][c] = True
        total_cpu_marked = sum(row.count(True) for row in self.cpu_marked) - 1  # -1 for FREE
        self.cpu_status_label.config(text=f"CPU has marked {total_cpu_marked} spaces", foreground="orange")

        if (self.check_cpu_win()):
            self.game_active = False
            self.player.record_round(round_wager=self.BUY_IN_AMOUNT, round_payout=0, outcome="Loss")
            self.player_money.set(int(self.player.balance))
            if (hasattr(self.master, 'user_balance')):
                self.master.user_balance = self.player.balance
            messagebox.showerror("House Wins!", "The CPU got Bingo first!")



    def generate_cpu_board(self):
        c1 = random.sample(range(1, 16), 5)
        c2 = random.sample(range(16, 31), 5)
        c3 = random.sample(range(31, 46), 5)
        c4 = random.sample(range(46, 61), 5)
        c5 = random.sample(range(61, 76), 5)
        temp_matrix = [c1, c2, c3, c4, c5]

        self.cpu_board = []
        self.cpu_marked = []
        for row in range(5):
            row_nums = []
            row_marks = []
            for col in range(5):
                if (row == 2 and col == 2):
                    row_nums.append("FREE")
                    row_marks.append(True)
                else:
                    row_nums.append(temp_matrix[col][row])
                    row_marks.append(False)
            self.cpu_board.append(row_nums)
            self.cpu_marked.append(row_marks)



    def check_cpu_win(self):
        for r in range(5):
            if (all(self.cpu_marked[r][c] for c in range(5))):
                return True
        for c in range(5):
            if (all(self.cpu_marked[r][c] for r in range(5))):
                return True
        if (all(self.cpu_marked[i][i] for i in range(5))):
            return True
        if (all(self.cpu_marked[i][4 - i] for i in range(5))):
            return True
        return False



    def check_win_condition(self):
        def is_valid(r, c):
            if (r == 2 and c == 2):
                return True
            btn = self.grid_buttons[r][c]
            if (btn.cget("bg") != "red"):
                return False
            try:
                num = int(btn.cget("text"))
                return num in self.generated_numbers
            except:
                return False

        # Rows & Columns
        for i in range(5):
            if (all(is_valid(i, j) for j in range(5))):
                return "win"
            if (all(is_valid(j, i) for j in range(5))):
                return "win"

        # Diagonals
        if (all(is_valid(i, i) for i in range(5))):
            return "win"
        if (all(is_valid(i, 4 - i) for i in range(5))):
            return "win"

        return "incomplete"



    def show_message(self):
        if (not self.game_active):
            messagebox.showwarning("Inactive", "Start a new round first!")
            return

        result = self.check_win_condition()

        if (result == "win"):
            self.game_active = False
            self.player.record_round(round_wager=self.BUY_IN_AMOUNT, round_payout=self.PRIZE_POOL, outcome="Win")
            self.player_money.set(int(self.player.balance))
            if (hasattr(self.master, 'user_balance')):
                self.master.user_balance = self.player.balance

            try:
                sound_path = os.path.join(os.path.dirname(__file__), 'Bingo.mp3')
                playsound3.playsound(sound_path, block=False)
            except Exception as e:
                print(f"Could not play sound: {e}")
                
            messagebox.showinfo("WINNER!", f"Jackpot! +${self.PRIZE_POOL}")

        else:
            messagebox.showwarning("Not Yet!", "You do not have a valid Bingo!")
            


    def return_to_hub(self):
        # Database Logging (same pattern as Slots)
        if (self.player.history):
            try:
                conn = sqlite3.connect("Casino_Data.db")
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO SESSION_STATS (
                        USERNAME, GAME_TYPE, ROUNDS_PLAYED, TOTAL_WAGERED, 
                        TOTAL_PAYOUT, NET_PROFIT, PEAK_BALANCE, FINAL_BALANCE
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    getattr(self.master, 'current_user', 'Guest'), "Bingo",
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
                        INSERT INTO BINGO_ROUNDS (
                            SESSION_ID, USERNAME, WAGER, PAYOUT, NET_PROFIT, END_BALANCE, OUTCOME
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        session_id,
                        getattr(self.master, 'current_user', 'Guest'),
                        rd["round_wager"], rd["round_payout"],
                        rd["round_net_profit"], rd["round_end_balance"],
                        rd["round_outcome"]
                    ))

                conn.commit()
                conn.close()
            except sqlite3.OperationalError as e:
                print(f"Database Error: {e}")

        # Return to hub
        if hasattr(self.master, 'user_balance'):
            self.master.user_balance = self.player.balance
            self.master.return_to_hub()
        else:
            self.master.destroy()



def simulate_bingo_rounds(rounds=100, starting_balance=1000):
    player = Player(starting_balance)
    for _ in range(rounds):
        wager = 50
        if wager > player.balance: break
        if random.random() < 0.15:
            player.record_round(wager, 500, "Win")
        else:
            player.record_round(wager, 0, "Loss")
    return player.stats, player.history