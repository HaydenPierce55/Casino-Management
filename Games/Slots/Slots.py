from Games.Slots.Slots_Functions import spinRoller, symbolCheck, symbols, paytable, bars, DIR_GUI
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sqlite3
import random
from stats import Player



class SlotsGameFrame(tk.Frame):
    target_state = 'zoomed'

    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # Initialize the player session using the main app's balance
        initial_balance = float(getattr(self.master, 'user_balance', 1000))
        self.player = Player(initial_balance)
        self.player_money = tk.IntVar(value=int(self.player.balance))

        # tk Variables
        self.current_bet = tk.IntVar(value=0)
        self.status = tk.StringVar(value="Enter a bet, then commit it to start playing!")
        self.last_win = tk.StringVar(value="You have not won anything yet!")

        # Bet & Symbol Variables
        self.bet_placed = False
        self.symbol_images = {}
        self.labels_Reels = []
        self.input_bet = tk.StringVar(value="")

        # Pre-Load images and create main Slots GUI
        self.load_images()
        self.create_gui()



   
    def load_images(self):       # Initialize all images on program start
        for symbol, path in symbols.items():
            try:                                                            # Try loading each of the images defined at top
                pil_img = Image.open(path)
                pil_img = pil_img.resize((100, 100))
                self.symbol_images[symbol] = ImageTk.PhotoImage(pil_img)
            except Exception as e:                                          # If error occured loading image, print message
                print(f"Error loading image for {symbol}: {e}")
                self.symbol_images[symbol] = None



    def create_gui(self):       # Creates the main Slot Machine GUI

        self.columnconfigure(0, weight=1)


        # ===== Frame Title =====
        ttk.Label(self, text="CLASSIC SLOTS", font=("Arial", 18, "bold")).grid(row=0, column=0, pady=10)


        # ===== Top Info Frame (Balance & Paytable) =====
        frame_TopInfo = ttk.Frame(self)
        frame_TopInfo.grid(row=1, column=0, padx=20)

        # ----- Paytable Image w/ Scaling -----
        try:
            # Set Paytable image Path and Size, then convert to tk Image for use on labels
            paytable_path = DIR_GUI / "Paytable.png"
            paytable_pil_img = Image.open(paytable_path)
            scale = 0.20
            new_w = int(paytable_pil_img.width * scale)
            new_h = int(paytable_pil_img.height * scale)
            paytable_pil_img = paytable_pil_img.resize((new_w, new_h))
            self.paytable_img = ImageTk.PhotoImage(paytable_pil_img)

            # Create Paytable label and then add to grid
            ttk.Label(frame_TopInfo, image=self.paytable_img, relief="solid", padding=10).grid(row=0, column=0)

        except Exception as e:
            # If an error occurs loading the paytable, print message
            print("Paytable error:", e)

        # Show player's current balance
        frame_balance = ttk.Frame(frame_TopInfo)
        frame_balance.grid(row=1, column=0, sticky="w", pady=8)
        ttk.Label(frame_balance, text="Balance: $", font=("Arial", 14, "bold")).grid(row=0, column=0, sticky="w", padx=5)
        ttk.Label(frame_balance, textvariable=self.player_money, font=("Arial", 14, "bold")).grid(row=0, column=1, sticky="w")


        # ===== Slot Reels =====
        frame_Reels = ttk.Frame(self)                   # Frame: Reels
        frame_Reels.grid(row=2, column=0, pady=15)      # Put Reels Frame on grid
        for i in range(3):                              # Set up 3 Reels using a for loop

            # Create reels using labels, set the image, attach to grid, and then add it to the labels_reels variable to keep track of them
            label = tk.Label(frame_Reels, image=self.symbol_images.get('seven'), bd=4, relief="sunken")
            label.grid(row=0, column=i, padx=15, pady=10)
            self.labels_Reels.append(label)

            # Save image reference
            if 'seven' in self.symbol_images:
                label.image = self.symbol_images['seven']


        # ===== Betting Area =====
        frame_BetArea = ttk.Frame(self)
        frame_BetArea.grid(row=3, column=0, pady=10)

        # Current Bet tracking label
        ttk.Label(frame_BetArea, text="Current Bet: $", font=("Arial", 14, "bold")).grid(row=0, column=0, pady=5)
        ttk.Label(frame_BetArea, textvariable=self.current_bet, font=("Arial", 14, "bold"), width=8).grid(row=0, column=1)

        # Bet Entry section
        frame_Bet = ttk.Frame(frame_BetArea)
        frame_Bet.grid(row=1, column=0, columnspan=2)
        ttk.Label(frame_Bet, text="Bet: $").grid(row=0, column=0, padx=5)
        self.entry_Bet = ttk.Entry(frame_Bet, textvariable=self.input_bet, width=12)
        self.entry_Bet.grid(row=0, column=1, padx=5)

        # Place bet button
        ttk.Button(frame_BetArea, text="Place Bet", command=self.place_bet).grid(row=2, column=0, columnspan=2, pady=8)


        # ===== Spin Button =====      
        ttk.Button(self, text="Pull Lever", command=self.spin).grid(row=4, column=0, pady=15)


        # ===== Bottom Info (Status & last Win) =====
        frame_Notifs = ttk.Frame(self)
        frame_Notifs.grid(row=5, column=0, pady=10)

        # Status and Last-Win tracker labels
        ttk.Label(frame_Notifs, textvariable=self.status, font=('Arial', 11, "bold")).grid(row=0, column=0)
        ttk.Label(frame_Notifs, textvariable=self.last_win, font=("Arial", 12)).grid(row=1, column=0)


        # ===== Return to Hub Button =====
        ttk.Button(self, text="Return to Hub", command=self.return_to_hub).grid(row=6, column=0, pady=20)



    def place_bet(self):        # Sets the bet, if valid, for the next spin until changed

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

        # Set the image of each reel to the symbol it spun
        self.labels_Reels[0].config(image=self.symbol_images.get(symbol1))
        self.labels_Reels[1].config(image=self.symbol_images.get(symbol2))
        self.labels_Reels[2].config(image=self.symbol_images.get(symbol3))

        # Check for winnings. If so, calculate them.
        multiplier = symbolCheck(symbol1, symbol2, symbol3)
        winnings = bet * multiplier
        
        # Track stats
        self.player.record_game(bet, winnings)
        new_balance = self.player.balance

        # Set User's new balacne after win/loss
        self.player_money.set(int(new_balance))
        if hasattr(self.master, 'user_balance'):        # Set user balance in the main casino
            self.master.user_balance = new_balance

        # Calculate Multiplier
        if multiplier > 1:
            self.status.set(f"+++ You won! +${winnings} +++")
            self.last_win.set(f"Last Win: ${winnings} ({multiplier}x)")
        elif multiplier == 1:
            self.status.set("=== Bet Returned ===")
        else:
            self.status.set("--- No win this time ---")


   
    def return_to_hub(self):        # Return's Player to the main Casino window
        # Database Logging
        if self.player.history:
            try:
                conn = sqlite3.connect("Casino_Data.db")
                cursor = conn.cursor()

                # Add single round info to the per-session database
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
                
                # Add round info to the cumulative database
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



def simulate_slots_rounds(rounds=100, starting_balance=1000):       # Game simulation for data tracking
    # Starting variables
    player = Player(starting_balance)
    symbol_names = list(symbols.keys())

    # For X rounds, run this:
    for _ in range(rounds):
        wager = random.choice([5, 10, 20, 50, 100])
        if wager > player.balance:
            break
            
        # Choose random symbols
        s1, s2, s3 = random.choice(symbol_names), random.choice(symbol_names), random.choice(symbol_names)

        # Variable setup for calculations
        multiplier = 0
        combo = (s1, s2, s3)
        bar_count = sum(s in bars for s in combo)
        
        # Check paytable for any winnings
        if combo in paytable: multiplier = paytable[combo]
        elif bar_count == 3: multiplier = 10
        elif [s1, s2, s3].count('3xbar') == 2: multiplier = 8
        elif [s1, s2, s3].count('2xbar') == 2: multiplier = 5
        elif [s1, s2, s3].count('bar') == 2: multiplier = 3
        elif s1 == 'cherries' and s2 == 'cherries': multiplier = 2
        elif s1 == 'cherries': multiplier = 1

        # Set player's balance and then record game
        payout = wager * multiplier
        player.record_game(wager, payout)
        
    return player.stats, player.history