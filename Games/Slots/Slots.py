from Games.Slots.Slots_Functions import spinRoller, symbolCheck, symbols, paytable, bars, DIR_GUI
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sqlite3
import random



#____________________________________________________________________________________________________
# SECTION 1: Player Class Definition

class Player:
    # "Player" Class acts as a data tracker
    def __init__(self, balance):
        self.balance = balance
        self.stats = {
            'total_wagered': 0.0, 'total_payout': 0.0, 'total_net_profit': 0.0,
            'total_rounds_played': 0, 'total_player_wins': 0, 'total_casino_wins': 0,
            'peak_balance': balance, 'ruin_point': False
        }
        self.history = []



    def record_game(self, round_wager, round_payout):
        net = round_payout - round_wager
        self.balance += net
        if self.balance <= 0: self.stats['ruin_point'] = True
        if self.balance > self.stats['peak_balance']: self.stats['peak_balance'] = self.balance
        if round_payout > round_wager: self.stats['total_player_wins'] += 1
        else: self.stats['total_casino_wins'] += 1
        
        self.stats['total_rounds_played'] += 1
        self.stats['total_wagered'] += round_wager
        self.stats['total_payout'] += round_payout
        self.stats['total_net_profit'] += net
        
        self.history.append({
            'round_wager': round_wager, 'round_payout': round_payout,
            'round_net_profit': net, 'round_end_balance': self.balance,
            'round_outcome': "Win" if round_payout > round_wager else "Loss"
        })





#____________________________________________________________________________________________________
# SECTION 2: Game Class Definition

