from SlotMachine_Functions import spinRoller, symbolCheck
import tkinter as tk

def main():

    playerMoney = 1000

    betPlaced = False
    bet = 0
    lastBet = 0

    playing = True
    playing = 'y'

    print("\n --- To place last placed bet, just hit \"Enter\" when asked for a bet.")
    print(" --- To quit the game, type \"x\" in the betting field and then hit \"Enter\".")

    while (playing == 'y'):

        betPlaced = False
        bet = 0

        while (not betPlaced):
            print(f"\nYou have: ${playerMoney}")
            print("\nHow much money would you like to place?")
            userInput = (input("Bet: $"))

            #Is user trying to input nothing? (Re-Place bet)
            if userInput == "" and lastBet > 0:
                bet = lastBet
            elif userInput == "":
                print("You must place a bet before you can re-place your bet!")
                continue
            elif userInput == "x":
                playing = 'n'
                break
            else:
                bet = int(userInput)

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

        symbol1 = spinRoller()
        symbol2 = spinRoller()
        symbol3 = spinRoller()

        print("\n| ", symbol1, " | ", symbol2, " | ", symbol3, " |\n")

        result = (bet * symbolCheck(symbol1, symbol2, symbol3))

        if (result <= 0):
            print(f"\n --- You Lost ${bet}! ---")
        else:
            print(f"\n +++ You won ${result}!!!!! +++")
            playerMoney += result

        print(f"\n === You now have: ${playerMoney}")
        
        playing = 'y'

main()