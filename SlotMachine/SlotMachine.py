from SlotMachine_Functions import spinRoller, symbolCheck, place_bet, symbols
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

playerMoney = 1000

betPlaced = False
bet = 0
currentBet = 0

playing = True
playing = 'y'

symbol1 = 'empty'
symbol2 = 'empty'
symbol3 = 'empty'

symbol_images = {}

def main():

    print("\n --- To place last placed bet, just hit \"Enter\" when asked for a bet.")
    print(" --- To quit the game, type \"x\" in the betting field and then hit \"Enter\".")

    while (playing == 'y'):

        print("\n| ", symbol1, " | ", symbol2, " | ", symbol3, " |\n")

        result = (bet * symbolCheck(symbol1, symbol2, symbol3))

        if (result <= 0):
            print(f"\n --- You Lost ${bet}! ---")
        else:
            print(f"\n +++ You won ${result}!!!!! +++")
            playerMoney += result

        print(f"\n === You now have: ${playerMoney}")
        
        playing = 'y'

def load_images():
    for symbol, path in symbols.items():
        try:
            pil_img = Image.open(path)
            pil_img = pil_img.resize((150, 150))      # Adjust size to your preference
            symbol_images[symbol] = ImageTk.PhotoImage(pil_img)
        except Exception as e:
            print(f"Error loading image for {symbol}: {e}")
            # Optional fallback
            symbol_images[symbol] = None

def spin():
    symbol1 = spinRoller()
    symbol2 = spinRoller()
    symbol3 = spinRoller()

    print(f"\n| {symbol1} | {symbol2} | {symbol3} |")

    # Update the three reels
    labels_Reels[0].config(image=symbol_images[symbol1])
    labels_Reels[1].config(image=symbol_images[symbol2])
    labels_Reels[2].config(image=symbol_images[symbol3])

    # Critical: Keep strong reference to the images
    labels_Reels[0].image = symbol_images[symbol1]
    labels_Reels[1].image = symbol_images[symbol2]
    labels_Reels[2].image = symbol_images[symbol3]


#GUI - Root Window
root = tk.Tk()
root.title("Classic Slots")
root.geometry("540x540")

#GUI - Frame: Slots Title - Root(row=0,col=0)

frame_SlotsTitle = ttk.Frame(root)
frame_SlotsTitle.grid(row=0, column=0)

#GUI - Frame: Paytable - Root(row=1,col=0)

frame_PayTable = ttk.Frame(root)
frame_PayTable.grid(row=1, column=0)

#GUI - Frame: Slot Reels (row=2,col=0)

load_images()

labels_Reels = []

frame_Reels = ttk.Frame(root)
frame_Reels.grid(row=2, column=0)

for i in range(3):
    label = tk.Label(frame_Reels, image=symbol_images.get('seven'),   # Start with 7 as placeholder
                                             bd=4, relief="sunken")
    label.grid(row=0, column=i, padx=15, pady=10)
    labels_Reels.append(label)
    
    # Keep reference so image doesn't disappear
    label.image = symbol_images.get('seven')

#GUI - Frame: Betting Interface - Root(row=3,col=0)

frame_BetArea = ttk.Frame(root)
frame_BetArea.grid(row=3, column=0)

bet_Label = ttk.Label(frame_BetArea, text="Bet Amount:")
bet_Entry = ttk.Entry(frame_BetArea, textvariable=currentBet, width=10)
bet_Entry.grid(row=0, column=1)

button_PlaceBet=ttk.Button(frame_BetArea, text="Place Bet", command=place_bet)
button_PlaceBet.grid(row=1, column=0)

#GUI - Frame: Spin Lever - Root(row=3,col=1)

button_Spin = ttk.Button(root, text="Pull Lever", command=spin, style="big.TButton")
button_Spin.grid(row=3, column=1)

#GUI - Frame: Win/Loss Tracker - Root(row=4,col=0)

frame_WinLossTracker = ttk.Frame(root)
frame_WinLossTracker.grid(row=4, column=0)

root.mainloop()