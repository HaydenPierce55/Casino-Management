import random
import tkinter as tk #new line
from tkinter import messagebox #new line
import sqlite3





#____________________________________________________________________________________________________
# SECTION 1: CONSTANTS

# Paytable and game rules from official North Carolina Lottery site: https://nclottery.com/keno-how-to-play
# Format: {Spots Played: {Number of Matches: Payout Multiplier}}
PAYTABLE = {
    1: {1: 2},
    2: {2: 11},
    3: {2: 2, 3: 27},
    4: {2: 1, 3: 5, 4: 75},
    5: {3: 2, 4: 18, 5: 420},
    6: {3: 1, 4: 8, 5: 50, 6: 1100},
    7: {3: 1, 4: 3, 5: 17, 6: 100, 7: 4500},
    8: {4: 2, 5: 12, 6: 50, 7: 750, 8: 10000},
    9: {4: 1, 5: 6, 6: 25, 7: 150, 8: 3000, 9: 30000},
    10: {0: 5, 5: 2, 6: 15, 7: 40, 8: 450, 9: 4250, 10: 100000} 
}





#____________________________________________________________________________________________________
# SECTION 2: DATA & STAT TRACKING

class Player:
    def __init__(self, balance):
        self.balance = balance
        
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

    def record_game(self, round_wager, round_payout):
        round_net_profit = round_payout - round_wager
        self.balance += round_net_profit
        
        if self.balance <= 0:
            self.stats['ruin_point'] = True
        if self.balance > self.stats['peak_balance']:
            self.stats['peak_balance'] = self.balance

        if round_payout > round_wager:
            round_outcome = "Win"
            self.stats['total_player_wins'] += 1
        else:
            round_outcome = "Loss"
            self.stats['total_casino_wins'] += 1

        self.stats['total_rounds_played'] += 1
        self.stats['total_wagered'] += round_wager
        self.stats['total_payout'] += round_payout
        self.stats['total_net_profit'] += round_net_profit
        
        round_snapshot = {
            'round_number': self.stats['total_rounds_played'],
            'round_wager': round_wager,
            'round_payout': round_payout,
            'round_net_profit': round_net_profit,
            'round_end_balance': self.balance,
            'round_outcome': round_outcome
        }
        self.history.append(round_snapshot)





#____________________________________________________________________________________________________
# SECTION 3: CORE GAME LOGIC

class KenoGame:
    def __init__(self):
        self.total_numbers = 80
        self.draw_count = 20

    # Auto generate numbers for players ticket
    def quick_pick(self, spots):   
        return random.sample(range(1, self.total_numbers + 1), spots)

    # 20 winning numbers are selected from the range of 1 to 80
    def draw_winning_numbers(self):
        return random.sample(range(1, self.total_numbers + 1), self.draw_count)

    # Multiplier odds based on official North Carolina Lottery site
    def get_bonus_multiplier(self):
        choices = [10, 5, 4, 3, 2, 1]
        weights = [1.25, 3.75, 6.25, 6.25, 42.55, 40.0] 
        return random.choices(choices, weights=weights, k=1)[0]

    # Calculates winnings based on the paytable and active multipliers while enforcing the cap
    def calculate_payout(self, base_wager, spots, matched_count, use_multiplier=False):
        base_multiplier = PAYTABLE.get(spots, {}).get(matched_count, 0)
        payout = base_wager * base_multiplier
        
        applied_multiplier = 1
        if use_multiplier and payout > 0:
            applied_multiplier = self.get_bonus_multiplier()
            payout *= applied_multiplier

        # The North Carolina $5 Million cap
        payout = min(payout, 5000000)
            
        return payout, applied_multiplier





#____________________________________________________________________________________________________
# SECTION 4: TERMINAL EXECUTION (Not needed when using section 6)

# Case for invalid user inputs
def get_valid_input(prompt, cast_type, condition_func):
    while True:
        try:
            user_input = cast_type(input(prompt))
            if condition_func(user_input):
                return user_input
            else:
                print("\t*Invalid input. Please try again.")
        except ValueError:
            print("\t*Invalid. Please enter a valid number.")

