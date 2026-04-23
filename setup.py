# =============================================================
# Task 1 - setup.py
# Creates the Nyondo Stock database from scratch
# Run this FIRST before any other file
# Command: python3 setup.py
# =============================================================

import sqlite3
import os

# ------------------------------------------------------------------
# Connect to (or create) the database file
# If the file does not exist, sqlite3 creates it automatically
# ------------------------------------------------------------------
DB = 'nyondo_stock.db'

# Remove old database so we always start fresh
if os.path.exists(DB):
    os.remove(DB)
    print("Old database removed.")

conn = sqlite3.connect(DB)

# row_factory = sqlite3.Row lets us access columns by name
# e.g.  row['name']  instead of  row[0]
conn.row_factory = sqlite3.Row

# ------------------------------------------------------------------
# CREATE TABLE products
#
# This SQL command defines the structure of the products table.
# It tells the database what columns exist and what rules apply.
#
# id          - a unique number for each product
#               INTEGER = whole number
#               PRIMARY KEY = this column identifies each row uniquely
#               AUTOINCREMENT = the database assigns this number
#                               automatically, starting from 1
#                               You never type the id yourself.
#
# name        - the product name, e.g. "Cement (bag)"
#               TEXT = any text string
#               NOT NULL = this field is required.
#                          The database will REJECT a row
#                          that has no name.
#
# description - a longer description of the product
#               TEXT = any text string
#               No NOT NULL, so it is optional (can be left empty)
#
# cost_price  - how much Nyondo paid for the product
#               REAL = a decimal number (e.g. 28000.0)
#               NOT NULL = required, cannot be empty
#
# sell_price  - how much Nyondo sells it for
#               REAL = decimal number
#               NOT NULL = required
#
# stock       - how many units are in the store
#               INTEGER = whole number
#               DEFAULT 0 = if you don't provide a value,
#                            the database uses 0 automatically
# ------------------------------------------------------------------
conn.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT    NOT NULL,
        description TEXT,
        cost_price  REAL    NOT NULL,
        sell_price  REAL    NOT NULL,
        stock       INTEGER DEFAULT 0
    )
''')

# ------------------------------------------------------------------
# CREATE TABLE users
#
# Stores the staff who log into the system.
#
# id       - unique number, assigned automatically
# username - the login name, e.g. "fatuma"
#            UNIQUE = no two users can have the same username.
#                     The database rejects duplicates.
# password - the password (plain text for now - we fix this Day 4)
# role     - what the user is allowed to do: admin, manager, attendant
#            DEFAULT 'attendant' = if no role is given,
#                                   the database uses 'attendant'
# ------------------------------------------------------------------
conn.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT    NOT NULL UNIQUE,
        password TEXT    NOT NULL,
        role     TEXT    DEFAULT 'attendant'
    )
''')

# ------------------------------------------------------------------
# INSERT INTO products
#
# INSERT INTO says which table to add rows to.
# (name, description, cost_price, sell_price, stock) lists
# which columns we are providing values for.
# We do NOT include 'id' because AUTOINCREMENT handles it.
#
# VALUES lists the actual data for each row.
# Each set of brackets () is one row.
# Inserting multiple rows in one command is faster than
# running INSERT five separate times.
# ------------------------------------------------------------------
conn.executemany(
    'INSERT INTO products (name, description, cost_price, sell_price, stock) VALUES (?, ?, ?, ?, ?)',
    [
        ('Cement (bag)',  'Portland cement 50kg bag',        28000, 35000, 500),
        ('Iron Sheet 3m', 'Gauge 30 roofing sheet 3m long',  85000, 110000, 120),
        ('Paint 5L',      'Exterior wall paint white 5L',    45000, 60000,  80),
        ('Nails 1kg',     'Common wire nails 1kg pack',       8000, 12000, 300),
        ('Timber 2x4',    'Pine timber plank 2x4 per metre', 18000, 25000,  60),
    ]
    # Notice: we use ? placeholders even here, not f-strings
    # This is the correct habit - always use ? for values
)

# ------------------------------------------------------------------
# INSERT INTO users
#
# Same pattern as products.
# We do not include 'id' - AUTOINCREMENT handles it.
# We do not include 'role' for the last two - DEFAULT 'attendant' applies.
# ------------------------------------------------------------------
conn.executemany(
    'INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
    [
        ('admin',  'admin123', 'admin'),
        ('fatuma', 'pass456',  'attendant'),
        ('wasswa', 'pass789',  'manager'),
        ('aisha',  'qwerty',   'attendant'),
    ]
)

# Save all changes to disk
# Without commit(), the data exists only in memory and is lost
conn.commit()

# ------------------------------------------------------------------
# SELECT * FROM products
#
# SELECT = read/retrieve data from the database
# *      = give me ALL columns (id, name, description, cost_price, etc.)
# FROM   = which table to read from
#
# This confirms that all 5 products were inserted correctly
# ------------------------------------------------------------------
print("\nAll products in the database:")
rows = conn.execute('SELECT * FROM products').fetchall()
for row in rows:
    print(f"  [{row['id']}] {row['name']:20s}  "
          f"cost={row['cost_price']:>8,.0f}  "
          f"sell={row['sell_price']:>8,.0f}  "
          f"stock={row['stock']}")

print(f"\nTotal: {len(rows)} products")

print("\nAll users in the database:")
users = conn.execute('SELECT id, username, role FROM users').fetchall()
for u in users:
    print(f"  [{u['id']}] {u['username']:10s}  role={u['role']}")

conn.close()
print("\nDone. Run 'python3 queries.py' next.")
