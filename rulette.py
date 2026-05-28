
import random

def spinWhell():
    print ("spining the whell")
    spin = (random.randrange(1, 22, 1))
    print ("The ball landed on" , spin)

spinWhell()


betsPlaced = []

def bet():

    number = None
    color = input("Chouse a color or numder: 1 for black, 2 for red, 3 for green, 4 for number ")

    if (color == 1):
        betsPlaced.append(color)
    elif (color == 2):
        betsPlaced.append(color)
    elif (color == 3):
        betsPlaced.append(color)
    elif (color == 4):
        number = input("Chouse a nunber form 1 to 20")
        betsPlaced.append(number)
    else:
        print ("error, no bets placed")
    
