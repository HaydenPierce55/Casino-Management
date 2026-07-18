import random
import tkinter as tk #new line
from tkinter import messagebox #new line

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





# SECTION 3: CORE GAME LOGIC
#____________________________________________________________________________________________________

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





# SECTION 4: TERMINAL EXECUTION (Not needed when using section 5)
#____________________________________________________________________________________________________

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





# SECTION 4: HEADLESS SIMULATION BOT
#____________________________________________________________________________________________________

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





# SECTION 5: TKINTER GUI
#____________________________________________________________________________________________________

def open_slip_window(initial_balance, root_window):
    slip = tk.Toplevel()
    slip.title("Keno Slip")
    slip.state('zoomed')
    
    player = Player(initial_balance)
    game = KenoGame()

    # Trackers
    playerMoney_var = tk.IntVar(value=int(player.balance))
    currentWager_var = tk.IntVar(value=0) 
    targetSpots_var = tk.IntVar(value=0)  
    multiplier_var = tk.BooleanVar(value=False)
    status_var = tk.StringVar(value="Select 1 - 10 numbers to play")
    
    selected_numbers = []
    button_dict = {}

    # Uniform Styling
    btn_font = ("Arial", 11, "bold")
    lbl_font = ("Arial", 11, "bold")
    sub_font = ("Arial", 9)

    # Master Frames
    frame_Left = tk.Frame(slip, width=380, padx=20, pady=20)
    frame_Left.pack(side="left", fill="y")
    frame_Left.pack_propagate(False) 

    frame_Right = tk.Frame(slip, padx=20, pady=20)
    frame_Right.pack(side="right", fill="both", expand=True)

    # Header
    frame_TopInfo = tk.Frame(frame_Left, pady=5)
    frame_TopInfo.pack(anchor="w", fill="x")
    tk.Label(frame_TopInfo, text="Balance: $", font=("Arial", 16, "bold")).pack(side="left")
    tk.Label(frame_TopInfo, textvariable=playerMoney_var, font=("Arial", 16, "bold"), fg="green").pack(side="left")

    # 1. Wager (Standard Radiobuttons)
    f_wager = tk.LabelFrame(frame_Left, text="1. Choose Wager Amount", font=lbl_font, padx=5, pady=5)
    f_wager.pack(fill="x", pady=10)
    tk.Label(f_wager, text="Play $1 to win base prizes.\nDouble prizes for $2, triple for $3.", justify="left", font=sub_font).pack(anchor="w")
    f_w_grid = tk.Frame(f_wager)
    f_w_grid.pack(pady=5, anchor="w")
    for i, w in enumerate([1, 2, 3, 5, 10]):
        tk.Radiobutton(f_w_grid, text=f"${w}", variable=currentWager_var, value=w, font=btn_font).grid(row=0, column=i, padx=5, pady=2)

    # 2. Spots (Standard Radiobuttons)
    def reset_board_on_change():
        selected_numbers.clear()
        for b in button_dict.values(): b.config(bg="SystemButtonFace", fg="black")
        status_var.set("Select 1 - 10 numbers to play")

    f_spots = tk.LabelFrame(frame_Left, text="2. Choose Spots to Play (1-10)", font=lbl_font, padx=5, pady=5)
    f_spots.pack(fill="x", pady=10)
    tk.Label(f_spots, text="How many Spots you play and match\ndetermines how much you win.", justify="left", font=sub_font).pack(anchor="w")
    f_s_grid = tk.Frame(f_spots)
    f_s_grid.pack(pady=5, anchor="w")
    for i in range(1, 11):
        tk.Radiobutton(f_s_grid, text=str(i), variable=targetSpots_var, value=i, command=reset_board_on_change, font=btn_font).grid(row=(i-1)//5, column=(i-1)%5, padx=5, pady=2, sticky="w")

    # 4. Multiplier
    f_multi = tk.LabelFrame(frame_Left, text="4. Add Multiplier Option?", font=lbl_font, padx=5, pady=5)
    f_multi.pack(fill="x", pady=10)
    tk.Label(f_multi, text="Add Multiplier to increase prizes up to 10X!\nMultiplier doubles base ticket cost.", justify="left", font=sub_font).pack(anchor="w")
    tk.Checkbutton(f_multi, text="YES", variable=multiplier_var, font=btn_font).pack(anchor="w", pady=5)

    # Quick Pick
    def quick_pick():
        t = targetSpots_var.get()
        if t == 0: return messagebox.showwarning("Missing Step", "Select target spots first.")
        selected_numbers.clear()
        for b in button_dict.values(): b.config(bg="SystemButtonFace", fg="black")
        for n in game.quick_pick(t):
            selected_numbers.append(n)
            button_dict[n].config(bg="lightblue", fg="black")

    tk.Button(frame_Left, text="Quick Pick (Random)", command=quick_pick, font=btn_font, height=2).pack(fill="x", pady=(15,5))

    # Submit
    def execute_draw():
        w, t, u = currentWager_var.get(), targetSpots_var.get(), multiplier_var.get()
        if w == 0 or t == 0 or len(selected_numbers) != t: 
            return messagebox.showerror("Error", "Complete all steps and mark numbers.")
        cost = (w * 2) if u else w
        if cost > playerMoney_var.get(): 
            return messagebox.showerror("Error", "Insufficient balance.")
        
        win_nums = game.draw_winning_numbers()
        for n, b in button_dict.items():
            if n in win_nums and n in selected_numbers: b.config(bg="gold", fg="black")
            elif n in win_nums: b.config(bg="red", fg="white")
            elif n in selected_numbers: b.config(bg="lightblue", fg="black")
            else: b.config(bg="SystemButtonFace", fg="black")

        matches = len(set(selected_numbers) & set(win_nums))
        payout, m = game.calculate_payout(w, t, matches, u)
        player.record_game(cost, payout)
        playerMoney_var.set(int(player.balance))
        
        msg = f"Matched {matches}! Won ${payout:.2f}" + (f" ({m}X Multiplier)" if u else "") if payout > 0 else f"Matched {matches}. No payout."
        status_var.set(msg)

    tk.Button(frame_Left, text="SUBMIT TICKET", font=("Arial", 12, "bold"), bg="green", fg="white", height=2, command=execute_draw).pack(fill="x", side="bottom", pady=10)

    # 3. Keno Grid (Right Side)
    f_grid = tk.LabelFrame(frame_Right, text="3. Select Numbers", font=("Arial", 12, "bold"), padx=10, pady=10)
    f_grid.pack(fill="both", expand=True)

    def toggle_number(n):
        t = targetSpots_var.get()
        if t == 0: return messagebox.showwarning("Missing Step", "Select target spots first.")
        if n in selected_numbers:
            selected_numbers.remove(n)
            button_dict[n].config(bg="SystemButtonFace", fg="black")
        elif len(selected_numbers) < t:
            selected_numbers.append(n)
            button_dict[n].config(bg="lightblue", fg="black")

    f_matrix = tk.Frame(f_grid)
    f_matrix.pack(fill="both", expand=True, pady=(0, 10))
    
    # Configure weights so the grid completely fills the frame dynamically
    for r in range(8): f_matrix.rowconfigure(r, weight=1)
    for c in range(10): f_matrix.columnconfigure(c, weight=1)

    for i in range(80):
        n = i + 1
        btn = tk.Button(f_matrix, text=str(n), font=btn_font, command=lambda val=n: toggle_number(val))
        btn.grid(row=i//10, column=i%10, sticky="nsew", padx=2, pady=2)
        button_dict[n] = btn

    tk.Label(f_grid, textvariable=status_var, font=("Arial", 12, "bold"), bg="#E0E0E0", height=2, relief="sunken").pack(fill="x", side="bottom")

    # RESTORED DESTRUCTION CLOSURE PROTOCOLS 
    def on_close():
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

        slip.destroy()
        root_window.destroy()

    slip.protocol("WM_DELETE_WINDOW", on_close)

def run_Keno_gui():
    root = tk.Tk()
    root.withdraw()
    open_slip_window(float(input("\nEnter starting balance for GUI: $") or 100), root)
    root.mainloop()

if __name__ == "__main__":
    run_Keno_gui()