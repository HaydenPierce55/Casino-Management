
import random

def spinWhell():
    print ("spining the whell")
    spin = (random.randrange(1, 22, 1))
    print ("The ball landed on" , spin)
    if (spin % 2 == 0 and "black" in betsPlaced and spin != 22):
        print ("you won 2x")
    elif (spin % 2 == 1 and "red" in betsPlaced ):
        print ("you won 2x")
    elif ("green" in betsPlaced or spin in betsPlaced):
        print ("you won 20x")
    else:
        print ("you lost")
    

betsPlaced = []

def bet():

    number = None
    color = int(input("Chouse a color or numder: 1 for black, 2 for red, 3 for green, 4 for number "))
    print (color)

    if (color == 1):
        betsPlaced.append("black")
        print ("bet placed")
    elif (color == 2):
        betsPlaced.append("red")
        print ("bet placed")

    elif (color == 3):
        betsPlaced.append("green")
        print ("bet placed")

    elif (color == 4):
        number = int(input("Chouse a number from 1 to 20 "))
        betsPlaced.append(number)
        print ("bet placed")
    else:
        print ("error, no bets placed")

    again = input("Would you like to place a nuther bet? (y or n) ")
    if (again == "y"):
        bet()



bet()

spinWhell()
