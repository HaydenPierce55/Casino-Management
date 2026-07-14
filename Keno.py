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

    #Auto generate numbers for players ticket
    def quick_pick(self, spots):   
        return random.sample(range(1, self.total_numbers + 1), spots)

    #20 winning numbers are selected from the range of 1 to 80
    def draw_winning_numbers(self):
        return random.sample(range(1, self.total_numbers + 1), self.draw_count)

    #Multiplier odds based on official North Carolina Lottery site
    def get_bonus_multiplier(self):
        choices = [10, 5, 4, 3, 2, 1]
        weights = [1.25, 3.75, 6.25, 6.25, 42.55, 40.0] 
        return random.choices(choices, weights=weights, k=1)[0]

    #Calculates winnings based on the paytable and active multipliers while enforcing the cap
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

#Case for invalid user inputs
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

#Game start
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

    #Final stats and history print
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





# SECTION 5: TKINTER GUI
#____________________________________________________________________________________________________

def open_slip_window(initial_balance, root_window):
    # ===== GUI - Window Initialization =====
    slip = tk.Toplevel()
    slip.title("Keno Slip")
    slip.state('zoomed')
    
    # Establish backend engines
    player = Player(initial_balance)
    game = KenoGame()

    # ===== GUI - Tkinter Variable Trackers =====
    playerMoney_var = tk.IntVar(value=int(player.balance))
    currentWager_var = tk.IntVar(value=0) 
    targetSpots_var = tk.IntVar(value=0)  
    multiplier_var = tk.BooleanVar(value=False)
    status_var = tk.StringVar(value="Select 1 - 10 numbers to play") # Text mirrors reference layout
    
    selected_numbers = []
    button_dict = {}

    # =========================================================================
    # PARTITIONING FRAME STRUCTURE (STAKE-INSPIRED PROPORTIONS)
    # =========================================================================
    # Left Master Frame: Fixed tight layout column for betting settings
    frame_LeftMaster = tk.Frame(slip, width=320, padx=25, pady=25)
    frame_LeftMaster.pack(side="left", fill="y") # Fills vertically, stays tight horizontally
    frame_LeftMaster.pack_propagate(False) # Prevents frame from shrinking down to button size

    # Right Master Frame: Expands completely to occupy widescreen space
    frame_RightMaster = tk.Frame(slip, padx=25, pady=25)
    frame_RightMaster.pack(side="right", fill="both", expand=True)

    # ===== GUI - LEFT SIDE: Header & Wallet =====
    frame_TopInfo = tk.Frame(frame_LeftMaster, pady=10)
    frame_TopInfo.pack(anchor="w")
    
    tk.Label(frame_TopInfo, text="Balance: $", font=("Arial", 14, "bold")).pack(side="left")
    tk.Label(frame_TopInfo, textvariable=playerMoney_var, font=("Arial", 14, "bold"), fg="green").pack(side="left")

    # ===== GUI - LEFT SIDE: Step 1 (Wager Radio Buttons) =====
    frame_WagerStep = tk.LabelFrame(frame_LeftMaster, text="1. Choose Wager Amount", font=("Arial", 10, "bold"), padx=10, pady=10)
    frame_WagerStep.pack(fill="x", pady=10)
    
    for val in [1, 2, 3, 5, 10]:
        tk.Radiobutton(frame_WagerStep, text=f"${val}", variable=currentWager_var, value=val).pack(anchor="w", pady=2)

    # ===== GUI - LEFT SIDE: Step 2 (Spots Radio Buttons) =====
    frame_SpotsStep = tk.LabelFrame(frame_LeftMaster, text="2. Choose Spots to Play (1-10)", font=("Arial", 10, "bold"), padx=10, pady=10)
    frame_SpotsStep.pack(fill="x", pady=10)
    
    def reset_board_on_change():
        selected_numbers.clear()
        for btn in button_dict.values():
            btn.config(bg="SystemButtonFace", fg="black")
        status_var.set("Select 1 - 10 numbers to play")

    # Grouped tightly inside the frame column container
    frame_SpotsGrid = tk.Frame(frame_SpotsStep)
    frame_SpotsGrid.pack(anchor="w")
    for val in range(1, 11):
        r, c = divmod(val - 1, 5)
        tk.Radiobutton(frame_SpotsGrid, text=str(val), variable=targetSpots_var, value=val, command=reset_board_on_change).grid(row=r, column=c, padx=4, pady=2, sticky="w")

    # ===== GUI - LEFT SIDE: Step 4 (Multiplier Checkbutton) =====
    frame_MultiStep = tk.LabelFrame(frame_LeftMaster, text="4. Add Multiplier Option?", font=("Arial", 10, "bold"), padx=10, pady=10)
    frame_MultiStep.pack(fill="x", pady=10)
    tk.Checkbutton(frame_MultiStep, text="Yes, double ticket price", variable=multiplier_var).pack(anchor="w")

    # ===== GUI - LEFT SIDE: Step 3 Quick Pick Options (Sized bigger like your image) =====
    def quick_pick_action():
        target = targetSpots_var.get()
        if target == 0:
            messagebox.showwarning("Step 2 Missing", "Select target spots before picking random numbers.")
            return
        selected_numbers.clear()
        for btn in button_dict.values():
            btn.config(bg="SystemButtonFace", fg="black")
        
        for n in game.quick_pick(target):
            selected_numbers.append(n)
            button_dict[n].config(bg="lightblue", fg="black")

    tk.Button(frame_LeftMaster, text="Random Pick", command=quick_pick_action, font=("Arial", 11), height=2).pack(fill="x", pady=(15, 5))

    # ===== GUI - LEFT SIDE: Step 5 (Submit Ticket Trigger Button) =====
    def execute_draw():
        wager = currentWager_var.get()
        target_spots = targetSpots_var.get()
        use_multi = multiplier_var.get()
        marked_count = len(selected_numbers)

        if wager == 0 or target_spots == 0 or marked_count != target_spots:
            messagebox.showerror("Invalid Ticket", "Ticket Rejected: Make sure you chose a wager, your target spots, and marked the matching amount of numbers.")
            return

        round_wager = (wager * 2) if use_multi else wager
        if round_wager > playerMoney_var.get():
            messagebox.showerror("Invalid Ticket", "Ticket Rejected: Insufficient balance for this bet.")
            return

        winning_numbers = game.draw_winning_numbers()
        
        for n, b in button_dict.items():
            if n in winning_numbers and n in selected_numbers:
                b.config(bg="gold", fg="black") 
            elif n in winning_numbers:
                b.config(bg="red", fg="white")   
            elif n in selected_numbers:
                b.config(bg="lightblue", fg="black") 
            else:
                b.config(bg="SystemButtonFace", fg="black")

        matched_count = len(set(selected_numbers).intersection(set(winning_numbers)))
        round_payout, applied_multi = game.calculate_payout(wager, target_spots, matched_count, use_multi)
        
        player.record_game(round_wager, round_payout)
        playerMoney_var.set(int(player.balance))
        
        if round_payout > 0:
            msg = f"Matched {matched_count}! Won ${round_payout:.2f}"
            if use_multi:
                msg += f" ({applied_multi}X Multiplier)"
            status_var.set(msg)
        else:
            status_var.set(f"Matched {matched_count}. No payout this round.")

    tk.Button(frame_LeftMaster, text="SUBMIT TICKET", font=("Arial", 12, "bold"), bg="green", fg="white", height=2, command=execute_draw).pack(fill="x", side="bottom", pady=10)

    # ===== GUI - RIGHT SIDE: Giant Keno Matrix Grid Frame =====
    frame_GridStep = tk.LabelFrame(frame_RightMaster, text="3. Select Numbers", font=("Arial", 11, "bold"), padx=20, pady=20)
    frame_GridStep.pack(fill="both", expand=True)

    def toggle_number(num):
        target = targetSpots_var.get()
        if target == 0:
            messagebox.showwarning("Step 2 Missing", "Please select your target spots in Step 2 first.")
            return
            
        if num in selected_numbers:
            selected_numbers.remove(num)
            button_dict[num].config(bg="SystemButtonFace", fg="black")
        elif len(selected_numbers) < target:
            selected_numbers.append(num)
            button_dict[num].config(bg="lightblue", fg="black")
        else:
            messagebox.showwarning("Limit Reached", f"You can only select {target} numbers.")

    # Frame to tightly group center numbers matrix grid layout
    frame_Numbers = tk.Frame(frame_GridStep)
    frame_Numbers.pack(expand=True, pady=(0, 20))
    
    for i in range(80):
        num = i + 1
        r, c = divmod(i, 10)
        # Sized up to look blocky and massive exactly like the stake reference screenshot
        btn = tk.Button(frame_Numbers, text=str(num), width=6, height=3, font=("Arial", 11, "bold"))
        btn.config(command=lambda n=num: toggle_number(n))
        btn.grid(row=r, column=c, padx=4, pady=4)
        button_dict[num] = btn

    # ===== GUI - RIGHT SIDE: Large Wide Multi-Purpose Notification Strip =====
    lbl_StatusStrip = tk.Label(frame_GridStep, textvariable=status_var, font=("Arial", 12, "bold"), bg="#E0E0E0", height=2, relief="sunken")
    lbl_StatusStrip.pack(fill="x", side="bottom", pady=5)

    # ===== DESTRUCTION CLOSURE PROTOCOLS =====
    def stat_print():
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

    slip.protocol("WM_DELETE_WINDOW", stat_print)

def run_Keno_gui():
    start_bal = float(input("\nEnter starting balance for GUI: $") or 100)
    root = tk.Tk()
    root.withdraw()
    open_slip_window(start_bal, root)
    root.mainloop()

if __name__ == "__main__":
    #run_Keno()
    run_Keno_gui()