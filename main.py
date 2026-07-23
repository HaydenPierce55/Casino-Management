import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from PIL import Image, ImageTk
from pathlib import Path
import sys
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg





#____________________________________________________________________________________________________
# SECTION 1: ASSET MANAGEMENT & PATHS

PROJECT_ROOT = Path(__file__).parent.resolve()      # File path of overall project folder
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DIR_SCRIPT = Path(__file__).parent.resolve()        # Directories of different folders for later access 
DIR_ASSETS = DIR_SCRIPT / "Assets"
DIR_GUI = DIR_ASSETS / "GUI"
DIR_ICONS = DIR_GUI / "Game_Icons"

image_paths = {                                     # Library of game icons based on game name
    "Bingo": DIR_ICONS / "bingo_icon.png",
    "Keno": DIR_ICONS / "keno_icon.png",
    "Kla-Klok": DIR_ICONS / "kla-klok_icon.png",
    "Ride The Bus": DIR_ICONS / "ride-the-bus_icon.png",
    "Roulette": DIR_ICONS / "roulette_icon.png",
    "Slots": DIR_ICONS / "slots_icon.png"
}





#____________________________________________________________________________________________________
# SECTION 2: MASTER CONTROLLER

class CasinoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Wentworth Casino Simulator")
        
        # main-window close
        self.protocol("WM_DELETE_WINDOW", self.force_quit)

        self.current_user = None
        self.user_role = None
        self.user_balance = 0.0

        self.session_balances = {}
        self.transient_cheaters = set()
        
        self.current_frame = None
        
        # On application launch, switch frame to the "Login" screen
        self.switch_frame(LoginFrame)



    def force_quit(self):
        self.destroy()
        sys.exit(0)



    # Destroys the current frame, resizes the master window, and packs the new frame.
    def switch_frame(self, frame_class, *args, **kwargs):
        if self.current_frame is not None:
            self.current_frame.destroy()
            
        # 1. Instantiate the new frame
        self.current_frame = frame_class(self, *args, **kwargs)
        
        # 2. Apply the frame's preferred state (zoomed or normal)
        if hasattr(self.current_frame, 'target_state'):
            self.state(self.current_frame.target_state)
        else:
            self.state('normal')
            
        # 3. Apply preferred frame dimensions (if not zoomed)
        if hasattr(self.current_frame, 'target_geometry') and self.state() != 'zoomed':
            self.geometry(self.current_frame.target_geometry)
            
        # 4. Pack the frame into the master window
        self.current_frame.pack(fill="both", expand=True)



    # Re-Opens the hub menu when exiting a game
    def return_to_hub(self):
        # For the current player, set their balance from the game when returning to hub
        # NOTE: Check if the if statement is needed or the code inside of it can be run on its own
        if self.current_user:
            self.session_balances[self.current_user] = self.user_balance
            
        if self.user_role == "Admin":
            self.switch_frame(AdminHubFrame) 
        else:
            self.switch_frame(PlayerHubFrame)





#____________________________________________________________________________________________________
# SECTION 3: LOGIN VIEW (Based on Instructor's login_menu.py)

class LoginFrame(tk.Frame):
    target_state = 'normal'
    target_geometry = '360x280'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        # ---- Frame Title -----
        tk.Label(self, text="User Login", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=(15, 10))
        
        # ---- Username Entry -----
        tk.Label(self, text="Username:", font=("Arial", 11)).grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.username_entry = tk.Entry(self, width=25, font=("Arial", 11))
        self.username_entry.grid(row=1, column=1, padx=10, pady=5)
        
        # ---- Password Entry -----
        tk.Label(self, text="Password:", font=("Arial", 11)).grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.password_entry = tk.Entry(self, width=25, show="*", font=("Arial", 11))
        self.password_entry.grid(row=2, column=1, padx=10, pady=5)
        
        # ---- Action Buttons -----
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=15)
        
        tk.Button(btn_frame, text="Create Account", width=12, command=self.go_to_create_user).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Login", width=12, bg="green", fg="white", command=self.login).pack(side="left", padx=5)
        
        # Bind enter key and set focus
        self.master.bind("<Return>", self.login)
        self.username_entry.focus()



    def login(self, event=None):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            cursor.execute("SELECT PASSWORD, ROLE, BALANCE FROM USERS WHERE USERNAME = ?", (username,))
            row = cursor.fetchone()
            conn.close()
            
            if row and row[0] == password:
                # Store user data in master controller
                self.master.current_user = username
                self.master.user_role = row[1]
                
                # If new session, get credentials from DB. Otherwise, get from saved variables.
                if username not in self.master.session_balances:
                    self.master.session_balances[username] = row[2] # Pull DB starting balance
                    
                self.master.user_balance = self.master.session_balances[username]
                
                # Unbind the enter key so it doesn't trigger in other frames
                self.master.unbind("<Return>")
                
                # Route based on role
                if self.master.user_role == "Admin":
                    self.master.switch_frame(AdminHubFrame)
                else:
                    self.master.switch_frame(PlayerHubFrame)
            else:
                messagebox.showwarning("Login Failed", "Incorrect username and/or password.")
                self.password_entry.delete(0, tk.END)
                self.password_entry.focus()
                
        except sqlite3.OperationalError:
            messagebox.showerror("Error", "Database file not found.")



    def go_to_create_user(self):
        self.master.unbind("<Return>")
        self.master.switch_frame(CreateUserFrame)





