from SlotMachine_Functions import spinRoller, symbolCheck, symbols
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import Data

betPlaced = False

playing = True

symbol1 = 'empty'
symbol2 = 'empty'
symbol3 = 'empty'

symbol_images = {}

def load_images():
    for symbol, path in symbols.items():
        try:
            pil_img = Image.open(path)
            pil_img = pil_img.resize((100, 100))      # Adjust size to your preference
            symbol_images[symbol] = ImageTk.PhotoImage(pil_img)
        except Exception as e:
            print(f"Error loading image for {symbol}: {e}")
            # Optional fallback
            symbol_images[symbol] = None

def place_bet():
    global betPlaced

    newBet = int(entry_Bet.get())
    print(f"Placing bet: ${newBet}...")
    
    if (newBet <= playerMoney_var.get()) & (newBet > 0):
        currentBet_var.set(newBet)
        betPlaced = True
    elif newBet == 0:
        betPlaced = False
        messagebox.showerror("Bet can not bet $0", "Please enter a bet higher than $0!")
    elif newBet < 0:
        betPlaced = False
        messagebox.showerror("Negative bet entered!", "Please enter a positive bet!")
    elif newBet > playerMoney_var.get():
        betPlaced = False
        messagebox.showerror("Bet is too big!", "You don't have enough! Please place a smaller bet!")
    else:
        betPlaced = False
        messagebox.showerror("Invalid Bet!", "Please enter a valid bet!")

def spin():
    global playerMoney_var, currentBet_var
    if betPlaced:
        if (playerMoney_var.get() > 0) & (currentBet_var.get() <= playerMoney_var.get()):
            # Spin Randomly for the 3 symbols
            symbol1 = spinRoller()
            symbol2 = spinRoller()
            symbol3 = spinRoller()

            # Update the 3 reels
            labels_Reels[0].config(image=symbol_images[symbol1])
            labels_Reels[1].config(image=symbol_images[symbol2])
            labels_Reels[2].config(image=symbol_images[symbol3])

            # Keep reference to the images
            labels_Reels[0].image = symbol_images[symbol1]
            labels_Reels[1].image = symbol_images[symbol2]
            labels_Reels[2].image = symbol_images[symbol3]

            # Check if the player has won anything
            multiplier = symbolCheck(symbol1, symbol2, symbol3)

            # Calculate new balance
            winnings = currentBet_var.get() * multiplier
            new_balance = playerMoney_var.get() - currentBet_var.get() + winnings
            playerMoney_var.set(new_balance)

            if multiplier > 1:
                last_win_var.set(f"Last Win: ${winnings} ({multiplier}x)")
                status_var.set(f"+++ You won! +${winnings} +++")
            elif multiplier == 1:
                status_var.set("=== Bet Returned === ")
            else:
                status_var.set("--- No win this time... ---")

            # DATA - Increment Games Played
            Data.games_played += 1
        else:
            messagebox.showerror("Not enough money!", "You will go into debt! Get more money first!")
    else:
            messagebox.showerror("No bet entered!", "Please enter a bet first!")

# ===== GUI - Root Window =====
root = tk.Tk()
root.title("Classic Slots")
root.geometry("540x540")

playerMoney_var = tk.IntVar(value=1000)

root.rowconfigure(0, weight=1)
root.columnconfigure(0, weight=1)

frame_Root = tk.Frame()
frame_Root.grid(row=0, column=0, sticky="")

# ===== GUI - Frame: Slots Title - Root(row=0,col=0) =====

frame_SlotsTitle = ttk.Frame(frame_Root)
frame_SlotsTitle.grid(row=0, column=0)

# ===== GUI - Frame: Paytable - Root(row=1,col=0) =====

frame_TopInfo = ttk.Frame(frame_Root)
frame_TopInfo.grid(row=1, column=0, sticky="w")

ttk.Label(frame_TopInfo, text="Balance: $", 
          font=("Arial", 14, "bold")).pack(side="left")

balance_label = ttk.Label(frame_TopInfo, textvariable=playerMoney_var, 
                         font=("Arial", 14, "bold"))
balance_label.pack(side="left")

# ===== GUI - Frame: Slot Reels (row=2,col=0) =====

load_images()

labels_Reels = []

frame_Reels = ttk.Frame(frame_Root)
frame_Reels.grid(row=2, column=0)

for i in range(3):
    label = tk.Label(frame_Reels, image=symbol_images.get('seven'),   # Starts with 7 as placeholder
                                             bd=4, relief="sunken")
    label.grid(row=0, column=i, padx=15, pady=10)
    labels_Reels.append(label)
    
    # Keep reference so image doesn't disappear
    label.image = symbol_images.get('seven')

# ===== GUI - Frame: Betting Interface - Root(row=3,col=0) =====

currentBet_var = tk.IntVar(value=0)

frame_BetArea = ttk.Frame(frame_Root)
frame_BetArea.grid(row=3, column=0)

ttk.Label(frame_BetArea, text="Current Bet: $", font=("Arial", 14, "bold")).grid(row=0, column=0, pady=5)

label_Bet = ttk.Label(frame_BetArea, textvariable=currentBet_var, font=("Arial", 14, "bold"))
label_Bet.grid(row=0, column=1)

frame_Bet = ttk.Frame(frame_BetArea)
frame_Bet.grid(row=1, column=0)
label_Bet = ttk.Label(frame_Bet, text="Bet:")
label_Bet.grid(row=0, column=0)
entry_Bet = ttk.Entry(frame_Bet, width=10)
entry_Bet.grid(row=0, column=1)

button_PlaceBet = ttk.Button(frame_BetArea, text="Place Bet", command=place_bet)
#button_PlaceBet.bind("<return>")   <--- Bind <Return> to place_bet()
button_PlaceBet.grid(row=2, column=0, pady=5)

# ===== GUI - Frame: Spin Lever - Root(row=3,col=1) =====

button_Spin = ttk.Button(frame_Root, text="Pull Lever", command=spin, style="big.TButton")
#button_Spin.bind("<space>")     <--- Bind <Space> to spin()
button_Spin.grid(row=3, column=1)

# ===== GUI - Frame: Win/Loss Tracker - Root(row=4,col=0) =====

status_var = tk.StringVar(value="Enter a bet, then commit it to start playing!")
last_win_var = tk.StringVar(value="")

frame_Notifs = ttk.Frame(frame_Root)
frame_Notifs.grid(row=4, column=0)

label_Noti = ttk.Label(frame_Notifs, textvariable=status_var, font=('Arial', 11, "bold"))
label_Noti.grid(row=0, column=0, pady=5)

label_LastWin = ttk.Label(frame_Notifs, textvariable=last_win_var, font=("Arial", 12))
label_LastWin.grid(row=1, column=0)

root.mainloop()