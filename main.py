import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import random

# ---------------------------------------------------------------------------------------------------
# SECTION 1: MODULE IMPORTS
# ---------------------------------------------------------------------------------------------------
from login import LoginWindow

# [TEAM INSTRUCTION 1: UNCOMMENT YOUR MODULE WHEN READY]
# Every team member must ensure their file has a launch function (e.g., open_slots_window)
# and a headless simulation function (e.g., generate_dummy_slots_data).

# from Keno import open_slip_window
# from SlotMachine import open_slots_window
# from roulette import open_roulette_window
# from bingo import open_bingo_window
# from ride_the_bus import open_bus_window
# from kla_klok import open_klaklok_window

# ---------------------------------------------------------------------------------------------------
# SECTION 2: UNIVERSAL DATABASE WRITER
# ---------------------------------------------------------------------------------------------------

def log_session_to_db(username, game_type, stats, history):
    """
    Generalized function to write ANY game's session data into the Casino database.
    This expects 'stats' as a dictionary of session totals and 'history' as a list of dictionaries per round.
    """
    try:
        conn = sqlite3.connect("Casino_Data.db")
        cursor = conn.cursor()
        
        # 1. Log the Master Session Stats
        cursor.execute("""
            INSERT INTO SESSION_STATS (
                USERNAME, GAME_TYPE, ROUNDS_PLAYED, TOTAL_WAGERED, 
                TOTAL_PAYOUT, NET_PROFIT, PEAK_BALANCE, FINAL_BALANCE
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            username, 
            game_type, 
            stats["rounds_played"], 
            stats["total_wagered"], 
            stats["total_payout"], 
            stats["net_profit"], 
            stats["peak_balance"], 
            stats["final_balance"]
        ))
        
        # Grab the newly generated SESSION_ID to link the individual rounds
        session_id = cursor.lastrowid
        
        # 2. Log the Individual Round History
        # We dynamically target the correct game table (e.g., KENO_ROUNDS, SLOTS_ROUNDS)
        table_name = f"{game_type.upper().replace(' ', '_').replace('-', '')}_ROUNDS"
        
        for round_data in history:
            cursor.execute(f"""
                INSERT INTO {table_name} (
                    SESSION_ID, USERNAME, WAGER, PAYOUT, NET_PROFIT, END_BALANCE, OUTCOME
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id,
                username,
                round_data["wager"],
                round_data["payout"],
                round_data["net"],
                round_data["balance"],
                round_data["outcome"]
            ))
            
        conn.commit()
        conn.close()
    except sqlite3.OperationalError as e:
        print(f"Database Write Error: Ensure {table_name} exists in Casino_DB.py. Error: {e}")

# ---------------------------------------------------------------------------------------------------
# SECTION 3: HEADLESS SIMULATION GENERATORS
# ---------------------------------------------------------------------------------------------------

def generate_dummy_keno_data(username, starting_balance):
    """Fully implemented dummy generator for Keno."""
    session_stats = {
        "rounds_played": 0, "total_wagered": 0.0, "total_payout": 0.0,
        "net_profit": 0.0, "peak_balance": starting_balance, "final_balance": starting_balance
    }
    round_history = []
    current_balance = starting_balance
    
    for i in range(1, 101):
        wager = random.choice([2, 4, 6, 10, 20])
        if wager > current_balance: break 
            
        roll = random.random()
        if roll < 0.85: payout = 0
        elif roll < 0.95: payout = wager * random.choice([1, 2, 3])
        elif roll < 0.99: payout = wager * random.choice([5, 15, 25])
        else: payout = wager * random.choice([100, 500, 1000])
            
        net = payout - wager
        current_balance += net
        if current_balance > session_stats["peak_balance"]: session_stats["peak_balance"] = current_balance
            
        session_stats["total_wagered"] += wager
        session_stats["total_payout"] += payout
        
        round_history.append({
            "wager": wager, "payout": payout, "net": net, 
            "balance": current_balance, "outcome": "Win" if payout > wager else "Loss"
        })
        session_stats["rounds_played"] = i

    session_stats["final_balance"] = current_balance
    session_stats["net_profit"] = current_balance - starting_balance
    
    return session_stats, round_history


# [TEAM INSTRUCTION 2: IMPLEMENT YOUR DUMMY GENERATORS HERE]
# Each team member must write a function mirroring the Keno one above.
# It MUST take (username, starting_balance) and return exactly two variables: (session_stats_dict, round_history_list).

def generate_dummy_slots_data(username, starting_balance):
    # WAYLON: Implement realistic slot spin outcomes here. 
    # Return (session_stats, round_history) formatted EXACTLY like Keno.
    pass

def generate_dummy_roulette_data(username, starting_balance):
    # JOSH: Implement realistic roulette spin outcomes here.
    pass

