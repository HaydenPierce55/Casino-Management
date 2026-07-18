import sqlite3
import random

def initialize_casino():
    # Connect to database
    database = sqlite3.connect("Casino.db")
    cursor = database.cursor()

    # 1. LOGIN TABLE
    cursor.execute("""CREATE TABLE IF NOT EXISTS LOGIN (
        ID INTEGER PRIMARY KEY,
        USERNAME TEXT UNIQUE NOT NULL,
        PASSWORD TEXT NOT NULL,
        ROLE TEXT NOT NULL)""")

    # 2. PLAYER TABLE (Tracks balance and High-Roller status)
    cursor.execute("""CREATE TABLE IF NOT EXISTS PLAYER (
        ID INTEGER PRIMARY KEY,
        FIRST_NAME TEXT NOT NULL,
        LAST_NAME TEXT NOT NULL,
        BALANCE REAL DEFAULT 0.0,
        IS_HIGH_ROLLER INTEGER DEFAULT 0,
        FOREIGN KEY(ID) REFERENCES LOGIN(ID))""")

    # 3. GAMES TABLE
    cursor.execute("""CREATE TABLE IF NOT EXISTS GAMES (
        GAME_ID INTEGER PRIMARY KEY,
        TITLE TEXT NOT NULL,
        MIN_BET REAL NOT NULL,
        MAX_BET REAL NOT NULL)""")

    # 4. TRANSACTIONS TABLE (Tracks wins/losses)
    cursor.execute("""CREATE TABLE IF NOT EXISTS TRANSACTIONS (
        TRANS_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        PLAYER_ID INTEGER,
        GAME_ID INTEGER,
        AMOUNT REAL,
        TIMESTAMP DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(PLAYER_ID) REFERENCES PLAYER(ID),
        FOREIGN KEY(GAME_ID) REFERENCES GAMES(GAME_ID))""")

    # --- SEED DATA ---
    # Populate Games
    games_list = [ # min and max bets are just for demo can update esp with high rollers
        (1, "KLA KLOK", 5.0, 500.0),
        (2, "RIDE THE BUS", 10.0, 1000.0),
        (3, "SLOTS", 1.0, 100.0),
        (4, "BINGO", 2.0, 50.0),
        (5, "ROULETTE", 5.0, 200.0),
        (6, "KENO", 1.0, 50.0),
        (7, "BLACK JACK", 10.0, 500.0)
    ]
    cursor.executemany("INSERT OR IGNORE INTO GAMES VALUES (?, ?, ?, ?)", games_list)

    # Populate Players
    players = [
        ("John", "Doe"), ("Jane", "Smith"), ("Alice", "Johnson"), 
        ("Bob", "Williams"), ("Charlie", "Brown")
    ]
    
    for i, (fname, lname) in enumerate(players, start=3001): 
    #what do these lines 61-65 do? They are creating a unique ID for each player starting from 3001,
    #generating a random balance for each player between 500 and 2000, determining if the player is a high roller based on their balance, 
    #and creating a username by combining the first letter of the first name with the last name in lowercase. Then, it inserts this data into the LOGIN and PLAYER tables in the database.
        balance = random.uniform(500, 2000)
        high_roller = 1 if balance > 1000 else 0
        username = f"{fname[0].lower()}{lname.lower()}"
        
        cursor.execute("INSERT OR IGNORE INTO LOGIN VALUES (?, ?, ?, ?)", (i, username, 'pass123', 'Player'))
        cursor.execute("INSERT OR IGNORE INTO PLAYER VALUES (?, ?, ?, ?, ?)", (i, fname, lname, balance, high_roller))

    database.commit()
    return database

# Helper to Search Players
def search_players(database, last_name):
    cursor = database.cursor()
    cursor.execute("SELECT * FROM PLAYER WHERE LAST_NAME LIKE ?", (f"%{last_name}%",))
    return cursor.fetchall()

# Helper to Sort High Rollers
def get_high_rollers(database):
    cursor = database.cursor()
    cursor.execute("SELECT * FROM PLAYER WHERE IS_HIGH_ROLLER = 1 ORDER BY BALANCE DESC")
    return cursor.fetchall()

if __name__ == "__main__":
    db = initialize_casino()
    print("Database initialized successfully.")
    
    # Example search
    print("\nHigh Rollers List:")
    for row in get_high_rollers(db):
        print(row)
    
    db.close()