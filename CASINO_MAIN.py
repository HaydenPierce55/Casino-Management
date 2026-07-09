import sqlite3
from Casino_database import initialize_casino # Import your setup function

def login(database):
    # ... your existing login code ...

if __name__ == "__main__":
    # 1. Connect to the same file name as your setup script
    database = sqlite3.connect("Casino.db")
    
    # 2. Run initialization (creates the tables if they don't exist)
    initialize_casino() 
    
    # 3. Now run the login
    user_session = login(database)
    
    # ... rest of your code ...
    database.close()
# ===== DATABASE SETUP =====
conn = sqlite3.connect("Casino.db")
cursor = conn.cursor()
database = conn


def login(database):
    print("\n--- Casino Login ---")
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    
    cursor = database.cursor()
    
    # Query the database for the user
    cursor.execute("SELECT ID, ROLE FROM LOGIN WHERE USERNAME = ? AND PASSWORD = ?", 
                   (username, password))
    
    user = cursor.fetchone()
    
    if user:
        user_id, role = user
        print(f"\nLogin successful! Welcome, {username} ({role}).")
        return {"id": user_id, "role": role}
    else:
        print("\nInvalid username or password.")
        return None
    

if __name__ == "__main__":
    database = sqlite3.connect("Casino_Database.db")
    
    user_session = login(database)
    
    if user_session:
        if user_session['role'] == 'Admin':
            # Run admin menu
            print("Loading Admin Dashboard...")
        elif user_session['role'] == 'Player':
            # Run player menu
            print("Loading Player Lobby...")
    
    database.close()


#Other functionality: mimic real random games by the 100s, track dealers, players, games over
#some time period, graph gain/loss for any player or the casino or game over various time
#intervals, integrate new game and determine efficacy of adding it, simulate new rules to old
#games to see if it helps/hurts the casino; run long-term simulations and determine best number
#of each game to maximize profit.




# ===== DATABASE SETUP =====
conn = sqlite3.connect("Casino_Database.db")
cursor = conn.cursor()
database = conn
