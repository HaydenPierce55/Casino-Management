import sqlite3



#Other functionality: mimic real random games by the 100s, track dealers, players, games over
#some time period, graph gain/loss for any player or the casino or game over various time
#intervals, integrate new game and determine efficacy of adding it, simulate new rules to old
#games to see if it helps/hurts the casino; run long-term simulations and determine best number
#of each game to maximize profit.




# ===== DATABASE SETUP =====
conn = sqlite3.connect("Casino_Database.db")
cursor = conn.cursor()
database = conn
