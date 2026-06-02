import random

symbols = ['7','3xbar','2xbar','bar','bell','watermelon','grapes','lemon','cherries']

paytable = {
    ('7', '7', '7'): 100,
    ('3xbar', '3xbar', '3xbar'): 75,
    ('2xbar', '2xbar', '2xbar'): 50,
    ('bar', 'bar', 'bar'): 25,
#   ('Any Bar', 'Any Bar', 'Any Bar'): 10,
    ('bell', 'bell', 'bell'): 15,
    ('watermelon', 'watermelon', 'watermelon'): 8,
    ('grapes', 'grapes', 'grapes'): 6,
    ('lemon', 'lemon', 'lemon'): 4,
    ('cherries', 'cherries', 'cherries'): 3
#   (2x cherries): 10,
#   symbol1 = cherries: 1
}

def spinRoller():
    print("--- Spinning Roller ---")
    return random.choice(symbols)

def symbolCheck(symbol):
    #
    return 0