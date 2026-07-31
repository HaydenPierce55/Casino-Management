import random
from pathlib import Path

# DIRECTORIES - All directories
DIR_SCRIPT = Path(__file__).parent.resolve()
DIR_ASSETS = DIR_SCRIPT / "Assets"
DIR_GUI = DIR_ASSETS / "GUI"
DIR_SYMBOLS = DIR_GUI / "Symbols"

# SYMBOLS - All symbols and their file path directories
symbols = {'seven': DIR_SYMBOLS / 'seven.png',
           '3xbar': DIR_SYMBOLS / '3xbar.png',
           '2xbar': DIR_SYMBOLS / '2xbar.png',
           'bar': DIR_SYMBOLS / 'bar.png',
           'bell': DIR_SYMBOLS / 'bell.png',
           'watermelon': DIR_SYMBOLS / 'watermelon.png',
           'grapes': DIR_SYMBOLS / 'grapes.png',
           'lemon': DIR_SYMBOLS / 'lemon.png',
           'cherries': DIR_SYMBOLS / 'cherry.png'
           }

# Bars have an additional table for other cases not in Paytable
bars = ['3xbar','2xbar','bar']

# PAYTABLE - All valid combos
paytable = {
    ('seven', 'seven', 'seven'): 100,
    ('3xbar', '3xbar', '3xbar'): 75,
    ('2xbar', '2xbar', '2xbar'): 50,
    ('bar', 'bar', 'bar'): 25,
    ('bell', 'bell', 'bell'): 15,
   # Any 3 mixed bars: 10
   # 2 3xBars: 8,
    ('watermelon', 'watermelon', 'watermelon'): 8,
    ('grapes', 'grapes', 'grapes'): 6,
   # 2 2xBars: 5,
    ('lemon', 'lemon', 'lemon'): 4,
    ('cherries', 'cherries', 'cherries'): 3
   # 2 Bars: 3,
   # First Two Cherries: 2,
   # symbol1 = cherries: 1
}

def spinRoller():                                   # Spins each Roller / Reel to get a random symbol
    print("--- Spinning Roller ---")

    # Return a random symbol from the list of symbols
    return random.choice(list(symbols.keys()))

def symbolCheck(symbol1, symbol2, symbol3):         # Check if the rolled symbols are winners, if so then return that multiplier

    multiplier = 0
    combo = (symbol1, symbol2, symbol3)
    bar_count = sum(s in bars for s in (symbol1, symbol2, symbol3))

    # Combo in Paytable ()
    if combo in paytable:
        multiplier = paytable[combo]
        print(f"\n +++ 3 {symbol1}'s of a kind! +++")

    # If combo is NOT in paytable, check the rest of the valid combos:
    
    # Any 3 Bars
    elif bar_count == 3:
        multiplier = 10
        print("\n +++ 3 of any Bars! +++")

    # 2 of 3xBars
    elif [symbol1, symbol2, symbol3].count('3xbar') == 2:
        multiplier = 8
        print("\n +++ Two 3x Bars! +++")

    # 2 of 2xBars
    elif [symbol1, symbol2, symbol3].count('2xbar') == 2:
        multiplier = 5
        print("\n +++ Two 2x Bars! +++")

    # 2 Bars
    elif [symbol1, symbol2, symbol3].count('bar') == 2:
        multiplier = 3
        print("\n +++ Two Bars! +++")

    # First 2 slots are cherries
    elif symbol1 == 'cherries' and symbol2 == 'cherries':
        multiplier = 2
        print("\n +++ First Two Cherries! +++")

    # First slot is cherries
    elif symbol1 == 'cherries':
        multiplier = 1
        print("\n === First slot is cherries! === \n Your bet has been returned!")

    # Multiplier Check
    if multiplier > 1:
        print(f" That's a {multiplier}X return on your bet!")
    elif multiplier == 1:
        pass
    else:
        print("\n\nNo matches! :(")

    return multiplier