# Game start
def run_Keno():
    print("\nWelcome to Keno!")
    
    initial_balance = get_valid_input("\nEnter starting balance: $", float, lambda x: x > 0)
    player = Player(initial_balance)
    game = KenoGame()
    
    while True:
        print("\n\t[NEW KENO DRAW]")
        
        base_wager = get_valid_input("How much to play per draw? ($1 - $10): $", int, lambda x: 1 <= x <= 10)
        spots = get_valid_input("How many numbers (spots) do you want to play? (1 - 10): ", int, lambda x: 1 <= x <= 10)
        
        is_quick_pick = input("Do you want a Quick Pick? (y/n): ").strip().lower() == 'y'
        
        player_numbers = []
        if is_quick_pick:
            player_numbers = game.quick_pick(spots)
        else:
            print(f"\nChoose {spots} unique numbers between 1 and 80.")
            while len(player_numbers) < spots:
                num = get_valid_input(f"Pick number {len(player_numbers)+1}: ", int, lambda x: 1 <= x <= 80 and x not in player_numbers)
                player_numbers.append(num)
                
        player_numbers.sort()
        print(f"\nYour Numbers: {player_numbers}")
        
        use_multi_input = input("\nAdd Multiplier for up to 10X prizes? This doubles the ticket cost. (y/n): ").strip().lower()
        use_multiplier = (use_multi_input == 'y')
        
        if use_multiplier == True:
            round_wager = base_wager * 2
        else:
            round_wager = base_wager
        
        if round_wager > player.balance:
            print(f"\n\t*Insufficient funds! Ticket costs ${round_wager}, but you have ${player.balance:.2f}.")
        else:
            print(f"\nTotal ticket cost: ${round_wager}. Drawing numbers...")
            
            winning_numbers = game.draw_winning_numbers()
            winning_numbers.sort()
            print(f"Winning Numbers: {winning_numbers}")
            
            matched_numbers = set(player_numbers).intersection(set(winning_numbers))
            matched_count = len(matched_numbers)
            
            if matched_count > 0:
                print(f"\nYou matched {matched_count} number(s): {sorted(list(matched_numbers))}")
            elif spots == 10:
                print("\nYou matched 0 numbers, which is a win for a 10-spot game!")
            else:
                print("\nYou didn't match any numbers.")
                
            round_payout, applied_multi = game.calculate_payout(base_wager, spots, matched_count, use_multiplier)
            
            if round_payout > 0:
                if use_multiplier:
                    print(f"Bonus multiplier drawn: {applied_multi}X! ***")
                print(f"Congrats! You won ${round_payout:.2f}!")
            else:
                print("Better luck next time!")
                
            player.record_game(round_wager, round_payout)
        
        print(f"\nCurrent Balance: ${player.balance:.2f}")
        play_again = input("Play another round? (y/n): ").strip().lower()
        if play_again != 'y':
            break

    # Final stats and history print
    print("\n___________________________________")
    print("          FINAL SESSION STATS")
    print("___________________________________")
    print(f"Final Balance:   ${player.balance:.2f}")
    print(f"Peak Balance:    ${player.stats['peak_balance']:.2f}")
    print(f"Rounds Played:   {player.stats['total_rounds_played']}")
    print(f"Total Wagered:   ${player.stats['total_wagered']:.2f}")
    print(f"Total Payout:    ${player.stats['total_payout']:.2f}")
    
    profit = player.stats['total_net_profit']
    if profit >= 0:
        profit_str = f"${profit:.2f}"
    else:
        profit_str = f"-${abs(profit):.2f}"
    print(f"Net Profit:      {profit_str}")
    
    win_ratio = 0.0
    if player.stats['total_rounds_played'] > 0:
        win_ratio = (player.stats['total_player_wins'] / player.stats['total_rounds_played']) * 100
    print(f"Player Win %:    {win_ratio:.1f}%")

    if player.stats['ruin_point']:
        ruin_status = 'Yes'
    else:
        ruin_status = 'No'
    print(f"Bankrupt?:       {ruin_status}")
    
    print("\n\t[GAME HISTORY LOG]")
    if not player.history:
        print("No rounds were played.")
    else:
        for round_data in player.history:
            print(f"Round {round_data['round_number']}: Wager=${round_data['round_wager']}, Payout=${round_data['round_payout']}, Net=${round_data['round_net_profit']}, Balance=${round_data['round_end_balance']}, Outcome={round_data['round_outcome']}")
    print("___________________________________")





#____________________________________________________________________________________________________
# SECTION 5: HEADLESS SIMULATION BOT

