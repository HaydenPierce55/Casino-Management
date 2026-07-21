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

PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DIR_SCRIPT = Path(__file__).parent.resolve()
DIR_ASSETS = DIR_SCRIPT / "Assets"
DIR_GUI = DIR_ASSETS / "GUI"
DIR_ICONS = DIR_GUI / "Game_Icons"

image_paths = {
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

        # Exit application force kill
        self.protocol("WM_DELETE_WINDOW", self.force_quit)
        
        # Session state variables
        self.current_user = None
        self.user_role = None
        self.user_balance = 0.0

        # In-Memory Balance Cache
        self.session_balances = {}
        
        self.current_frame = None
        
        # Launch directly into the login screen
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
        
        # 2. Apply the frame's preferred state (zoomed vs normal)
        if hasattr(self.current_frame, 'target_state'):
            self.state(self.current_frame.target_state)
        else:
            self.state('normal')
            
        # 3. Apply the frame's preferred dimensions (if not zoomed)
        if hasattr(self.current_frame, 'target_geometry') and self.state() != 'zoomed':
            self.geometry(self.current_frame.target_geometry)
            
        # 4. Pack the frame into the master window
        self.current_frame.pack(fill="both", expand=True)

    def return_to_hub(self):
        # Sync current balance to the runtime cache before swapping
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
    target_geometry = '325x225'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        # Username row
        self.username_label = tk.Label(self, text="Username:")
        self.username_label.grid(row=0, column=0, padx=10, pady=10, sticky="e")
        
        self.username_entry = tk.Entry(self, width=30)
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Password row
        self.password_label = tk.Label(self, text="Password:")
        self.password_label.grid(row=1, column=0, padx=10, pady=10, sticky="e")
        
        self.password_entry = tk.Entry(self, width=30, show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # Login button
        self.login_button = tk.Button(self, text="Login", command=self.login)
        self.login_button.grid(row=2, column=0, columnspan=2, pady=15)

        # Create Account Button
        self.create_acc_button = tk.Button(self, text="Create New Player", width=15, command=self.go_to_create_user)
        self.create_acc_button.grid(row=3, column=0, columnspan=2, pady=5)
        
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
                
                # Check runtime cache. If new session, pull from DB. Otherwise, pull from cache.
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
                messagebox.showerror("Login Failed", "Incorrect username and/or password.")
                self.password_entry.delete(0, tk.END)
                self.password_entry.focus()
                
        except sqlite3.OperationalError:
            messagebox.showerror("Database Error", "Casino_Data.db not found! Run your DB script first.")

    def go_to_create_user(self):
        self.master.unbind("<Return>")
        self.master.switch_frame(CreateUserFrame)

#____________________________________________________________________________________________________
# SECTION 4: CREATE USER VIEW

class CreateUserFrame(tk.Frame):
    target_state = 'normal'
    target_geometry = '325x225'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        tk.Label(self, text="Create Player Account", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=10)
        
        tk.Label(self, text="Username:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.new_user_entry = tk.Entry(self, width=25)
        self.new_user_entry.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(self, text="Password:").grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.new_pass_entry = tk.Entry(self, width=25)
        self.new_pass_entry.grid(row=2, column=1, padx=10, pady=5)
        
        tk.Label(self, text="Starting Wallet ($):").grid(row=3, column=0, padx=10, pady=5, sticky="e")
        self.new_wallet_entry = tk.Entry(self, width=25)
        self.new_wallet_entry.grid(row=3, column=1, padx=10, pady=5)
        
        # Action Buttons
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15)
        
        tk.Button(btn_frame, text="Cancel", width=10, command=self.cancel).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Submit", width=10, bg="green", fg="white", command=self.submit_user).pack(side="left", padx=5)
        
    def submit_user(self):
        """Validates inputs and injects the new player into the SQLite Database."""
        username = self.new_user_entry.get().strip()
        password = self.new_pass_entry.get().strip()
        wallet_str = self.new_wallet_entry.get().strip()
        
        if not username or not password or not wallet_str:
            messagebox.showwarning("Missing Fields", "Please fill out all fields.")
            return
            
        try:
            wallet_balance = float(wallet_str)
            if wallet_balance < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Wallet balance must be a positive number.")
            return
            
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
            
            messagebox.showinfo("Success", f"Player '{username}' created successfully!")
            self.master.switch_frame(LoginFrame) 
            
        except sqlite3.OperationalError:
            messagebox.showerror("Database Error", "Could not connect to Casino_Data.db.")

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
        # Welcome Header
        welcome_frame = ttk.Frame(self)
        welcome_frame.pack(fill=tk.X, pady=(30, 10))

        ttk.Label(welcome_frame, text=f"Welcome {self.master.current_user}!", font=("Arial", 28, "bold")).pack()
        ttk.Label(welcome_frame, text="Enter a game room below", font=("Arial", 16)).pack(pady=5)

        # Balance display
        balance_frame = ttk.Frame(self)
        balance_frame.pack(fill=tk.X, pady=(0, 20))
        ttk.Label(balance_frame, text=f"Current Balance: ${self.master.user_balance:,.2f}", font=("Arial", 22, "bold")).pack()

        # Games Grid (Centered)
        games_frame = ttk.Frame(self)
        games_frame.pack(expand=True)

        btn_row = 0
        btn_col = 0
        
        for game_name, img_path in image_paths.items():
            try:
                original = Image.open(img_path)
                resized = original.resize((100, 100)) # Increased icon size
                photo = ImageTk.PhotoImage(resized)

                btn = ttk.Button(
                    games_frame,
                    text=game_name,
                    image=photo,
                    compound="top",
                    command=lambda g=game_name: self.open_game(g)
                )
                btn.image = photo 
                # Increased padding to space buttons out and make them larger
                btn.grid(row=btn_row, column=btn_col, padx=25, pady=25, ipadx=15, ipady=10)

                # Button Grid: 2 rows x 3 columns for better centered spacing
                btn_col += 1
                if btn_col > 2:
                    btn_col = 0
                    btn_row += 1

            except FileNotFoundError:
                ttk.Button(games_frame, text=game_name, command=lambda g=game_name: self.open_game(g)).grid(row=btn_row, column=btn_col, padx=25, pady=25, ipadx=15, ipady=10)

        # Bottom Actions
        action_frame = ttk.Frame(self)
        action_frame.pack(side="bottom", pady=40)
        
        ttk.Button(action_frame, text="Enter Lounge", command=self.open_lounge).pack(side="left", padx=10)
        ttk.Button(action_frame, text="Logout", command=self.logout).pack(side="left", padx=10)

    def open_game(self, game_name: str):
        """Route to the correct game frame"""
        if game_name == "Keno":
            try:
                from Games.Keno.Keno import KenoGameFrame
            except ImportError:
                from Keno import KenoGameFrame
            self.master.switch_frame(KenoGameFrame)
        elif game_name == "Slots":
            try:
                from Games.Slots.Slots import SlotsGameFrame
            except ImportError:
                from Slots import SlotsGameFrame
            self.master.switch_frame(SlotsGameFrame)
        elif game_name == "Roulette":
            try:
                from Games.Roulette.Roulette import RouletteGameFrame
            except ImportError:
                from Roulette import RouletteGameFrame
            self.master.switch_frame(RouletteGameFrame)
        else:
            messagebox.showinfo("Coming Soon", f"{game_name} is not implemented yet.")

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
# SECTION 5.5: THE LOUNGE

class LoungeFrame(tk.Frame):
    target_state = 'zoomed'

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        # Creates a temporary memory set if it doesn't exist yet for this runtime
        if not hasattr(self.master, 'transient_cheaters'):
            self.master.transient_cheaters = set()
            
        self.create_gui()

    def create_gui(self):
        tk.Label(self, text="The Casino Lounge", font=("Arial", 36, "bold"), fg="gold").pack(pady=(100, 20))
        
        self.btn_frame = tk.Frame(self)
        self.btn_frame.pack(pady=40)

        self.sit_btn = tk.Button(self.btn_frame, text="Sit", font=("Arial", 12), width=25, height=2, command=self.sit)
        self.sit_btn.pack(pady=10)
        
        # Created but intentionally not packed yet
        self.drink_btn = tk.Button(self.btn_frame, text="Order a drink", font=("Arial", 12), width=25, height=2, command=self.order_drink)
        
        tk.Button(self.btn_frame, text="Confess to Cheating", font=("Arial", 12), width=25, height=2, fg="red", command=self.confess).pack(pady=10)
        
        tk.Button(self, text="← Leave Lounge", font=("Arial", 12, "bold"), bg="#ffcccc", width=20, height=2, command=self.leave).pack(pady=50)

    def sit(self):
        # Injects the drink button into the UI directly underneath the sit button
        self.drink_btn.pack(after=self.sit_btn, pady=10)
        messagebox.showinfo("Lounge", "You sit down at a booth.")

    def order_drink(self):
        messagebox.showinfo("Lounge", "The bartender nods and slides you a drink.")

    def confess(self):
        confirm = messagebox.askyesno("Confession", "Are you sure you want to loudly confess to counting cards?")
        if confirm:
            self.master.transient_cheaters.add(self.master.current_user)
            messagebox.showwarning("Busted", "The pit boss overhears you...\n\nYour account has been flagged on the Admin Watchlist!")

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
        
        # Right Panel: Display (Graphs and Cheaters)
        self.frame_display = tk.Frame(self, padx=20, pady=20)
        self.frame_display.pack(side="right", fill="both", expand=True)

        self.setup_controls()
        self.setup_display()
        self.refresh_cheaters()

    def setup_controls(self):
        tk.Label(self.frame_controls, text="ADMIN DASHBOARD", font=("Arial", 16, "bold"), bg="#F0F0F0").pack(pady=20)
        
        tk.Label(self.frame_controls, text="Simulation Controls", font=("Arial", 12, "bold", "underline"), bg="#F0F0F0").pack(anchor="w", pady=(20, 10))
        tk.Button(self.frame_controls, text="Run 100x Simulations", font=("Arial", 11, "bold"), bg="orange", height=2, command=self.run_simulations).pack(fill="x", pady=10)
        
        tk.Label(self.frame_controls, text="Database Management", font=("Arial", 12, "bold", "underline"), bg="#F0F0F0").pack(anchor="w", pady=(30, 10))
        tk.Button(self.frame_controls, text="Wipe All Game Data", font=("Arial", 11, "bold"), bg="#ff4d4d", fg="white", height=2, command=self.wipe_game_data).pack(fill="x", pady=10)
        
        tk.Button(self.frame_controls, text="Logout", command=self.logout).pack(side="bottom", pady=20, fill="x")

    def setup_display(self):
        self.notebook = ttk.Notebook(self.frame_display)
        self.notebook.pack(fill="both", expand=True)
        
        self.tab_graphs = tk.Frame(self.notebook)
        self.tab_cheaters = tk.Frame(self.notebook)
        
        self.notebook.add(self.tab_graphs, text="Financial Graphs")
        self.notebook.add(self.tab_cheaters, text="Cheater Watchlist")
        
        # --- MATPLOTLIB DYNAMIC GUI ---
        graph_controls = tk.Frame(self.tab_graphs, pady=10)
        graph_controls.pack(fill="x")
        
        tk.Label(graph_controls, text="Chart Type:").grid(row=0, column=0, padx=5, pady=5)
        self.combo_chart = ttk.Combobox(graph_controls, values=["Bar Chart (Session Stats)", "Line Chart (Round History)"], state="readonly", width=25)
        self.combo_chart.current(0)
        self.combo_chart.grid(row=0, column=1, padx=5, pady=5)
        self.combo_chart.bind("<<ComboboxSelected>>", self.update_y_options)

        tk.Label(graph_controls, text="Y-Axis / Data:").grid(row=0, column=2, padx=5, pady=5)
        self.combo_y = ttk.Combobox(graph_controls, state="readonly", width=30)
        self.combo_y.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(graph_controls, text="Game Filter:").grid(row=1, column=0, padx=5, pady=5)
        self.combo_game = ttk.Combobox(graph_controls, values=["All Games", "Keno", "Slots", "Roulette"], state="readonly", width=15)
        self.combo_game.current(0)
        self.combo_game.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(graph_controls, text="Session ID (Line Charts):").grid(row=1, column=2, padx=5, pady=5)
        self.entry_session = ttk.Entry(graph_controls, width=15)
        self.entry_session.grid(row=1, column=3, padx=5, pady=5, sticky="w")
        tk.Label(graph_controls, text="(Leave blank for All Sessions Average)", font=("Arial", 8, "italic")).grid(row=1, column=3, padx=110, sticky="w")

        tk.Button(graph_controls, text="Generate Graph", bg="lightblue", font=("Arial", 10, "bold"), command=self.generate_graph).grid(row=0, column=4, rowspan=2, sticky="nsew", padx=15, pady=5)

        # Initialize Dropdowns
        self.update_y_options()

        # Canvas Setup
        self.fig, self.ax = plt.subplots(figsize=(8, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.tab_graphs)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=10)

        # --- CHEATER WATCHLIST UI ---
        tk.Label(self.tab_cheaters, text="Flagged Sessions (Abnormal Win %)", font=("Arial", 14, "bold"), fg="red").pack(pady=20)
        
        columns = ("Username", "Game", "Win %", "Session ID")
        self.cheater_tree = ttk.Treeview(self.tab_cheaters, columns=columns, show="headings", height=15)
        for col in columns:
            self.cheater_tree.heading(col, text=col)
            self.cheater_tree.column(col, anchor="center")
        self.cheater_tree.pack(fill="x", padx=20)

    # --- DYNAMIC DROPDOWN LOGIC ---
    def update_y_options(self, event=None):
        """Changes the available Y-Axis data based on the selected Chart Type."""
        if self.combo_chart.get() == "Bar Chart (Session Stats)":
            self.combo_y['values'] = ["Total Wagered vs. Total Won", "Player Win % vs. Casino Win %", "Total Net Profit", "Total Rounds Played"]
        else:
            self.combo_y['values'] = ["Player Balance", "Net Profit", "Wager Amount", "Payout Amount"]
        self.combo_y.current(0)

    # --- PLOTTING LOGIC ---
    def generate_graph(self):
        chart_type = self.combo_chart.get()
        y_axis = self.combo_y.get()
        game_filter = self.combo_game.get()
        session_id = self.entry_session.get().strip()

        self.ax.clear()
        
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            
            games_to_query = ["KENO", "SLOTS", "ROULETTE"] if game_filter == "All Games" else [game_filter.upper()]

            # ---------------------------------------------------------
            # 1. BAR CHARTS (X = Game Type, Y = Session Stats)
            # ---------------------------------------------------------
            if chart_type == "Bar Chart (Session Stats)":
                x_labels = []
                bar_data_1 = []
                bar_data_2 = []
                
                for game in games_to_query:
                    if y_axis == "Total Wagered vs. Total Won":
                        cursor.execute("SELECT SUM(TOTAL_WAGERED), SUM(TOTAL_PAYOUT) FROM SESSION_STATS WHERE GAME_TYPE = ?", (game.capitalize(),))
                        row = cursor.fetchone()
                        if row and row[0] is not None:
                            x_labels.append(game.capitalize())
                            bar_data_1.append(row[0])
                            bar_data_2.append(row[1])
                            
                    elif y_axis == "Player Win % vs. Casino Win %":
                        try:
                            # Requires joining history tables to count actual wins
                            cursor.execute(f"""
                                SELECT SUM(CASE WHEN OUTCOME = 'Win' THEN 1 ELSE 0 END), COUNT(*)
                                FROM {game}_ROUNDS
                            """)
                            row = cursor.fetchone()
                            if row and row[1] > 0:
                                p_win_pct = (row[0] / row[1]) * 100
                                c_win_pct = 100 - p_win_pct
                                x_labels.append(game.capitalize())
                                bar_data_1.append(p_win_pct)
                                bar_data_2.append(c_win_pct)
                        except sqlite3.OperationalError:
                            continue # Table might not exist yet

                    elif y_axis in ["Total Net Profit", "Total Rounds Played"]:
                        col = "NET_PROFIT" if y_axis == "Total Net Profit" else "ROUNDS_PLAYED"
                        cursor.execute(f"SELECT SUM({col}) FROM SESSION_STATS WHERE GAME_TYPE = ?", (game.capitalize(),))
                        row = cursor.fetchone()
                        if row and row[0] is not None:
                            x_labels.append(game.capitalize())
                            bar_data_1.append(row[0])

                if x_labels:
                    x = range(len(x_labels))
                    width = 0.35
                    if bar_data_2: # Double Bar Graph
                        lbl_1 = "Total Wagered" if "Wagered" in y_axis else "Player Win %"
                        lbl_2 = "Total Won" if "Wagered" in y_axis else "Casino Win %"
                        self.ax.bar([i - width/2 for i in x], bar_data_1, width, label=lbl_1, color='blue')
                        self.ax.bar([i + width/2 for i in x], bar_data_2, width, label=lbl_2, color='green')
                        self.ax.legend()
                    else: # Single Bar Graph
                        self.ax.bar(x, bar_data_1, width, color='purple')
                        
                    self.ax.set_xticks(x)
                    self.ax.set_xticklabels(x_labels)
                    self.ax.set_xlabel("Game Type")
                    self.ax.set_ylabel(y_axis)
                else:
                    self.ax.text(0.5, 0.5, "No Data Available", ha='center', va='center')

            # ---------------------------------------------------------
            # 2. LINE CHARTS (X = Round Number, Legend = Game Type)
            # ---------------------------------------------------------
            elif chart_type == "Line Chart (Round History)":
                col_map = {"Player Balance": "END_BALANCE", "Net Profit": "NET_PROFIT", "Wager Amount": "WAGER", "Payout Amount": "PAYOUT"}
                db_col = col_map.get(y_axis)
                
                data_found = False
                for game in games_to_query:
                    try:
                        if session_id:
                            # Plot a specific isolated session
                            cursor.execute(f"SELECT {db_col} FROM {game}_ROUNDS WHERE SESSION_ID = ? ORDER BY ROUND_ID", (session_id,))
                            rows = cursor.fetchall()
                            if rows:
                                data_found = True
                                self.ax.plot(range(1, len(rows)+1), [r[0] for r in rows], marker='o', label=f"{game.capitalize()} (Session {session_id})")
                        else:
                            # Average across all sessions for a smooth aggregated trend line
                            cursor.execute(f"SELECT SESSION_ID, {db_col} FROM {game}_ROUNDS ORDER BY ROUND_ID")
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
                                    
                                self.ax.plot(range(1, max_rounds+1), avg_data, label=f"{game.capitalize()} (All Sessions Avg)")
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

            # Render
            self.ax.set_title(f"{y_axis} Overview")
            self.fig.tight_layout()
            self.canvas.draw()
            conn.close()
            
        except sqlite3.OperationalError as e:
            messagebox.showerror("Database Error", f"Query failed: {e}")

    # --- WATCHLIST LOGIC ---
    def refresh_cheaters(self):
        for item in self.cheater_tree.get_children():
            self.cheater_tree.delete(item)
        try:
            conn = sqlite3.connect("Casino_Data.db")
            cursor = conn.cursor()
            cheaters = []
            
            games = [("KENO", "Keno"), ("SLOTS", "Slots"), ("ROULETTE", "Roulette")]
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
            
            # Populate real database cheaters
            for row in sorted(cheaters, key=lambda x: x[2], reverse=True):
                formatted_row = (row[0], row[1], f"{row[2]:.2f}%", row[3])
                self.cheater_tree.insert("", "end", values=formatted_row)
                
            # Populate temporary Lounge cheaters
            if hasattr(self.master, 'transient_cheaters'):
                for cheater in self.master.transient_cheaters:
                    self.cheater_tree.insert("", "end", values=(cheater, "Lounge", "100.00%", ""))
                    
        except sqlite3.OperationalError as e:
            print(f"Database Error: {e}")

    # --- SIMULATION BOT LOGIC ---
    def run_simulations(self):
        """Runs headless bots safely without overwriting the user's saved DB balance."""
        
        # 1. Safely attempt imports dealing with both potential file structures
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
                
            conn.commit()
            conn.close()
            
            self.refresh_cheaters()
            messagebox.showinfo("Simulation Complete", "Populated data")
            
        except sqlite3.OperationalError as e:
            messagebox.showerror("Database Error", f"Failed to run simulation: {e}")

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
        confirm = messagebox.askyesno("Confirm Data Wipe", "Are you sure you want to delete all session stats and game history?\n\nUser accounts and balances will NOT be deleted.")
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
                messagebox.showinfo("Success", "All game data and table sequences have been wiped clean.")
            except sqlite3.OperationalError as e:
                messagebox.showerror("Database Error", f"Failed to wipe data: {e}")

    def logout(self):
        self.master.current_user = None
        self.master.user_role = None
        self.master.switch_frame(LoginFrame)

#____________________________________________________________________________________________________
# SECTION 7: EXECUTION

if __name__ == "__main__":
    app = CasinoApp()
    app.mainloop()