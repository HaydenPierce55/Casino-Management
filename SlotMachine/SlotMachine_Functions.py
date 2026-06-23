import random
from pathlib import Path

DIR_SCRIPT = Path(__file__).parent.resolve()
DIR_ASSETS = DIR_SCRIPT / "Assets"
DIR_GUI = DIR_ASSETS / "GUI"
DIR_SYMBOLS = DIR_GUI / "Symbols"

symbols = {'seven': DIR_SYMBOLS / 'seven.png',
           '3xbar': DIR_SYMBOLS / '3xbar.png',
           '2xbar': DIR_SYMBOLS / '2xbar.png',
           'bar': DIR_SYMBOLS / 'bar.png',
           'bell': DIR_SYMBOLS / 'bell.png',
           'watermelon': DIR_SYMBOLS / 'watermelon.png',
           'grapes': DIR_SYMBOLS / 'grapes.png',
           'lemon': DIR_SYMBOLS / 'lemon.png',
           'cherries': DIR_SYMBOLS / 'cherry.png'}

bars = ['3xbar','2xbar','bar']

paytable = {
    ('7', '7', '7'): 100,
    ('3xbar', '3xbar', '3xbar'): 75,
    ('2xbar', '2xbar', '2xbar'): 50,
    ('bar', 'bar', 'bar'): 25,
   #Any 3 mixed bars: 10
    ('bell', 'bell', 'bell'): 15,
    ('watermelon', 'watermelon', 'watermelon'): 8,
    ('grapes', 'grapes', 'grapes'): 6,
    ('lemon', 'lemon', 'lemon'): 4,
    ('cherries', 'cherries', 'cherries'): 3
   #First Two Cherries: 2,
   #symbol1 = cherries: 1
}

def place_bet(in_Bet):
    betPlaced = False
    bet = int(in_Bet)

    while (not betPlaced):

        if (bet > playerMoney):
            print("You don't have that much money! Place a lower bet!")
            betPlaced = False
        elif (bet == 0):
            print("You can't place a bet of $0! Place a higher bet!")
            betPlaced = False
        elif (bet < 0):
            print("You can't place a negative bet! Place a higher bet!")
            betPlaced = False
        else:
            print("\nYour bet has been placed!\n")
            playerMoney = playerMoney - bet
            lastBet = bet
            betPlaced = True

def spinRoller():
    print("--- Spinning Roller ---")
    return random.choice(list(symbols.keys()))

def symbolCheck(symbol1, symbol2, symbol3):

    multiplier = 0
    combo = (symbol1, symbol2, symbol3)
    bar_count = sum(s in bars for s in (symbol1, symbol2, symbol3))

    if combo in paytable:
        multiplier = paytable[combo]
        print(f"\n +++ 3 {symbol1}'s of a kind! +++")

    elif bar_count == 3:
        multiplier = 10
        print("\n +++ 3 of any Bars! +++")

    elif [symbol1, symbol2, symbol3].count('3xbar') == 2:
        multiplier = 8
        print("\n +++ Two 3x Bars! +++")

    elif [symbol1, symbol2, symbol3].count('2xbar') == 2:
        multiplier = 5
        print("\n +++ Two 2x Bars! +++")

    elif [symbol1, symbol2, symbol3].count('bar') == 2:
        multiplier = 3
        print("\n +++ Two Bars! +++")

    elif symbol1 == 'cherries' and symbol2 == 'cherries':
        multiplier = 2
        print("\n +++ First Two Cherries! +++")

    elif symbol1 == 'cherries':
        multiplier = 1
        print("\n === First slot is cherries! === \n Your bet has been returned!")

    if multiplier > 1:
        print(f" That's a {multiplier}X return on your bet!")
    elif multiplier == 1:
        pass
    else:
        print("\n\nTough luck, chuddy! No matches! :(")

    return multiplier