import sqlite3
from Casino_Database import initialize_casino

def login(database):
    print("\n--- Casino Login ---")
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    
    cursor = database.cursor()
    
    # Query the database using secure ? placeholders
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
    # 1. Connect to the same file used in Casino_database.py
    database = sqlite3.connect("Casino.db")
    
    # 2. Initialize tables (creates them if they don't exist)
    initialize_casino() 
    
    # 3. Run login
    user_session = login(database)
    
    # 4. Handle session based on role
    if user_session:
        if user_session['role'] == 'Admin':
            print("Loading Admin Dashboard...")
            # TODO: Call your admin_menu() function here
        elif user_session['role'] == 'Player':
            print("Loading Player Lobby...")
            # TODO: Call your player_menu() function here
    
    # 5. Close connection
    database.close()