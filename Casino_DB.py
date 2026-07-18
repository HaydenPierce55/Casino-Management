import sqlite3

def initialize_database():
    database = sqlite3.connect("Casino_Data.db")
    cursor = database.cursor()
    
    # 1. USERS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS USERS (
        USERNAME TEXT PRIMARY KEY NOT NULL,
        PASSWORD TEXT NOT NULL,
        ROLE TEXT NOT NULL,
        BALANCE REAL NOT NULL
    )""")
    
    # 2. SESSION STATS TABLE: Master ledger for final session metrics
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS SESSION_STATS (
        SESSION_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        USERNAME TEXT NOT NULL,
        GAME_TYPE TEXT NOT NULL,
        ROUNDS_PLAYED INTEGER NOT NULL,
        TOTAL_WAGERED REAL NOT NULL,
        TOTAL_PAYOUT REAL NOT NULL,
        NET_PROFIT REAL NOT NULL,
        PEAK_BALANCE REAL NOT NULL,
        FINAL_BALANCE REAL NOT NULL,
        FOREIGN KEY(USERNAME) REFERENCES USERS(USERNAME)
    )""")
    
# 3. GAME HISTORY TABLES
    games = ["KENO", "SLOTS", "ROULETTE", "BINGO", "KLAKLOK", "RIDETHEBUS"]
    
    for game in games:
        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {game}_ROUNDS (
            ROUND_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            SESSION_ID INTEGER,
            USERNAME TEXT NOT NULL,
            WAGER REAL NOT NULL,
            PAYOUT REAL NOT NULL,
            NET_PROFIT REAL NOT NULL,
            END_BALANCE REAL NOT NULL,
            OUTCOME TEXT NOT NULL,
            FOREIGN KEY(SESSION_ID) REFERENCES SESSION_STATS(SESSION_ID),
            FOREIGN KEY(USERNAME) REFERENCES USERS(USERNAME)
        )""")

    # Seed Data
    seed_users = [
        ('admin', 'admin123', 'Admin', 0),
        ('Hayden', 'Keno', 'Player', 10000.0),
        ('Waylon', 'Slots', 'Player', 8000.0),
        ('Arman', 'Bingo', 'Player', 6000.0),
        ('Srenith', 'Kla-klok', 'Player', 5000.0),
        ('Josh', 'Roulette', 'Player', 3000.0),
        ('Waldy', 'Ride-the-bus', 'Player', 2000.0)
    ]
    
    for user in seed_users:
        cursor.execute("INSERT OR IGNORE INTO USERS (USERNAME, PASSWORD, ROLE, BALANCE) VALUES (?, ?, ?, ?)", user)

    database.commit()
    print("\nCasino database initialized successfully.")
    database.close()

if __name__ == "__main__":
    initialize_database()