def generate_dummy_bingo_data(username, starting_balance):
    # ARMAN: Implement realistic bingo outcomes here.
    pass

def generate_dummy_klaklok_data(username, starting_balance):
    # SRENITH: Implement realistic kla-klok outcomes here.
    pass

def generate_dummy_bus_data(username, starting_balance):
    # WALDY: Implement realistic ride-the-bus outcomes here.
    pass

# ---------------------------------------------------------------------------------------------------
# SECTION 4: CUSTOMER LOBBY WINDOW
# ---------------------------------------------------------------------------------------------------

class PlayerLobby:
    def __init__(self, root, username, balance):
        self.root = root
        self.root.title("Casino Lounge Lobby")
        self.root.state('zoomed') 
        
        self.username = username
        self.static_balance = balance 

        tk.Label(root, text=f"WELCOME, {self.username.upper()}", font=("Arial", 24, "bold"), fg="darkblue").pack(pady=(50, 15))
        tk.Label(root, text=f"Your Current Bankroll: ${self.static_balance:.2f}", font=("Arial", 16, "bold")).pack(pady=5)
        tk.Label(root, text="Select a gaming room to enter:", font=("Arial", 14, "italic")).pack(pady=20)

        frame_games = tk.Frame(root)
        frame_games.pack(pady=30)

        tk.Button(frame_games, text="Keno", width=20, height=4, font=("Arial", 12, "bold"), command=self.open_keno).grid(row=0, column=0, padx=20, pady=20)
        tk.Button(frame_games, text="Slots", width=20, height=4, font=("Arial", 12, "bold"), command=self.open_slots).grid(row=0, column=1, padx=20, pady=20)
        tk.Button(frame_games, text="Roulette", width=20, height=4, font=("Arial", 12, "bold"), command=self.open_roulette).grid(row=0, column=2, padx=20, pady=20)
        
        tk.Button(frame_games, text="Bingo", width=20, height=4, font=("Arial", 12, "bold"), command=self.open_bingo).grid(row=1, column=0, padx=20, pady=20)
        tk.Button(frame_games, text="Kla-klok", width=20, height=4, font=("Arial", 12, "bold"), command=self.open_klaklok).grid(row=1, column=1, padx=20, pady=20)
        tk.Button(frame_games, text="Ride the Bus", width=20, height=4, font=("Arial", 12, "bold"), command=self.open_bus).grid(row=1, column=2, padx=20, pady=20)

        tk.Button(root, text="Logout / Exit Casino", width=25, height=2, font=("Arial", 12, "bold"), bg="#ffcccc", command=root.destroy).pack(side="bottom", pady=50)

    # --- GAME LAUNCH ROUTING ---

    def open_keno(self):
        self.root.withdraw() 
        # UNCOMMENT BELOW WHEN IMPORTED
        # open_slip_window(self.static_balance, self.root, self.username, log_session_to_db) 
        messagebox.showinfo("Keno Integration", "Keno is locked in solo fullscreen.")
        self.root.deiconify() 

    # [TEAM INSTRUCTION 3: GAME ROUTING]
    # Each team member must follow this exact 4-step structure in their open function.
    # Your game's main GUI function MUST accept four parameters: 
    # (starting_balance, parent_root_window, username, callback_database_function)

    def open_slots(self):
        # WAYLON: 
        # 1. Hide Lobby: self.root.withdraw()
        # 2. Launch GUI: open_slots_window(self.static_balance, self.root, self.username, log_session_to_db)
        # 3. Inside SlotMachine.py, when your window closes, call log_session_to_db(user, "Slots", stats, history)
        # 4. Show Lobby: self.root.deiconify()
        pass

    def open_roulette(self):
        # JOSH: 
        # 1. Hide Lobby: self.root.withdraw()
        # 2. Launch GUI: open_roulette_window(self.static_balance, self.root, self.username, log_session_to_db)
        # 3. Inside roulette.py, when your window closes, call log_session_to_db(user, "Roulette", stats, history)
        # 4. Show Lobby: self.root.deiconify()
        pass

    def open_bingo(self):
        # ARMAN: Follow the 4-step withdraw/launch/log/deiconify structure above.
        pass

    def open_klaklok(self):
        # SRENITH: Follow the 4-step withdraw/launch/log/deiconify structure above.
        pass

    def open_bus(self):
        # WALDY: Follow the 4-step withdraw/launch/log/deiconify structure above.
        pass

# ---------------------------------------------------------------------------------------------------
# SECTION 5: MANAGEMENT ADMIN DASHBOARD
# ---------------------------------------------------------------------------------------------------

