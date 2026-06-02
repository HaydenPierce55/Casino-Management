from SlotMachine_Functions import spinRoller, symbolCheck

def main():

    playerMoney = 1000

    betPlaced = False
    bet, result = 0

    playing = True
    playing = 'y'

    while (playing == 'y'):

        print(f"\nYou have: ${playerMoney}")

        while (not betPlaced):
            print("How much money would you like to place?")
            bet = int(input("Bet: $"))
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
                print("Your bet has been placed!")
                playerMoney = playerMoney - bet
                betPlaced = True

        symbol1 = spinRoller()
        symbol2 = spinRoller()
        symbol3 = spinRoller()

        print("\n| ", symbol1, " | ", symbol2, " | ", symbol3, " |\n")

        result = (bet * symbolCheck(symbol1, symbol2, symbol3))

        if (result <= 0):
            print(f"\n --- You Lost ${bet}! ---")
            playerMoney -= bet
        else:
            print(f"\n +++ You won ${result}!!!!! +++")
            playerMoney += result

        print(f" === You now have: ${playerMoney}")
        
        playing = input("Would you like to play again? y/n: ")

main()