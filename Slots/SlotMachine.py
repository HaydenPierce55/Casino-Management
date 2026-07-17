from SlotMachine_Functions import spinRoller, symbolCheck, symbols, DIR_GUI
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
#import playsound3
import data

class SlotMachine:
    def __init__(self, in_player_money):

        # ===== GUI - Root Window =====

        self.root = tk.Tk()
        self.root.title("Classic Slots")
        self.root.geometry("640x540")
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)



        # ===== Variables =====

        self.player_money = tk.IntVar(value=in_player_money)
        self.current_bet = tk.IntVar(value="")
        self.status = tk.StringVar(value="Enter a bet, then commit it to start playing!")

        self.bet_placed = False
        self.symbol_images = {}
        self.labels_Reels = []
        self.last_win = tk.StringVar(value="You have not won anything yet!")

        self.load_images()
        self.create_gui()



    def load_images(self):
        for symbol, path in symbols.items():
            try:
                pil_img = Image.open(path)
                pil_img = pil_img.resize((100, 100))      # Adjust size to your preference
                self.symbol_images[symbol] = ImageTk.PhotoImage(pil_img)
            except Exception as e:
                print(f"Error loading image for {symbol}: {e}")
                # Optional fallback
                self.symbol_images[symbol] = None



    def create_gui(self):

     # Main Window
        frame_main = ttk.Frame(self.root)
        frame_main.grid(row=0, column=0)



     # ===== GUI - Frame: Slots Title - Root(row=0,col=0) =====

        frame_SlotsTitle = ttk.Frame(frame_main)
        frame_SlotsTitle.grid(row=0, column=0)



     # ===== GUI - Frame: Paytable - Root(row=1,col=0) =====

        frame_TopInfo = ttk.Frame(frame_main)
        frame_TopInfo.grid(row=1, column=0, sticky="w")

        #Paytable Image
        paytable_path = DIR_GUI / "Paytable.png"
        paytable_pil_img = Image.open(paytable_path)

        paytable_img_scale = 0.20
        paytable_img_width = int(paytable_pil_img.width * paytable_img_scale)
        paytable_img_height = int(paytable_pil_img.height * paytable_img_scale)

        paytable_pil_img = paytable_pil_img.resize((paytable_img_width, paytable_img_height))
        self.paytable_img = ImageTk.PhotoImage(paytable_pil_img)

        label_paytable = ttk.Label(frame_TopInfo, image=self.paytable_img, relief="solid", padding=10)
        label_paytable.grid(row=0, column=0, sticky="we")

        # Player Balance
        frame_balance = ttk.Frame(frame_TopInfo)
        frame_balance.grid(row=1, column=0, sticky="WE")

        ttk.Label(frame_balance, text="Balance: $", 
                font=("Arial", 14, "bold")).grid(row=1, column=0, sticky="w", padx=5)

        balance_label = ttk.Label(frame_balance, textvariable=self.player_money, 
                                font=("Arial", 14, "bold"))
        balance_label.grid(row=1, column=1, sticky="w")

        # DATA - Record Player's Starting Balance
        data.starting_money = self.player_money.get()



     # ===== GUI - Frame: Slot Reels (row=2,col=0) =====

        self.load_images()

        frame_Reels = ttk.Frame(frame_main)
        frame_Reels.grid(row=2, column=0)

        for i in range(3):
            label = tk.Label(frame_Reels, image=self.symbol_images.get('seven'),   # Starts with 7 as placeholder
                                                    bd=4, relief="sunken")
            label.grid(row=0, column=i, padx=15, pady=10)
            self.labels_Reels.append(label)
            
            # Keep reference so image doesn't disappear
            label.image = self.symbol_images.get('seven')



     # ===== GUI - Frame: Betting Interface - Root(row=3,col=0) =====

        frame_BetArea = ttk.Frame(frame_main)
        frame_BetArea.grid(row=3, column=0)

        ttk.Label(frame_BetArea, text="Current Bet: $", font=("Arial", 14, "bold")).grid(row=0, column=0, pady=5)

        label_Bet = ttk.Label(frame_BetArea, textvariable=self.current_bet, font=("Arial", 14, "bold"))
        label_Bet.grid(row=0, column=1)

        frame_Bet = ttk.Frame(frame_BetArea)
        frame_Bet.grid(row=1, column=0)
        label_Bet = ttk.Label(frame_Bet, text="Bet:")
        label_Bet.grid(row=0, column=0)
        self.entry_Bet = ttk.Entry(frame_Bet, textvariable=self.current_bet, width=10)
        self.entry_Bet.grid(row=0, column=1)

        button_PlaceBet = ttk.Button(frame_BetArea, text="Place Bet", command=self.place_bet)
        button_PlaceBet.grid(row=2, column=0, pady=5)



     # ===== GUI - Frame: Spin Lever - Root(row=3,col=1) =====

        button_Spin = ttk.Button(frame_main, text="Pull Lever", command=self.spin, style="big.TButton")
        #button_Spin.bind("<space>")     <--- Bind <Space> to spin()
        button_Spin.grid(row=3, column=1)



     # ===== GUI - Frame: Win/Loss Tracker - Root(row=4,col=0) =====

        frame_Notifs = ttk.Frame(frame_main)
        frame_Notifs.grid(row=4, column=0)

        label_Noti = ttk.Label(frame_Notifs, textvariable=self.status, font=('Arial', 11, "bold"))
        label_Noti.grid(row=0, column=0, pady=5)

        label_LastWin = ttk.Label(frame_Notifs, textvariable=self.last_win, font=("Arial", 12))
        label_LastWin.grid(row=1, column=0)



    def place_bet(self):
        try:
            new_bet = self.current_bet.get()
            
            if new_bet == 0:
                messagebox.showerror("Bet can not bet $0", "Please enter a bet higher than $0!")
                return
            elif new_bet < 0:
                messagebox.showerror("Negative bet entered!", "Please enter a positive bet!")
                return
            elif new_bet > self.player_money.get():
                messagebox.showerror("Bet is too big!", "You don't have enough! Please place a smaller bet!")
                return
            
            self.bet_placed = True
            self.status.set(f"Bet committed: ${new_bet}")
        
        except:
            messagebox.showerror("Invalid Input", "Please enter a valid bet!")



    def spin(self):
        # DATA - Record current bet to total money spent
        data.money_spent += self.current_bet.get()

        if not self.bet_placed:
            messagebox.showerror("No Bet", "Please place a bet first!")
            return
        
        bet = self.current_bet.get()
        if bet > self.player_money.get():
            messagebox.showerror("Not enough money!", "You will go into debt! Get more money first!")
            return
        elif bet <= 0:
            messagebox.showerror("Bet too low!", "You Your bet is too low!")
            return
        
        # Spin Randomly for the 3 symbols
        symbol1 = spinRoller()
        symbol2 = spinRoller()
        symbol3 = spinRoller()

        print(f"[ {symbol1} | {symbol2} | {symbol3} ]")

        # Update the 3 reels
        self.labels_Reels[0].config(image=self.symbol_images[symbol1])
        self.labels_Reels[1].config(image=self.symbol_images[symbol2])
        self.labels_Reels[2].config(image=self.symbol_images[symbol3])

        # Keep reference to the images
        self.labels_Reels[0].image = self.symbol_images[symbol1]
        self.labels_Reels[1].image = self.symbol_images[symbol2]
        self.labels_Reels[2].image = self.symbol_images[symbol3]

        # Check if the player has won anything
        multiplier = symbolCheck(symbol1, symbol2, symbol3)

        # Calculate new balance
        winnings = bet * multiplier
        new_balance = self.player_money.get() - bet + winnings

        # Set new balance
        self.player_money.set(new_balance)

        if multiplier > 1:
            self.status.set(f"+++ You won! +${winnings} +++")
            self.last_win.set(f"Last Win: ${winnings} ({multiplier}x)")

            # DATA - Increment Games Won
            data.games_won = data.games_won + 1

        elif multiplier == 1:
            self.status.set("=== Bet Returned === ")

            # DATA - Increment Gamnes Even
            data.games_even = data.games_even + 1

        else:
            self.status.set("--- No win this time ---")

            # DATA - Increment Games Lost
            data.games_lost = data.games_lost + 1

        # DATA - Increment Games Played
        data.games_played += 1

        data.print_data()


    def run(self):  
        self.root.mainloop()



    # Function when, on window closed:
        # Gets



if __name__ == "__main__":
    game = SlotMachine(100)
    game.run()