class AdminDashboard:
    def __init__(self, root, username):
        self.root = root
        self.root.title("Casino Management Admin Panel")
        self.root.state('zoomed') 
        self.username = username
        
        self.frame_controls = tk.Frame(root, width=350, padx=20, pady=20, bg="#F0F0F0")
        self.frame_controls.pack(side="left", fill="y")
        self.frame_controls.pack_propagate(False)
        
        self.frame_display = tk.Frame(root, padx=20, pady=20)
        self.frame_display.pack(side="right", fill="both", expand=True)
        
        tk.Label(self.frame_controls, text="ADMIN CONTROLS", font=("Arial", 16, "bold"), bg="#F0F0F0").pack(pady=20)
        
        tk.Button(self.frame_controls, text="Run 100 Simulations", font=("Arial", 12, "bold"), bg="orange", height=2, command=self.trigger_simulations).pack(fill="x", pady=20)
        
        tk.Label(self.frame_controls, text="Select Player:", bg="#F0F0F0", font=("Arial", 11)).pack(anchor="w", pady=(20, 0))
        self.player_combo = ttk.Combobox(self.frame_controls, values=["All Players", "Hayden", "Waylon", "Josh", "Arman", "Srenith", "Waldy"])
        self.player_combo.current(0)
        self.player_combo.pack(fill="x", pady=5)

        tk.Label(self.frame_controls, text="Select Game:", bg="#F0F0F0", font=("Arial", 11)).pack(anchor="w", pady=(10, 0))
        self.game_combo = ttk.Combobox(self.frame_controls, values=["All Games", "Keno", "Slots", "Roulette", "Bingo", "Kla-klok", "Ride the Bus"])
        self.game_combo.current(0)
        self.game_combo.pack(fill="x", pady=5)
        
        self.notebook = ttk.Notebook(self.frame_display)
        self.notebook.pack(fill="both", expand=True)
        
        self.tab_bar = tk.Frame(self.notebook)
        self.tab_line = tk.Frame(self.notebook)
        
        self.notebook.add(self.tab_bar, text="Final Stats (Bar Charts)")
        self.notebook.add(self.tab_line, text="Game History (Line Charts)")
        
        self.setup_bar_tab()
        self.setup_line_tab()

    def setup_bar_tab(self):
        # [TEAM INSTRUCTION 4: MATPLOTLIB INTEGRATION]
        # Implement FigureCanvasTkAgg here.
        # Query SESSION_STATS table based on self.player_combo.get() and self.game_combo.get()
        tk.Label(self.tab_bar, text="[TO BE IMPLEMENTED: MATPLOTLIB BAR GRAPHS]", font=("Arial", 14)).pack(pady=100)

    def setup_line_tab(self):
        # [TEAM INSTRUCTION 5: MATPLOTLIB INTEGRATION]
        # Implement FigureCanvasTkAgg here.
        # Query [GAME]_ROUNDS tables based on filters to plot NET_PROFIT over chronological ROUND_ID.
        tk.Label(self.tab_line, text="[TO BE IMPLEMENTED: MATPLOTLIB LINE GRAPHS]", font=("Arial", 14)).pack(pady=100)

    def trigger_simulations(self):
        """Automatically retrieves players and generates dummy data to log into the database."""
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            cursor.execute("SELECT USERNAME, BALANCE FROM USERS WHERE ROLE = 'Player'")
            players = cursor.fetchall()
            conn.close()
            
            for player_name, balance in players:
                # Keno Data Dump
                k_stats, k_history = generate_dummy_keno_data(player_name, balance)
                log_session_to_db(player_name, "Keno", k_stats, k_history)
                
                # [TEAM INSTRUCTION 6: ADD YOUR GENERATOR CALLS HERE]
                # WAYLON:
                # s_stats, s_history = generate_dummy_slots_data(player_name, balance)
                # log_session_to_db(player_name, "Slots", s_stats, s_history)
                
                # JOSH:
                # r_stats, r_history = generate_dummy_roulette_data(player_name, balance)
                # log_session_to_db(player_name, "Roulette", r_stats, r_history)
                
                # Do the same for Arman, Srenith, and Waldy.
                pass
                
            messagebox.showinfo("Simulation Complete", f"Successfully generated realistic dummy data for {len(players)} players across integrated games.")
        except sqlite3.OperationalError:
            messagebox.showerror("Error", "Could not connect to database. Have you run Casino_DB.py?")

# ---------------------------------------------------------------------------------------------------
# SECTION 6: SYSTEM INVOCATION
# ---------------------------------------------------------------------------------------------------

def run_casino():
    login_portal = LoginWindow()
    user_data = login_portal.run()
    
    if not user_data["username"]:
        return

    root = tk.Tk()
    if user_data["role"] == "Admin":
        AdminDashboard(root, user_data["username"])
    else:
        PlayerLobby(root, user_data["username"], user_data["balance"])
    root.mainloop()

if __name__ == "__main__":
    run_casino()