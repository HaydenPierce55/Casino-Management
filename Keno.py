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





# SECTION 4: TERMINAL EXECUTION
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

class KenoGUI:
    def __init__(self, window, initial_balance):
        self.window = window
        self.window.title("Keno Basic")
        self.window.geometry("800x500")
        
        self.player = Player(initial_balance)
        self.game = KenoGame()
        
        self.wager = 1
        self.selected_numbers = []
        self.button_dict = {}
        
        self.setup_ui()

    def setup_ui(self):
        # Basic Labels
        self.lbl_balance = tk.Label(self.window, text=f"Balance: ${self.player.balance:.2f}", font=("Arial", 14))
        self.lbl_balance.place(x=20, y=20)
        
        self.lbl_wager = tk.Label(self.window, text=f"Wager: ${self.wager}", font=("Arial", 14))
        self.lbl_wager.place(x=20, y=60)
        
        self.lbl_output = tk.Label(self.window, text="Select 1 to 10 numbers.", font=("Arial", 12))
        self.lbl_output.place(x=20, y=250)

        # Controls
        tk.Button(self.window, text="+ Bet", command=self.increase_bet, width=8).place(x=150, y=55)
        tk.Button(self.window, text="- Bet", command=self.decrease_bet, width=8).place(x=230, y=55)
        tk.Button(self.window, text="DRAW NUMBERS", command=self.play_round, bg="green", fg="white", font=("Arial", 12, "bold"), height=2, width=15).place(x=20, y=120)

        # 8x10 Grid mapped cleanly
        for i in range(80):
            num = i + 1
            row, col = divmod(i, 10)
            btn = tk.Button(self.window, text=str(num), width=3, height=1, command=lambda n=num: self.toggle_number(n))
            btn.place(x=350 + col*40, y=20 + row*40)
            self.button_dict[num] = btn

    def increase_bet(self):
        if self.wager < 10:
            self.wager += 1
            self.lbl_wager.config(text=f"Wager: ${self.wager}")

    def decrease_bet(self):
        if self.wager > 1:
            self.wager -= 1
            self.lbl_wager.config(text=f"Wager: ${self.wager}")

    def toggle_number(self, num):
        if num in self.selected_numbers:
            self.selected_numbers.remove(num)
            self.button_dict[num].config(bg="SystemButtonFace")
        elif len(self.selected_numbers) < 10:
            self.selected_numbers.append(num)
            self.button_dict[num].config(bg="lightblue")

    def play_round(self):
        spots = len(self.selected_numbers)
        if spots == 0 or self.wager > self.player.balance:
            return

        winning_numbers = self.game.draw_winning_numbers()
        
        # Color updates
        for n, b in self.button_dict.items():
            if n in winning_numbers and n in self.selected_numbers:
                b.config(bg="gold")
            elif n in winning_numbers:
                b.config(bg="red")
            elif n in self.selected_numbers:
                b.config(bg="lightblue")
            else:
                b.config(bg="SystemButtonFace")

        matched_count = len(set(self.selected_numbers).intersection(set(winning_numbers)))
        round_payout, _ = self.game.calculate_payout(self.wager, spots, matched_count, False)
        
        self.player.record_game(self.wager, round_payout)
        
        self.lbl_balance.config(text=f"Balance: ${self.player.balance:.2f}")
        self.lbl_output.config(text=f"Matched {matched_count}! Won ${round_payout:.2f}")

def run_gui_mode():
    start_bal = float(input("\nEnter starting balance for GUI: $") or 100)
    root = tk.Tk()
    app = KenoGUI(root, start_bal)
    root.mainloop()


if __name__ == "__main__":
    #run_Keno()
    run_gui_mode()