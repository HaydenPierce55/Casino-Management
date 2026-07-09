import sqlite3







# ===== DATABASE SETUP =====
conn = sqlite3.connect("Casino_Database.db")
cursor = conn.cursor()
database = conn