#____________________________________________________________________________________________________
# SECTION 4: CREATE USER VIEW

class CreateUserFrame(tk.Frame):
    target_state = 'normal'
    target_geometry = '360x280'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        # ---- Frame Title -----
        tk.Label(self, text="Create Player Account", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=(15, 10))
        
        # ---- Username Entry -----
        tk.Label(self, text="Username:", font=("Arial", 11)).grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.new_user_entry = tk.Entry(self, width=25, font=("Arial", 11))
        self.new_user_entry.grid(row=1, column=1, padx=10, pady=5)
        
        # ---- Password Entry -----
        tk.Label(self, text="Password:", font=("Arial", 11)).grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.new_pass_entry = tk.Entry(self, width=25, font=("Arial", 11))
        self.new_pass_entry.grid(row=2, column=1, padx=10, pady=5)
        
        # ---- Balance Entry -----
        tk.Label(self, text="Balance ($):", font=("Arial", 11)).grid(row=3, column=0, padx=10, pady=5, sticky="e")
        self.new_wallet_entry = tk.Entry(self, width=25, font=("Arial", 11))
        self.new_wallet_entry.grid(row=3, column=1, padx=10, pady=5)
        
        # ---- Action Buttons -----
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15)
        
        tk.Button(btn_frame, text="Cancel", width=12, command=self.cancel).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Submit", width=12, bg="green", fg="white", command=self.submit_user).pack(side="left", padx=5)
        

        
    def submit_user(self):
        username = self.new_user_entry.get().strip()
        password = self.new_pass_entry.get().strip()
        wallet_str = self.new_wallet_entry.get().strip()
        
        # Check for missing fields
        if not username or not password or not wallet_str:
            messagebox.showwarning("Missing Fields", "Please fill out all fields.")
            return

        # If (wallet < 0):    
        try:
            wallet_balance = float(wallet_str)
            if wallet_balance < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Input", "Wallet balance must be a positive number.")
            return
        
        # If all Valid Inputs...
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            
            # Prevent duplicate usernames
            cursor.execute("SELECT USERNAME FROM USERS WHERE USERNAME = ?", (username,))
            if cursor.fetchone():
                messagebox.showerror("Error", f"Username '{username}' already exists.")
                conn.close()
                return
            
            # Insert new player
            cursor.execute("INSERT INTO USERS (USERNAME, PASSWORD, ROLE, BALANCE) VALUES (?, ?, 'Player', ?)", 
                           (username, password, wallet_balance))
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", f"Player '{username}' created successfully.")
            self.master.switch_frame(LoginFrame)
            
        except sqlite3.OperationalError:
            messagebox.showerror("Error", "Could not connect to database file.")



    def cancel(self):
        self.master.switch_frame(LoginFrame)





#____________________________________________________________________________________________________
# SECTION 5: PLAYER HUB VIEW

