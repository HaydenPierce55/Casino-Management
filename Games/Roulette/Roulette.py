import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import time
import random
import glob
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))



#____________________________________________________________________________________________________
# SECTION 1: Player Class Definition

class Player:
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
# SECTION 2: Roulette Game Class Definition

class RouletteGameFrame(tk.Frame):
    target_state = 'zoomed'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.configure(bg="#4AB62C")

        initial_balance = float(getattr(self.master, 'user_balance', 500))
        self.player = Player(initial_balance)

        self.current_betting = 0
        self.betsPlaced = []
        for i in range(39):
            self.betsPlaced.append(0)

        self.wheel_labels = []
        self.wheel_images = []

        # Return to hub button
        return_button = tk.Button(self, text="Return to Hub", bg="#ffcccc", width=15, height=2, command=self.on_closing)
        return_button.place(x=800, y=10, anchor="nw")

        login_button = tk.Button(self, text="Spin the wheel", width=30, height=4, command=lambda: self.spin_whell())
        login_button.place(x=24, y=10, anchor="nw")

        # Load wheel images from this directory
        Wheel_paths = glob.glob(os.path.join(BASE_DIR, '*.png'))

        for index, image_path in enumerate(Wheel_paths):
            if "Wheel" in image_path or "betting_table" in image_path:
                continue
            try:
                pil_image = Image.open(image_path)
                pil_image = pil_image.resize((222, 222))
                tk_image = ImageTk.PhotoImage(pil_image)

                wheel_label = tk.Label(self, image=tk_image, borderwidth=0, highlightthickness=0)
                wheel_label.place(x=20, y=150, anchor="nw")

                self.wheel_labels.append(wheel_label)
                self.wheel_images.append(tk_image)
                self.wheel_labels[-1].place_forget()
            except Exception:
                pass

        try:
            pil_image = Image.open(os.path.join(BASE_DIR, "Wheel.png"))
            pil_image = pil_image.resize((222, 222))
            tk_image = ImageTk.PhotoImage(pil_image)
            wheel_label = tk.Label(self, image=tk_image, borderwidth=0, highlightthickness=0)
            wheel_label.place(x=20, y=150, anchor="nw")
            self.first_wheel_image = tk_image 
        except Exception as e:
            print(e)

        try:
            pil_table_image = Image.open(os.path.join(BASE_DIR, "betting_table.png"))
            pil_table_image = pil_table_image.resize((111, 378))
            tk_table_image = ImageTk.PhotoImage(pil_table_image)
            table_label = tk.Label(self, image=tk_table_image, borderwidth=0, highlightthickness=0)
            table_label.place(x=300, y=100, anchor="nw")
            self.table_image = tk_table_image 
        except Exception as e:
            print(e)

        #+ button
        button_p = tk.Button(self, text="+", width=10, height=2, command=lambda: self.bet(self.current_betting))
        button_p.place(x=450, y=10, anchor="nw")

        #- button
        button_n = tk.Button(self, text="-", width=10, height=2, command=lambda: self.bet_subtract(self.current_betting))
        button_n.place(x=550, y=10, anchor="nw")

        #current betting lable
        self.label_bet = tk.Label(self, text="bet: " + str(self.current_betting + 1), fg="black", font=("Arial", 11, "bold"))
        self.label_bet.place(x=450, y=60, anchor="nw")

        self.label_amount = tk.Label(self, text="amount: " + str(self.betsPlaced[self.current_betting]), fg="black", font=("Arial", 11, "bold"))
        self.label_amount.place(x=550, y=60, anchor="nw")

        #post spin lables
        self.label_spin = tk.Label(self, text="spin: " + str(self.current_betting + 1), font=("Arial", 14, "bold"), bg="#4AB62C", fg="black")
        self.label_spin.place(x=20, y=400, anchor="nw")

        self.label_winnings = tk.Label(self, text="winnings: " + str(self.betsPlaced[self.current_betting]), font=("Arial", 14, "bold"), bg="#4AB62C", fg="black")
        self.label_winnings.place(x=20, y=440, anchor="nw")

        # Live Balance label
        self.label_balance = tk.Label(self, text="Wallet: $" + str(self.player.balance), bg="#4AB62C", fg="black", font=("Arial", 21, "bold"))
        self.label_balance.place(x=20, y=100, anchor="nw")

        #instructions lable
        label_info = tk.Label(self, text="Select a bet, then add or subtract from the bet with the + or -", font=("Arial", 11, "bold"), bg="#4AB62C", fg="black")
        label_info.place(x=450, y=100, anchor="nw")

        #instructions lable
        label_info_2 = tk.Label(self, text="When all bets are placed, spin the wheel. Red and black is x2, green and number is x36", font=("Arial", 11, "bold"), bg="#4AB62C", fg="black")
        label_info_2.place(x=450, y=120, anchor="nw")

        #bet buttons
        button_black = tk.Button(self, text="black", width=9, height=2, command=lambda: self.change_current_betting(36))
        button_black.place(x=450, y=160, anchor="nw")

        button_red = tk.Button(self, text="red", width=9, height=2, command=lambda: self.change_current_betting(37))
        button_red.place(x=530, y=160, anchor="nw")

        button_green = tk.Button(self, text="green", width=9, height=2, command=lambda: self.change_current_betting(38))
        button_green.place(x=610, y=160, anchor="nw")

        num_list = []
        for i in range(36):
            num_list.append(i)

        #creating the buttons
        for row in range(9):
            for collom in range(4):
                if not num_list:
                    break
                val = num_list[0]
                
                def action(x = val): 
                    self.change_current_betting(x)
                
                # create the buttons 
                button_num = tk.Button(self, text = 1+val, width=6, height=1, command = action)
                button_num.place(x=450 + 60*collom, y=210 + 35*row, anchor="nw")

                num_list.pop(0)



    def spin_whell(self):
        total_bet = 0
        for i in self.betsPlaced:
            total_bet += i

        if total_bet > self.player.balance:
            print("not enuth balance")
            # reset current bets
            self.betsPlaced.clear()
            for i in range(39):
                self.betsPlaced.append(0)
            self.label_amount.config(text="amount: 0")
            return

        if total_bet == 0:
            return

        #self.anamation()

        print ("spining the wheel")
        print(self.betsPlaced)
        spin = (random.randrange(0, 37, 1))
        winnings = 0

        print ("The ball landed on" , spin+1)

        #red
        if (spin % 2 == 0 and self.betsPlaced[37] != 0):
            print ("you won 2x")
            winnings += self.betsPlaced[37]*2

        #black
        if (spin % 2 == 1 and self.betsPlaced[36] != 0 and spin != 36):
            print ("you won 2x")
            winnings += self.betsPlaced[36]*2

        #green
        if ((spin == 36 and self.betsPlaced[38] != 0)):
            print ("you won 36x")
            winnings += self.betsPlaced[38]*36

        #number
        if (spin < 36 and self.betsPlaced[spin] != 0):
            print ("you won 36x")
            winnings += self.betsPlaced[spin]*36

        self.player.record_game(total_bet, winnings)

        self.label_amount.config(text="amount: 0")
        if (spin == 36):
            self.label_spin.config(text="spin: " + str("Green (0)"))
        else:
            self.label_spin.config(text="spin: " + str(spin+1))
        
        self.label_winnings.config(text="winnings: " + str(winnings))
        self.label_balance.config(text="Wallet: $" + str(self.player.balance))

        self.betsPlaced.clear()
        for i in range(39):
            self.betsPlaced.append(0)



    def change_current_betting(self, x):
        self.current_betting = x
        self.label_bet['text'] = "bet: " + str(self.current_betting + 1)
        self.label_amount.config(text="amount: " + str(self.betsPlaced[self.current_betting]))

        if (self.current_betting == 36):
            self.label_bet.config(text="bet: " + "black")
        elif (self.current_betting == 37):
            self.label_bet.config(text="bet: " + "red")
        elif (self.current_betting == 38):
            self.label_bet.config(text="bet: " + "green")



    def bet(self, x):
        self.betsPlaced[x] += 5
        print ("bet placed")
        self.label_amount.config(text="amount: " + str(self.betsPlaced[self.current_betting]))



    def bet_subtract(self, x):
        if(self.betsPlaced[x] != 0):
            self.betsPlaced[x] -= 5
            print ("bet placed")
            self.label_amount.config(text="amount: " + str(self.betsPlaced[self.current_betting]))



    # anamation is not used in this current version (it doesn't look very good)
    def anamation(self):
        i = 0
        j = 0
        while j < 60:
            if i < len(self.wheel_labels):
                self.wheel_labels[i].place_forget()

            if i == 47:
                i = 0
            
            time.sleep(0.1)
            i += 1
            j += 1

            if i < len(self.wheel_labels):
                self.wheel_labels[i].place(x=20, y=150, anchor="nw")
            self.update()



    def on_closing(self):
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
                    getattr(self.master, 'current_user', 'Guest'), "Roulette", self.player.stats["total_rounds_played"], 
                    self.player.stats["total_wagered"], self.player.stats["total_payout"], 
                    self.player.stats["total_net_profit"], self.player.stats["peak_balance"], self.player.balance
                ))
                
                session_id = cursor.lastrowid
                
                for rd in self.player.history:
                    cursor.execute("""
                        INSERT INTO ROULETTE_ROUNDS (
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

        if hasattr(self.master, 'user_balance'):
            self.master.user_balance = self.player.balance
            self.master.return_to_hub()
        else:
            self.master.destroy()



def simulate_roulette_rounds(rounds=100, starting_balance=1000):
    player = Player(starting_balance)
    
    for _ in range(rounds):
        betsPlaced = [0] * 39
        num_bets = random.randint(1, 4) 
        
        for _ in range(num_bets):
            idx = random.randint(0, 38)
            betsPlaced[idx] += random.choice([5, 10, 20])
            
        total_bet = sum(betsPlaced)
        if total_bet > player.balance:
            break
            
        spin = random.randrange(0, 37, 1)
        winnings = 0

        if (spin % 2 == 1 and betsPlaced[37] != 0): winnings += betsPlaced[37] * 2
        if (spin % 2 == 0 and betsPlaced[36] != 0 and spin != 36): winnings += betsPlaced[36] * 2
        if (spin == 36 and betsPlaced[38] != 0): winnings += betsPlaced[38] * 36
        if (spin < 36 and betsPlaced[spin] != 0): winnings += betsPlaced[spin] * 36

        player.record_game(total_bet, winnings)
        
    return player.stats, player.history