def simulate_keno_rounds(rounds=100, starting_balance=1000):
    """
    Runs Keno instantly without a GUI or terminal prompts to generate bulk database logic.
    Returns the player.stats and player.history dictionaries for database insertion.
    """
    player = Player(starting_balance)
    game = KenoGame()
    
    for _ in range(rounds):
        # Bot Strategy: Randomize choices for a realistic data spread
        spots = random.randint(1, 10)
        base_wager = random.choice([1, 2, 3, 5, 10])
        use_multiplier = random.choice([True, False])
        
        round_wager = base_wager * 2 if use_multiplier else base_wager
        
        # Stop simulation if the bot goes bankrupt
        if round_wager > player.balance:
            break
            
        player_numbers = game.quick_pick(spots)
        winning_numbers = game.draw_winning_numbers()
        
        matched_count = len(set(player_numbers).intersection(set(winning_numbers)))
        round_payout, applied_multi = game.calculate_payout(base_wager, spots, matched_count, use_multiplier)
        
        player.record_game(round_wager, round_payout)
        
    return player.stats, player.history

# You can test it by adding this temporarily to the bottom of your file:
# if __name__ == "__main__":
#     stats, history = simulate_keno_rounds(100, 1000)
#     print(f"Simulated {stats['total_rounds_played']} rounds. Net Profit: ${stats['total_net_profit']:.2f}")





#____________________________________________________________________________________________________
# SECTION 6: TKINTER GUI FRAME & LAYOUT