class PlayerHubFrame(ttk.Frame):
    target_state = 'zoomed'



    def __init__(self, master):
        super().__init__(master, padding=20)
        self.master = master
        self.create_gui()



    def create_gui(self):
        # ---- Welcome Header -----
        welcome_frame = ttk.Frame(self)
        welcome_frame.pack(fill=tk.X, pady=(30, 10))

        ttk.Label(welcome_frame, text=f"Welcome {self.master.current_user}!", font=("Arial", 28, "bold")).pack()
        ttk.Label(welcome_frame, text="Enter a game room below", font=("Arial", 16)).pack(pady=5)

        # ---- Balance Display -----
        balance_frame = ttk.Frame(self)
        balance_frame.pack(fill=tk.X, pady=(0, 20))
        ttk.Label(balance_frame, text=f"Current Balance: ${self.master.user_balance:,.2f}", font=("Arial", 22, "bold")).pack()

        # ---- Game Buttons -----
        games_frame = ttk.Frame(self)
        games_frame.pack(expand=True)

        btn_row = 0
        btn_col = 0
        
        # For each game in the "image_paths" library, make a button for it
        for game_name, img_path in image_paths.items():
            try:
                # Image setup, resizing, and conversion to tk
                original = Image.open(img_path)
                resized = original.resize((100, 100))
                photo = ImageTk.PhotoImage(resized)

                # Clickable button with img and txt
                btn = ttk.Button(
                    games_frame,
                    text=game_name,
                    image=photo,
                    compound="top",
                    command=lambda g=game_name: self.open_game(g)
                )

                # Save reference to btn_image so junk is not collected
                btn.image = photo 
                btn.grid(row=btn_row, column=btn_col, padx=25, pady=25, ipadx=15, ipady=10)

                # Button Grid: 2 row x 3 column
                btn_col += 1
                if btn_col > 2:
                    btn_col = 0
                    btn_row += 1

            except FileNotFoundError:
                print(f"Warning: Icon missing for {game_name}: {img_path}")
                ttk.Button(games_frame, text=game_name, command=lambda g=game_name: self.open_game(g)).grid(row=btn_row, column=btn_col, padx=25, pady=25, ipadx=15, ipady=10)

        # ---- Bottom Buttons -----
        action_frame = tk.Frame(self)
        action_frame.pack(side="bottom", pady=40)
        
        tk.Button(action_frame, text="Enter Lounge", font=("Arial", 12, "bold"), width=15, height=2, command=self.open_lounge).pack(side="left", padx=10)
        tk.Button(action_frame, text="Logout", font=("Arial", 12, "bold"), width=15, height=2, bg="#ffcccc", command=self.logout).pack(side="left", padx=10)



    # Logic for running through which game button has been pressed
    # and then opening the game frame based on the game's name 
    def open_game(self, game_name: str):

        # ---- Keno -----
        if game_name == "Keno":
            try:
                from Games.Keno.Keno import KenoGameFrame
            except ImportError:
                messagebox.showerror("Error", "Keno file not found.")
            self.master.switch_frame(KenoGameFrame)

        # ---- Slots -----
        elif game_name == "Slots":
            try:
                from Games.Slots.Slots import SlotsGameFrame
                self.master.switch_frame(SlotsGameFrame)
            except ImportError:
                messagebox.showerror("Error", "Slots file not found.")

        # ---- Roulette -----
        elif game_name == "Roulette":
            try:
                from Games.Roulette.Roulette import RouletteGameFrame
            except ImportError:
                messagebox.showerror("Error", "Roulette file not found.")
            self.master.switch_frame(RouletteGameFrame)

        # ---- Bingo -----
        elif game_name == "Bingo":
            try:
                from Games.Bingo.Bingo import BingoGameFrame
            except ImportError:
                messagebox.showerror("Error", "Bingo file not found.")
            self.master.switch_frame(BingoGameFrame)
            
        # ---- Kla-Klok -----    
        elif game_name == "Kla-Klok":
            try:
                from Games.Kla_Klok.Kla_Klok import KlaKlokGameFrame
            except ImportError:
                messagebox.showerror("Error", "Kla-Klok file not found.")
            self.master.switch_frame(KlaKlokGameFrame)

        # ---- Ride the Bus -----    
        elif game_name == "Ride The Bus":
            try:
                from Games.Ride_The_Bus.Ride_The_Bus import RideTheBusGameFrame
            except ImportError:
                messagebox.showerror("Error", "Ride The Bus file not found.")
            self.master.switch_frame(RideTheBusGameFrame)

        # ---- If game is not implemented -----
        else:
            messagebox.showerror("Coming Soon", f"{game_name} is not implemented yet.")



    def open_lounge(self):
        self.master.switch_frame(LoungeFrame)



    def logout(self):
        # Sync to cache before logging out
        if self.master.current_user:
            self.master.session_balances[self.master.current_user] = self.master.user_balance
            
        self.master.current_user = None
        self.master.user_balance = 0.0
        self.master.switch_frame(LoginFrame)





#____________________________________________________________________________________________________
# SECTION 5.5: THE LOUNGE VIEW