class SlotsGameFrame(tk.Frame):
    target_state = 'zoomed'

    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # Initialize the player session using the main app's balance
        initial_balance = float(getattr(self.master, 'user_balance', 1000))
        self.player = Player(initial_balance)
        self.player_money = tk.IntVar(value=int(self.player.balance))

        self.current_bet = tk.IntVar(value=0)
        self.status = tk.StringVar(value="Enter a bet, then commit it to start playing!")
        self.last_win = tk.StringVar(value="You have not won anything yet!")

        self.bet_placed = False
        self.symbol_images = {}
        self.labels_Reels = []
        self.input_bet = tk.StringVar(value="")

        self.load_images()
        self.create_gui()



    def load_images(self):
        for symbol, path in symbols.items():
            try:
                pil_img = Image.open(path)
                pil_img = pil_img.resize((100, 100))
                self.symbol_images[symbol] = ImageTk.PhotoImage(pil_img)
            except Exception as e:
                print(f"Error loading image for {symbol}: {e}")
                self.symbol_images[symbol] = None



    def create_gui(self):
        self.columnconfigure(0, weight=1)



        # ===== Frame Title =====
        ttk.Label(self, text="CLASSIC SLOTS", font=("Arial", 18, "bold")).grid(row=0, column=0, pady=10)



        # ===== Top Info Frame (Balance & Paytable) =====
        frame_TopInfo = ttk.Frame(self)
        frame_TopInfo.grid(row=1, column=0, padx=20)

        # ----- Paytable Image w/ Scaling -----
        try:
            paytable_path = DIR_GUI / "Paytable.png"
            paytable_pil_img = Image.open(paytable_path)
            scale = 0.20
            new_w = int(paytable_pil_img.width * scale)
            new_h = int(paytable_pil_img.height * scale)
            paytable_pil_img = paytable_pil_img.resize((new_w, new_h))
            self.paytable_img = ImageTk.PhotoImage(paytable_pil_img)

            ttk.Label(frame_TopInfo, image=self.paytable_img, relief="solid", padding=10).grid(row=0, column=0)
        except Exception as e:
            print("Paytable error:", e)

        frame_balance = ttk.Frame(frame_TopInfo)
        frame_balance.grid(row=1, column=0, sticky="w", pady=8)
        ttk.Label(frame_balance, text="Balance: $", font=("Arial", 14, "bold")).grid(row=0, column=0, sticky="w", padx=5)
        ttk.Label(frame_balance, textvariable=self.player_money, font=("Arial", 14, "bold")).grid(row=0, column=1, sticky="w")



        # ===== Slot Reels =====
        frame_Reels = ttk.Frame(self)
        frame_Reels.grid(row=2, column=0, pady=15)
        for i in range(3):
            label = tk.Label(frame_Reels, image=self.symbol_images.get('seven'), bd=4, relief="sunken")
            label.grid(row=0, column=i, padx=15, pady=10)
            self.labels_Reels.append(label)
            if 'seven' in self.symbol_images:
                label.image = self.symbol_images['seven']



        # ===== Betting Area =====
        frame_BetArea = ttk.Frame(self)
        frame_BetArea.grid(row=3, column=0, pady=10)

        ttk.Label(frame_BetArea, text="Current Bet: $", font=("Arial", 14, "bold")).grid(row=0, column=0, pady=5)
        ttk.Label(frame_BetArea, textvariable=self.current_bet, font=("Arial", 14, "bold"), width=8).grid(row=0, column=1)

        frame_Bet = ttk.Frame(frame_BetArea)
        frame_Bet.grid(row=1, column=0, columnspan=2)
        ttk.Label(frame_Bet, text="Bet: $").grid(row=0, column=0, padx=5)
        self.entry_Bet = ttk.Entry(frame_Bet, textvariable=self.input_bet, width=12)
        self.entry_Bet.grid(row=0, column=1, padx=5)

        ttk.Button(frame_BetArea, text="Place Bet", command=self.place_bet).grid(row=2, column=0, columnspan=2, pady=8)



        # ===== Spin Button =====      
        ttk.Button(self, text="Pull Lever", command=self.spin).grid(row=4, column=0, pady=15)



        # ===== Bottom Info (Status & last Win) =====
        frame_Notifs = ttk.Frame(self)
        frame_Notifs.grid(row=5, column=0, pady=10)
        ttk.Label(frame_Notifs, textvariable=self.status, font=('Arial', 11, "bold")).grid(row=0, column=0)
        ttk.Label(frame_Notifs, textvariable=self.last_win, font=("Arial", 12)).grid(row=1, column=0)



        # ===== Return to Hub Button =====
        ttk.Button(self, text="Return to Hub", command=self.return_to_hub).grid(row=6, column=0, pady=20)



    def place_bet(self):
        # Check if bet in "Bet Entry" is valid...
        try:
            new_bet = int(self.input_bet.get().strip())
            if new_bet <= 0:
                return messagebox.showerror("Invalid", "Bet must be > 0")
            if new_bet > self.player.balance:
                return messagebox.showerror("Invalid", "Not enough balance!")
            
            # If valid, set bet
            self.current_bet.set(new_bet)
            self.bet_placed = True
            self.status.set(f"Bet committed: ${new_bet}")
            self.entry_Bet.delete(0, tk.END)

        # Bet was not valid...
        except:
            messagebox.showerror("Invalid Input", "Please enter a valid number.")



    def spin(self):         # What the Slot Machine does after "Spinning the Lever"

        # If no bet was placed...
        if not self.bet_placed or self.current_bet.get() <= 0:
            return messagebox.showerror("No Bet", "Place a bet first!")

        # If player has not as much as bet amount...
        bet = self.current_bet.get()
        if bet > self.player.balance:
            return messagebox.showerror("Insufficient Funds", "Not enough money!")

        # Generate random symbols per reel
        symbol1 = spinRoller()
        symbol2 = spinRoller()
        symbol3 = spinRoller()

        self.labels_Reels[0].config(image=self.symbol_images.get(symbol1))
        self.labels_Reels[1].config(image=self.symbol_images.get(symbol2))
        self.labels_Reels[2].config(image=self.symbol_images.get(symbol3))

        multiplier = symbolCheck(symbol1, symbol2, symbol3)
        winnings = bet * multiplier
        
        # Track stats
        self.player.record_game(bet, winnings)
        new_balance = self.player.balance

        self.player_money.set(int(new_balance))
        if hasattr(self.master, 'user_balance'):
            self.master.user_balance = new_balance

        # Calculate Multiplier
        if multiplier > 1:
            self.status.set(f"+++ You won! +${winnings} +++")
            self.last_win.set(f"Last Win: ${winnings} ({multiplier}x)")
        elif multiplier == 1:
            self.status.set("=== Bet Returned ===")
        else:
            self.status.set("--- No win this time ---")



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
                    getattr(self.master, 'current_user', 'Guest'), "Slots", self.player.stats["total_rounds_played"], 
                    self.player.stats["total_wagered"], self.player.stats["total_payout"], 
                    self.player.stats["total_net_profit"], self.player.stats["peak_balance"], self.player.balance
                ))
                
                session_id = cursor.lastrowid
                
                for rd in self.player.history:
                    cursor.execute("""
                        INSERT INTO SLOTS_ROUNDS (
                            SESSION_ID, USERNAME, WAGER, PAYOUT, NET_PROFIT, END_BALANCE, OUTCOME
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        session_id, getattr(self.master, 'current_user', 'Guest'), rd["round_wager"], rd["round_payout"], 
                        rd["round_net_profit"], rd["round_end_balance"], rd["round_outcome"]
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



# Game simulation for data tracking
def simulate_slots_rounds(rounds=100, starting_balance=1000):
    player = Player(starting_balance)
    symbol_names = list(symbols.keys())
    
    for _ in range(rounds):
        wager = random.choice([5, 10, 20, 50, 100])
        if wager > player.balance:
            break
            
        s1, s2, s3 = random.choice(symbol_names), random.choice(symbol_names), random.choice(symbol_names)
        
        multiplier = 0
        combo = (s1, s2, s3)
        bar_count = sum(s in bars for s in combo)
        
        if combo in paytable: multiplier = paytable[combo]
        elif bar_count == 3: multiplier = 10
        elif [s1, s2, s3].count('3xbar') == 2: multiplier = 8
        elif [s1, s2, s3].count('2xbar') == 2: multiplier = 5
        elif [s1, s2, s3].count('bar') == 2: multiplier = 3
        elif s1 == 'cherries' and s2 == 'cherries': multiplier = 2
        elif s1 == 'cherries': multiplier = 1
        
        payout = wager * multiplier
        player.record_game(wager, payout)
        
    return player.stats, player.history