class KenoGameFrame(tk.Frame):
    target_state = 'zoomed'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        # Initialize player and game objects using the master session balance
        self.player = Player(self.master.user_balance)
        self.game = KenoGame()

        # Tkinter Variable Trackers for active game state
        self.playerMoney_var = tk.IntVar(value=int(self.player.balance))
        self.currentWager_var = tk.IntVar(value=0) 
        self.targetSpots_var = tk.IntVar(value=0)  
        self.multiplier_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Select 1 - 10 numbers to play")
        
        # Grid trackers
        self.selected_numbers = []
        self.button_dict = {}

        # Uniform Styling Parameters
        self.btn_font = ("Arial", 11, "bold")
        self.lbl_font = ("Arial", 11, "bold")
        self.sub_font = ("Arial", 9)

        self.create_gui()

    def create_gui(self):
        # Master Frames for splitting the screen into Left (Controls) and Right (Grid)
        frame_Left = tk.Frame(self, width=380, padx=20, pady=20)
        frame_Left.pack(side="left", fill="y")
        frame_Left.pack_propagate(False) 

        frame_Right = tk.Frame(self, padx=20, pady=20)
        frame_Right.pack(side="right", fill="both", expand=True)

        # --- LEFT PANEL: USER CONTROLS ---

        # Header & Return Button
        frame_TopInfo = tk.Frame(frame_Left, pady=5)
        frame_TopInfo.pack(anchor="w", fill="x")
        
        tk.Button(frame_TopInfo, text="Return to Hub", bg="#ffcccc", font=("Arial", 10, "bold"), command=self.exit_game).pack(side="top", anchor="w", pady=(0, 15))
        tk.Label(frame_TopInfo, text="Balance: $", font=("Arial", 16, "bold")).pack(side="left")
        tk.Label(frame_TopInfo, textvariable=self.playerMoney_var, font=("Arial", 16, "bold"), fg="green").pack(side="left")

        # 1. Wager Selection Area
        f_wager = tk.LabelFrame(frame_Left, text="1. Choose Wager Amount", font=self.lbl_font, padx=5, pady=5)
        f_wager.pack(fill="x", pady=10)
        tk.Label(f_wager, text="Play $1 to win base prizes.\nDouble prizes for $2, triple for $3.", justify="left", font=self.sub_font).pack(anchor="w")
        f_w_grid = tk.Frame(f_wager)
        f_w_grid.pack(pady=5, anchor="w")
        for i, w in enumerate([1, 2, 3, 5, 10]):
            tk.Radiobutton(f_w_grid, text=f"${w}", variable=self.currentWager_var, value=w, font=self.btn_font).grid(row=0, column=i, padx=5, pady=2)

        # 2. Spots Selection Area
        f_spots = tk.LabelFrame(frame_Left, text="2. Choose Spots to Play (1-10)", font=self.lbl_font, padx=5, pady=5)
        f_spots.pack(fill="x", pady=10)
        tk.Label(f_spots, text="How many Spots you play and match\ndetermines how much you win.", justify="left", font=self.sub_font).pack(anchor="w")
        f_s_grid = tk.Frame(f_spots)
        f_s_grid.pack(pady=5, anchor="w")
        for i in range(1, 11):
            tk.Radiobutton(f_s_grid, text=str(i), variable=self.targetSpots_var, value=i, command=self.reset_board_on_change, font=self.btn_font).grid(row=(i-1)//5, column=(i-1)%5, padx=5, pady=2, sticky="w")

        # 4. Multiplier Option Checkbox
        f_multi = tk.LabelFrame(frame_Left, text="4. Add Multiplier Option?", font=self.lbl_font, padx=5, pady=5)
        f_multi.pack(fill="x", pady=10)
        tk.Label(f_multi, text="Add Multiplier to increase prizes up to 10X!\nMultiplier doubles base ticket cost.", justify="left", font=self.sub_font).pack(anchor="w")
        tk.Checkbutton(f_multi, text="YES", variable=self.multiplier_var, font=self.btn_font).pack(anchor="w", pady=5)

        # Action Buttons
        tk.Button(frame_Left, text="Quick Pick (Random)", command=self.quick_pick, font=self.btn_font, height=2).pack(fill="x", pady=(15,5))
        tk.Button(frame_Left, text="SUBMIT TICKET", font=("Arial", 12, "bold"), bg="green", fg="white", height=2, command=self.execute_draw).pack(fill="x", side="bottom", pady=10)


        # --- RIGHT PANEL: KENO GRID ---

        # 3. Keno Grid Setup & Matrix
        f_grid = tk.LabelFrame(frame_Right, text="3. Select Numbers", font=("Arial", 12, "bold"), padx=10, pady=10)
        f_grid.pack(fill="both", expand=True)

        f_matrix = tk.Frame(f_grid)
        f_matrix.pack(fill="both", expand=True, pady=(0, 10))
        
        # Configure flexible grid weights so buttons expand dynamically
        for r in range(8): f_matrix.rowconfigure(r, weight=1)
        for c in range(10): f_matrix.columnconfigure(c, weight=1)

        # Generate the 80 Keno buttons and bind them to the toggle method
        for i in range(80):
            n = i + 1
            btn = tk.Button(f_matrix, text=str(n), font=self.btn_font, command=lambda val=n: self.toggle_number(val))
            btn.grid(row=i//10, column=i%10, sticky="nsew", padx=2, pady=2)
            self.button_dict[n] = btn

        tk.Label(f_grid, textvariable=self.status_var, font=("Arial", 12, "bold"), bg="#E0E0E0", height=2, relief="sunken").pack(fill="x", side="bottom")





#____________________________________________________________________________________________________
# SECTION 7: EVENT HANDLERS & DATABASE LOGGING

    # Clears the board selections when the user changes their spots target
    def reset_board_on_change(self):
        self.selected_numbers.clear()
        for b in self.button_dict.values(): 
            b.config(bg="SystemButtonFace", fg="black")
        self.status_var.set("Select 1 - 10 numbers to play")

    # Handles clicking individual numbers on the 80-number grid
    def toggle_number(self, n):
        t = self.targetSpots_var.get()
        if t == 0: 
            return messagebox.showwarning("Missing Step", "Select target spots first.")
            
        if n in self.selected_numbers:
            self.selected_numbers.remove(n)
            self.button_dict[n].config(bg="SystemButtonFace", fg="black")
        elif len(self.selected_numbers) < t:
            self.selected_numbers.append(n)
            self.button_dict[n].config(bg="lightblue", fg="black")

    # Automatically selects random numbers to fill the spots requirement
    def quick_pick(self):
        t = self.targetSpots_var.get()
        if t == 0: 
            return messagebox.showwarning("Missing Step", "Select target spots first.")
            
        self.selected_numbers.clear()
        for b in self.button_dict.values(): 
            b.config(bg="SystemButtonFace", fg="black")
            
        for n in self.game.quick_pick(t):
            self.selected_numbers.append(n)
            self.button_dict[n].config(bg="lightblue", fg="black")

    # Validates input, calculates game logic, and updates board visuals
    def execute_draw(self):
        w = self.currentWager_var.get()
        t = self.targetSpots_var.get()
        u = self.multiplier_var.get()
        
        # Validate that a complete ticket was submitted
        if w == 0 or t == 0 or len(self.selected_numbers) != t: 
            return messagebox.showerror("Error", "Complete all steps and mark numbers.")
            
        cost = (w * 2) if u else w
        if cost > self.playerMoney_var.get(): 
            return messagebox.showerror("Error", "Insufficient balance.")
        
        # Execute draw and update button colors based on hits/misses
        win_nums = self.game.draw_winning_numbers()
        for n, b in self.button_dict.items():
            if n in win_nums and n in self.selected_numbers: 
                b.config(bg="gold", fg="black") # Hit
            elif n in win_nums: 
                b.config(bg="red", fg="white") # Missed winning number
            elif n in self.selected_numbers: 
                b.config(bg="lightblue", fg="black") # Selected but didn't win
            else: 
                b.config(bg="SystemButtonFace", fg="black") # Untouched

        # Calculate and apply winnings
        matches = len(set(self.selected_numbers) & set(win_nums))
        payout, m = self.game.calculate_payout(w, t, matches, u)
        
        self.player.record_game(cost, payout)
        self.playerMoney_var.set(int(self.player.balance))
        
        msg = f"Matched {matches}! Won ${payout:.2f}" + (f" ({m}X Multiplier)" if u else "") if payout > 0 else f"Matched {matches}. No payout."
        self.status_var.set(msg)

    # Triggers upon exit: Prints session statistics and logs to Casino_Data.db
    def exit_game(self):
        # Print terminal stats for local debugging
        print("\n___________________________________")
        print("          FINAL SESSION STATS")
        print("___________________________________")
        print(f"Final Balance:   ${self.player.balance:.2f}")
        print(f"Peak Balance:    ${self.player.stats['peak_balance']:.2f}")
        print(f"Rounds Played:   {self.player.stats['total_rounds_played']}")
        print(f"Total Wagered:   ${self.player.stats['total_wagered']:.2f}")
        print(f"Total Payout:    ${self.player.stats['total_payout']:.2f}")
        
        profit = self.player.stats['total_net_profit']
        if profit >= 0:
            profit_str = f"${profit:.2f}"
        else:
            profit_str = f"-${abs(profit):.2f}"
        print(f"Net Profit:      {profit_str}")
        
        win_ratio = 0.0
        if self.player.stats['total_rounds_played'] > 0:
            win_ratio = (self.player.stats['total_player_wins'] / self.player.stats['total_rounds_played']) * 100
        print(f"Player Win %:    {win_ratio:.1f}%")

        if self.player.stats['ruin_point']:
            ruin_status = 'Yes'
        else:
            ruin_status = 'No'
        print(f"Bankrupt?:       {ruin_status}")
        
        print("\n\t[GAME HISTORY LOG]")
        if not self.player.history:
            print("No rounds were played.")
        else:
            for round_data in self.player.history:
                print(f"Round {round_data['round_number']}: Wager=${round_data['round_wager']}, Payout=${round_data['round_payout']}, Net=${round_data['round_net_profit']}, Balance=${round_data['round_end_balance']}, Outcome={round_data['round_outcome']}")
        print("___________________________________")

        # Database Logging Protocol
        if self.player.history:
            try:
                conn = sqlite3.connect("Casino_Data.db")
                cursor = conn.cursor()
                
                # Master Session Ledger
                cursor.execute("""
                    INSERT INTO SESSION_STATS (
                        USERNAME, GAME_TYPE, ROUNDS_PLAYED, TOTAL_WAGERED, 
                        TOTAL_PAYOUT, NET_PROFIT, PEAK_BALANCE, FINAL_BALANCE
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    self.master.current_user, "Keno", self.player.stats["total_rounds_played"], 
                    self.player.stats["total_wagered"], self.player.stats["total_payout"], 
                    self.player.stats["total_net_profit"], self.player.stats["peak_balance"], self.player.balance
                ))
                
                session_id = cursor.lastrowid
                
                # Individual Round History Logging
                for rd in self.player.history:
                    cursor.execute("""
                        INSERT INTO KENO_ROUNDS (
                            SESSION_ID, USERNAME, WAGER, PAYOUT, NET_PROFIT, END_BALANCE, OUTCOME
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        session_id, self.master.current_user, rd["round_wager"], rd["round_payout"], 
                        rd["round_net_profit"], rd["round_end_balance"], rd["round_outcome"]
                    ))
                    
                conn.commit()
                conn.close()
            except sqlite3.OperationalError as e:
                print(f"Database Error: {e}")

        # Update main controller balance & return to hub
        self.master.user_balance = self.player.balance
        self.master.return_to_hub()