class LoungeFrame(tk.Frame):
    target_state = 'zoomed'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        if not hasattr(self.master, 'transient_cheaters'):
            self.master.transient_cheaters = set()
            
        self.create_gui()



    def create_gui(self):

        # ---- Title -----
        tk.Label(self, text="Welcome to the Lounge", font=("Arial", 36, "bold")).pack(pady=(100, 20))
        
        # ---- Button Frame -----
        self.btn_frame = tk.Frame(self)
        self.btn_frame.pack(pady=40)

        # ---- Buttons -----
        tk.Button(self.btn_frame, text="Sit", font=("Arial", 12), width=25, height=2, command=self.sit).pack(pady=10)
        tk.Button(self.btn_frame, text="Order a drink", font=("Arial", 12), width=25, height=2, command=self.order_drink).pack(pady=10)
        tk.Button(self.btn_frame, text="Confess to Cheating", font=("Arial", 12), width=25, height=2, fg="red", command=self.confess).pack(pady=10)
        
        tk.Button(self, text="Return to Hub", font=("Arial", 12, "bold"), bg="#ffcccc", width=25, height=2, command=self.leave).pack(pady=50)


    def sit(self):
        messagebox.showinfo("Lounge", "You sit down at the bar.")



    def order_drink(self):
        messagebox.showinfo("Lounge", "The bartender gives you a drink.")



    def confess(self):
        confirm = messagebox.askyesno("Confession", "Are you sure you want to loudly confess to cheating?")
        if confirm:
            self.master.transient_cheaters.add(self.master.current_user)
            messagebox.showwarning("Uh oh", "The manager overheard you...\n\nYour account has been flagged on the admin watchlist.")



    def leave(self):
        self.master.switch_frame(PlayerHubFrame)





#____________________________________________________________________________________________________
# SECTION 6: ADMIN HUB VIEW

class AdminHubFrame(tk.Frame):
    target_state = 'zoomed'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        # Left Panel: Controls
        self.frame_controls = tk.Frame(self, width=350, padx=20, pady=20, bg="#F0F0F0")
        self.frame_controls.pack(side="left", fill="y")
        self.frame_controls.pack_propagate(False)
        
        # Right Panel: Graphs and Cheaters
        self.frame_display = tk.Frame(self, padx=20, pady=20)
        self.frame_display.pack(side="right", fill="both", expand=True)

        self.setup_controls()
        self.setup_display()
        self.refresh_cheaters()



    def setup_controls(self):
        # ---- Title -----
        tk.Label(self.frame_controls, text="ADMIN DASHBOARD", font=("Arial", 18, "bold"), bg="#F0F0F0").pack(pady=20)
        
        # ---- Run Simulated Games -----
        tk.Label(self.frame_controls, text="Simulation Controls", font=("Arial", 12, "bold", "underline"), bg="#F0F0F0").pack(anchor="w", pady=(20, 10))
        tk.Button(self.frame_controls, text="Run 100x Simulations", font=("Arial", 11, "bold"), bg="orange", height=2, command=self.run_simulations).pack(fill="x", pady=10)
        
        # ---- Wipe Game Data -----
        tk.Label(self.frame_controls, text="Database Management", font=("Arial", 12, "bold", "underline"), bg="#F0F0F0").pack(anchor="w", pady=(30, 10))
        tk.Button(self.frame_controls, text="Wipe All Game Data", font=("Arial", 11, "bold"), bg="#ff4d4d", fg="white", height=2, command=self.wipe_game_data).pack(fill="x", pady=10)
        
        # ---- Logout Button -----
        tk.Button(self.frame_controls, text="Logout", font=("Arial", 11, "bold"), bg="#ffcccc", height=2, command=self.logout).pack(side="bottom", pady=20, fill="x")



    def setup_display(self):
        # ---- Matplotlib Graph Window Setup -----
        self.notebook = ttk.Notebook(self.frame_display)
        self.notebook.pack(fill="both", expand=True)
        
        self.tab_graphs = tk.Frame(self.notebook)
        self.tab_cheaters = tk.Frame(self.notebook)
        
        self.notebook.add(self.tab_graphs, text="Financial Graphs")
        self.notebook.add(self.tab_cheaters, text="Cheater Watchlist")
        
        graph_controls = tk.Frame(self.tab_graphs, pady=10)
        graph_controls.pack(fill="x")
        
        # Row 0: Chart Type & User Filter
        tk.Label(graph_controls, text="Chart Type:").grid(row=0, column=0, padx=5, pady=5)
        self.combo_chart = ttk.Combobox(graph_controls, values=["Bar Chart (Session Stats)", "Line Chart (Round History)"], state="readonly", width=25)
        self.combo_chart.current(0)
        self.combo_chart.grid(row=0, column=1, padx=5, pady=5)
        self.combo_chart.bind("<<ComboboxSelected>>", self.update_y_options)

        tk.Label(graph_controls, text="User Filter:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        
        # Dynamically fetch users from database
        users_list = ["All Users"]
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cur = conn.cursor()
            cur.execute("SELECT USERNAME FROM USERS WHERE ROLE = 'Player'")
            users_list.extend([r[0] for r in cur.fetchall()])
            conn.close()
        except Exception:
            pass # Fails safely to just "All Users" if DB isn't built yet
            
        self.combo_user = ttk.Combobox(graph_controls, values=users_list, state="readonly", width=15)
        self.combo_user.current(0)
        self.combo_user.grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        tk.Button(graph_controls, text="Generate Graph", bg="lightblue", font=("Arial", 10, "bold"), command=self.generate_graph).grid(row=0, column=4, rowspan=2, sticky="nsew", padx=15, pady=5)

        # Row 1: Y-Axis 
        tk.Label(graph_controls, text="Y-Axis / Data:").grid(row=1, column=0, padx=5, pady=5)
        self.combo_y = ttk.Combobox(graph_controls, state="readonly", width=30)
        self.combo_y.grid(row=1, column=1, columnspan=3, sticky="w", padx=5, pady=5)
        
        self.frame_y_bar = tk.Frame(graph_controls)
        self.bar_y_vars = {}
        for stat in ["Total Wagered", "Total Payout", "Net Profit", "Rounds Played", "Win %"]:
            var = tk.BooleanVar(value=(stat == "Total Wagered"))
            self.bar_y_vars[stat] = var
            tk.Checkbutton(self.frame_y_bar, text=stat, variable=var).pack(side="left", padx=5)
        
        # Row 2: Game Filter Checkboxes
        tk.Label(graph_controls, text="Games:").grid(row=2, column=0, padx=5, pady=5)
        self.frame_games = tk.Frame(graph_controls)
        self.frame_games.grid(row=2, column=1, columnspan=4, sticky="w")
        
        self.game_vars = {}
        for idx, g in enumerate(["Keno", "Slots", "Roulette", "Bingo", "Kla-Klok", "Ride The Bus"]):
            var = tk.BooleanVar(value=True)
            self.game_vars[g] = var
            tk.Checkbutton(self.frame_games, text=g, variable=var).pack(side="left", padx=5)

        # ---- Dropdown Initialization -----
        self.update_y_options()

        # ---- Canvas Setup -----
        self.fig, self.ax = plt.subplots(figsize=(8, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.tab_graphs)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=10)

        # ---- Cheater Watchlist UI -----
        tk.Label(self.tab_cheaters, text="Flagged Sessions (Abnormal Win %)", font=("Arial", 14, "bold"), fg="red").pack(pady=20)
        
        columns = ("Username", "Game", "Win %", "Session ID")
        self.cheater_tree = ttk.Treeview(self.tab_cheaters, columns=columns, show="headings", height=15)
        for col in columns:
            self.cheater_tree.heading(col, text=col)
            self.cheater_tree.column(col, anchor="center")
        self.cheater_tree.pack(fill="x", padx=20)



    # Dynamic Dropdown
    def update_y_options(self, event=None):
        if self.combo_chart.get() == "Bar Chart (Session Stats)":
            self.combo_y.grid_remove()
            self.frame_y_bar.grid(row=1, column=1, columnspan=3, sticky="w", padx=5, pady=5)
        else:
            self.frame_y_bar.grid_remove()
            self.combo_y.grid(row=1, column=1, columnspan=3, sticky="w", padx=5, pady=5)
            self.combo_y['values'] = ["Player Balance", "Net Profit", "Wager Amount", "Payout Amount"]
            self.combo_y.current(0)



    # Plotting Data on the Graphs
    def generate_graph(self):
        chart_type = self.combo_chart.get()
        user_filter = self.combo_user.get()

        self.ax.clear()
        
        # Check which boxes are ticked
        games_to_query = [g for g, var in self.game_vars.items() if var.get()]
        if not games_to_query:
            self.ax.text(0.5, 0.5, "Please select at least one game.", ha='center', va='center')
            self.fig.tight_layout()
            self.canvas.draw()
            return
            
        table_map = {
            "Keno": "KENO", "Slots": "SLOTS", "Roulette": "ROULETTE",
            "Bingo": "BINGO", "Kla-Klok": "KLAKLOK", "Ride The Bus": "RIDETHEBUS"
        }
        
        session_game_map = {
            "Keno": "Keno", "Slots": "Slots", "Roulette": "Roulette", 
            "Bingo": "Bingo", "Kla-Klok": "Kla-Klok", "Ride The Bus": "Ride The Bus"
        }
        
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            
            # ---- Bar Charts -----
            if chart_type == "Bar Chart (Session Stats)":
                selected_y = [stat for stat, var in self.bar_y_vars.items() if var.get()]
                if not selected_y:
                    self.ax.text(0.5, 0.5, "Please select at least one Y-Axis data point.", ha='center', va='center')
                    self.fig.tight_layout()
                    self.canvas.draw()
                    return
                
                if "Win %" in selected_y and len(selected_y) > 1:
                    messagebox.showwarning("Error", "Win percentage cannnot be compared alongside financial stats. Please select it alone.")
                    return

                x_labels = []

                if "Win %" in selected_y:
                    bar_data_1 = []
                    bar_data_2 = []
                    for game in games_to_query:
                        table_prefix = table_map[game]
                        try:
                            # Requires joining history tables to count actual wins
                            query = f"SELECT SUM(CASE WHEN OUTCOME = 'Win' THEN 1 ELSE 0 END), COUNT(*) FROM {table_prefix}_ROUNDS"
                            params = []
                            if user_filter != "All Users":
                                query += " WHERE USERNAME = ?"
                                params.append(user_filter)
                                
                            cursor.execute(query, params)
                            row = cursor.fetchone()
                            if row and row[1] > 0:
                                p_win_pct = (row[0] / row[1]) * 100
                                c_win_pct = 100 - p_win_pct
                                x_labels.append(game)
                                bar_data_1.append(p_win_pct)
                                bar_data_2.append(c_win_pct)
                        except sqlite3.OperationalError:
                            continue 
                            
                    if x_labels:
                        x = list(range(len(x_labels)))
                        width = 0.35
                        self.ax.bar([i - width/2 for i in x], bar_data_1, width, label="Player Win %", color='blue')
                        self.ax.bar([i + width/2 for i in x], bar_data_2, width, label="Casino Win %", color='green')
                        self.ax.set_xticks(x)
                        self.ax.set_xticklabels(x_labels)
                        self.ax.set_xlabel("Game Type")
                        self.ax.set_ylabel("Win Percentage")
                        self.ax.legend()
                    else:
                        self.ax.text(0.5, 0.5, "No Data Available", ha='center', va='center')
                        
                else:
                    collected_data = {stat: [] for stat in selected_y}
                    for game in games_to_query:
                        db_game_str = session_game_map[game]
                        query = "SELECT SUM(TOTAL_WAGERED), SUM(TOTAL_PAYOUT), SUM(NET_PROFIT), SUM(ROUNDS_PLAYED) FROM SESSION_STATS WHERE GAME_TYPE = ?"
                        params = [db_game_str]
                        if user_filter != "All Users":
                            query += " AND USERNAME = ?"
                            params.append(user_filter)
                            
                        cursor.execute(query, params)
                        row = cursor.fetchone()
                        if row and any(val is not None for val in row):
                            x_labels.append(game)
                            if "Total Wagered" in selected_y: collected_data["Total Wagered"].append(row[0] or 0)
                            if "Total Payout" in selected_y: collected_data["Total Payout"].append(row[1] or 0)
                            if "Net Profit" in selected_y: collected_data["Net Profit"].append(row[2] or 0)
                            if "Rounds Played" in selected_y: collected_data["Rounds Played"].append(row[3] or 0)
                            
                    if x_labels:
                        x = list(range(len(x_labels)))
                        n_bars = len(selected_y)
                        total_width = 0.8
                        bar_width = total_width / n_bars
                        colors = ['blue', 'green', 'purple', 'orange']
                        
                        for i, stat in enumerate(selected_y):
                            offsets = [pos - (total_width/2) + (bar_width/2) + (i * bar_width) for pos in x]
                            self.ax.bar(offsets, collected_data[stat], bar_width, label=stat, color=colors[i % len(colors)])
                            
                        self.ax.set_xticks(x)
                        self.ax.set_xticklabels(x_labels)
                        self.ax.set_xlabel("Game Type")
                        self.ax.set_ylabel("Amount / Count")
                        self.ax.legend()
                    else:
                        self.ax.text(0.5, 0.5, "No Data Available", ha='center', va='center')


            # ---- Line Charts (X = Round, Legend = Game Type) -----
            elif chart_type == "Line Chart (Round History)":
                y_axis = self.combo_y.get()
                col_map = {"Player Balance": "END_BALANCE", "Net Profit": "NET_PROFIT", "Wager Amount": "WAGER", "Payout Amount": "PAYOUT"}
                db_col = col_map.get(y_axis)
                
                data_found = False
                for game in games_to_query:
                    table_prefix = table_map[game]
                    try:
                        query = f"SELECT SESSION_ID, {db_col} FROM {table_prefix}_ROUNDS"
                        params = []
                        if user_filter != "All Users":
                            query += " WHERE USERNAME = ?"
                            params.append(user_filter)
                            
                        cursor.execute(query, params)
                        rows = cursor.fetchall()
                        if rows:                            
                            data_found = True
                            sessions_dict = {}
                            for sid, val in rows:
                                if sid not in sessions_dict: sessions_dict[sid] = []
                                sessions_dict[sid].append(val)
                            
                            max_rounds = max(len(v) for v in sessions_dict.values())
                            avg_data = []
                            for i in range(max_rounds):
                                vals_at_i = [v[i] for v in sessions_dict.values() if i < len(v)]
                                avg_data.append(sum(vals_at_i) / len(vals_at_i))
                                
                            label_str = f"{game}" if user_filter == "All Users" else f"{game} ({user_filter})"
                            self.ax.plot(range(1, max_rounds+1), avg_data, label=label_str)
                    except sqlite3.OperationalError:
                        continue # Skip if table doesn't exist yet
                
                if data_found:
                    self.ax.set_xlabel("Round Number (Chronological)")
                    self.ax.set_ylabel(y_axis)
                    self.ax.legend()
                    if y_axis == "Net Profit":
                        self.ax.axhline(0, color='red', linestyle='--') # 0 profit baseline
                else:
                    self.ax.text(0.5, 0.5, "No Data Available", ha='center', va='center')

            # ---- Graph Renderer -----
            self.ax.grid(True, linestyle='--', alpha=0.7)
            self.ax.set_title("Financial Overview")
            self.fig.tight_layout()
            self.canvas.draw()
            conn.close()
            
        except sqlite3.OperationalError as e:
            messagebox.showerror("Error", f"Query failed: {e}")



    # Cheater Watchlist
    def refresh_cheaters(self):
        for item in self.cheater_tree.get_children():
            self.cheater_tree.delete(item)
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            cheaters = []
            
            games = [("KENO", "Keno"), ("SLOTS", "Slots"), ("ROULETTE", "Roulette"), ("BINGO", "Bingo"), 
                     ("KLAKLOK", "Kla-Klok"), ("RIDETHEBUS", "Ride The Bus")]
            for table_prefix, display_name in games:
                try:
                    cursor.execute(f"""
                        SELECT s.USERNAME, s.GAME_TYPE, 
                               (CAST(SUM(CASE WHEN r.OUTCOME = 'Win' THEN 1 ELSE 0 END) AS FLOAT) / s.ROUNDS_PLAYED) * 100 AS WIN_PCT, 
                               s.SESSION_ID
                        FROM SESSION_STATS s
                        JOIN {table_prefix}_ROUNDS r ON s.SESSION_ID = r.SESSION_ID
                        WHERE s.GAME_TYPE = ? AND s.ROUNDS_PLAYED > 0
                        GROUP BY s.SESSION_ID
                        HAVING WIN_PCT > 40.0
                    """, (display_name,))
                    cheaters.extend(cursor.fetchall())
                except sqlite3.OperationalError:
                    continue
            conn.close()
            
            # Add real database cheaters
            for row in sorted(cheaters, key=lambda x: x[2], reverse=True):
                formatted_row = (row[0], row[1], f"{row[2]:.2f}%", row[3])
                self.cheater_tree.insert("", "end", values=formatted_row)

            # Add temporary Lounge cheaters
            if hasattr(self.master, 'transient_cheaters'):
                for cheater in self.master.transient_cheaters:
                    self.cheater_tree.insert("", "end", values=(cheater, "Lounge", "100.00%", ""))

        except sqlite3.OperationalError as e:
            print(f"Database Error: {e}")

    # Running the simulations
    def run_simulations(self):
        
        # For each game, have a backup exception for different file structure if game fails to load
        try:
            from Games.Keno.Keno import simulate_keno_rounds
        except ImportError:
            try: from Keno import simulate_keno_rounds
            except ImportError: simulate_keno_rounds = None
            
        try:
            from Games.Slots.Slots import simulate_slots_rounds
        except ImportError:
            try: from Slots import simulate_slots_rounds
            except ImportError: simulate_slots_rounds = None
            
        try:
            from Games.Roulette.Roulette import simulate_roulette_rounds
        except ImportError:
            try: from Roulette import simulate_roulette_rounds
            except ImportError: simulate_roulette_rounds = None

        try:
            from Games.Bingo.Bingo import simulate_bingo_rounds
        except ImportError: 
            try: from Bingo import simulate_bingo_rounds
            except ImportError: simulate_bingo_rounds = None
            
        try:
            from Games.Kla_Klok.Kla_Klok import simulate_klaklok_rounds
        except ImportError:
            try: from Kla_Klok import simulate_klaklok_rounds
            except ImportError: simulate_klaklok_rounds = None
            
        try:
            from Games.Ride_The_Bus.Ride_The_Bus import simulate_ride_the_bus_rounds
        except ImportError:
            try: from Ride_The_Bus import simulate_ride_the_bus_rounds
            except ImportError: simulate_ride_the_bus_rounds = None

        # Round simulation
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            cursor.execute("SELECT USERNAME, BALANCE FROM USERS WHERE ROLE = 'Player'")
            players = cursor.fetchall()

            for player_name, balance in players:
                # Run simulations using the initial balance. 
                # (We purposely do NOT update the USERS table at the end of this loop)
                
                if simulate_keno_rounds:
                    k_stats, k_hist = simulate_keno_rounds(100, balance)
                    self.log_bot_data(cursor, player_name, "Keno", "KENO_ROUNDS", k_stats, k_hist, balance)

                if simulate_slots_rounds:
                    s_stats, s_hist = simulate_slots_rounds(100, balance)
                    self.log_bot_data(cursor, player_name, "Slots", "SLOTS_ROUNDS", s_stats, s_hist, balance)

                if simulate_roulette_rounds:
                    r_stats, r_hist = simulate_roulette_rounds(100, balance)
                    self.log_bot_data(cursor, player_name, "Roulette", "ROULETTE_ROUNDS", r_stats, r_hist, balance)
                
                if simulate_bingo_rounds:
                    b_stats, b_hist = simulate_bingo_rounds(100, balance)
                    self.log_bot_data(cursor, player_name, "Bingo", "BINGO_ROUNDS", b_stats, b_hist, balance)
                    
                if simulate_klaklok_rounds:
                    kk_stats, kk_hist = simulate_klaklok_rounds(100, balance)
                    self.log_bot_data(cursor, player_name, "Kla-Klok", "KLAKLOK_ROUNDS", kk_stats, kk_hist, balance)
                    
                if simulate_ride_the_bus_rounds:
                    rtb_stats, rtb_hist = simulate_ride_the_bus_rounds(100, balance)
                    self.log_bot_data(cursor, player_name, "Ride The Bus", "RIDETHEBUS_ROUNDS", rtb_stats, rtb_hist, balance)
                
            conn.commit()
            conn.close()
            
            self.refresh_cheaters()
            messagebox.showinfo("Simulation Complete", "Populated data for each game and user 100 times")
            
        except sqlite3.OperationalError as e:
            messagebox.showerror("Error", f"Failed to run simulation: {e}")



    def log_bot_data(self, cursor, player_name, game_name, round_table, stats, history, original_balance):
        if stats["total_rounds_played"] == 0: return
        
        cursor.execute("""
            INSERT INTO SESSION_STATS (
                USERNAME, GAME_TYPE, ROUNDS_PLAYED, TOTAL_WAGERED, 
                TOTAL_PAYOUT, NET_PROFIT, PEAK_BALANCE, FINAL_BALANCE
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            player_name, game_name, stats["total_rounds_played"], 
            stats["total_wagered"], stats["total_payout"], 
            stats["total_net_profit"], stats["peak_balance"], original_balance + stats["total_net_profit"]
        ))
        session_id = cursor.lastrowid
        
        for rd in history:
            cursor.execute(f"""
                INSERT INTO {round_table} (
                    SESSION_ID, USERNAME, WAGER, PAYOUT, NET_PROFIT, END_BALANCE, OUTCOME
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id, player_name, rd["round_wager"], rd["round_payout"], 
                rd["round_net_profit"], rd["round_end_balance"], rd["round_outcome"]
            ))



    def wipe_game_data(self):
        confirm = messagebox.askyesno("Confirm Data Wipe", "Are you sure you want to delete all session stats and game history?\n\nUser accounts and balances will remain intact.")
        if confirm:
            try:
                conn = sqlite3.connect("Casino_Data.db")
                cursor = conn.cursor()
                
                games = ["KENO", "SLOTS", "ROULETTE", "BINGO", "KLAKLOK", "RIDETHEBUS"]
                for game in games:
                    cursor.execute(f"DELETE FROM {game}_ROUNDS")
                
                cursor.execute("DELETE FROM SESSION_STATS")
                cursor.execute("DELETE FROM sqlite_sequence") # Resets the IDs back to 1
                
                conn.commit()
                conn.close()
                self.refresh_cheaters()
                self.ax.clear()
                self.canvas.draw()
                messagebox.showinfo("Success", "All game data has been reset.")
            except sqlite3.OperationalError as e:
                messagebox.showerror("Error", f"Failed to wipe data: {e}")



    def logout(self):
        self.master.current_user = None
        self.master.user_role = None
        self.master.switch_frame(LoginFrame)




#____________________________________________________________________________________________________
# SECTION 7: EXECUTION

if __name__ == "__main__":
    app = CasinoApp()
    app.mainloop()