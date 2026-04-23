# =============================================================
# Task 4 - secure.py
# The fixed versions of the vulnerable functions
# Run after vulnerable.py to see the difference
# Command: python3 secure.py
# =============================================================

import sqlite3

conn = sqlite3.connect('nyondo_stock.db')
conn.row_factory = sqlite3.Row


# ------------------------------------------------------------------
# SECURE FUNCTION 1: search_product_safe
#
# The fix: use a ? placeholder instead of an f-string.
#
# HOW ? WORKS:
#   With f-string (dangerous):
#     Python builds ONE string:
#     "SELECT ... WHERE name LIKE '%cement%'"
#     The database receives this as a complete command.
#     If 'cement' was replaced with an attack, the command changes.
#
#   With ? placeholder (safe):
#     Python sends TWO things separately to sqlite3:
#       1. The query structure: "SELECT ... WHERE name LIKE ?"
#       2. The value:           "%cement%"
#
#     sqlite3 compiles the query structure FIRST.
#     The structure is now fixed - it cannot change.
#     Then sqlite3 slots the value into the ? as pure DATA.
#     The value is NEVER read as a SQL command.
#     Even if value = "' OR 1=1--", sqlite3 searches for a product
#     literally named "' OR 1=1--". It finds nothing. Attack fails.
# ------------------------------------------------------------------
def search_product_safe(name):
    # Step 1: write the query with ? where the value goes
    # The ? is a placeholder - it marks the slot for the value
    query = 'SELECT id, name, cost_price, sell_price FROM products WHERE name LIKE ?'

    # Step 2: build the value separately in Python (this is safe)
    # We add the % wildcards here in Python, not inside the SQL string
    value = f'%{name}%'

    print(f"\n  Query structure: {query}")
    print(f"  Value sent:      {value!r}")
    print(f"  (These are sent SEPARATELY to the database)")

    # Step 3: pass the value as a tuple (value,) - the second argument
    # sqlite3 handles the safe insertion of the value
    rows = conn.execute(query, (value,)).fetchall()

    print(f"  Rows returned: {len(rows)}")
    for r in rows:
        print(f"    -> {r['name']}")
    return rows


# ------------------------------------------------------------------
# SECURE FUNCTION 2: login_safe
#
# Two fixes applied here:
#
# FIX 1: Use ? placeholder for the username
#   The query structure is fixed. username is sent as pure data.
#   Even "admin'--" is just searched as a string, not interpreted as SQL.
#
# FIX 2: Compare the password in Python, not in the SQL query
#   We do NOT put the password in the SQL at all.
#   We query only by username (to find the user).
#   Then we compare the password in Python code.
#
#   Why does this matter?
#   If we put the password in the SQL:
#     WHERE username=? AND password=?
#   Attack 3 (' OR '1'='1') could still manipulate the logic
#   depending on the database. Comparing in Python is safer
#   because Python does a simple string equality check -
#   no SQL logic involved.
# ------------------------------------------------------------------
def login_safe(username, password):
    # Step 1: find the user by username only - use ? for safety
    # We deliberately do NOT include the password in this query
    query = 'SELECT id, username, password, role FROM users WHERE username = ?'

    print(f"\n  Query structure: {query}")
    print(f"  Value sent:      {username!r}")

    # Pass username as a tuple - sqlite3 inserts it safely
    row = conn.execute(query, (username,)).fetchone()

    # If no user found with that username, stop here
    if not row:
        print(f"  LOGIN FAILED: username '{username}' not found in database")
        return None

    # Step 2: compare the password in Python
    # row['password'] is the password stored in the database
    # password is what the user just typed
    # We check if they match using ==
    # This is just a Python string comparison - no SQL involved
    if row['password'] == password:
        print(f"  LOGIN SUCCESS: {row['username']} | role: {row['role']}")
        return row
    else:
        print(f"  LOGIN FAILED: wrong password for '{username}'")
        return None


# ==================================================================
# PART 1: NORMAL USE - confirm the functions still work correctly
# ==================================================================
print("=" * 60)
print("  PART 1: NORMAL USE (still works correctly)")
print("=" * 60)

print("\n>> Normal search for 'cement':")
search_product_safe("cement")

print("\n>> Normal login with correct credentials:")
login_safe("fatuma", "pass456")

print("\n>> Login with wrong password:")
login_safe("fatuma", "wrongpassword")


# ==================================================================
# PART 2: SAME ATTACKS - THEY ALL FAIL NOW
# Watch the 'Rows returned:' and LOGIN lines
# ==================================================================
print()
print("=" * 60)
print("  PART 2: SAME 4 ATTACKS - NOW THEY ALL FAIL")
print("=" * 60)


# ------------------------------------------------------------------
# Attack 1 against secure function
#
# Attacker sends:  ' OR 1=1--
# Safe function builds value: %' OR 1=1--%
#
# sqlite3 searches for a product LITERALLY named: %' OR 1=1--%
# No product has that name. 0 rows returned.
# The OR 1=1 was never read as SQL. It was just text.
# ------------------------------------------------------------------
print()
print("-" * 60)
print("Attack 1: ' OR 1=1--")
search_product_safe("' OR 1=1--")
print("  RESULT: 0 rows. The ' OR 1=1-- was treated as a plain string.")
print("  sqlite3 searched for a product named %' OR 1=1--%. Finds nothing.")


# ------------------------------------------------------------------
# Attack 2 against secure function
#
# Attacker sends username:  admin'--
# sqlite3 searches for a user LITERALLY named: admin'--
# No user has that username. LOGIN FAILED.
# The -- never became a comment. It was just part of the search text.
# ------------------------------------------------------------------
print()
print("-" * 60)
print("Attack 2: admin'-- (login bypass)")
login_safe("admin'--", "anything_at_all")
print("  RESULT: Username 'admin'--' does not exist in the database.")
print("  The -- was never a SQL comment. Just a string. Attack failed.")


# ------------------------------------------------------------------
# Attack 3 against secure function
#
# Attacker sends: ' OR '1'='1
# sqlite3 searches for a user LITERALLY named: ' OR '1'='1
# No such user exists. LOGIN FAILED.
# The OR and '1'='1' were never SQL logic. Just a string.
# ------------------------------------------------------------------
print()
print("-" * 60)
print("Attack 3: ' OR '1'='1 (always-true login)")
login_safe("' OR '1'='1", "' OR '1'='1")
print("  RESULT: No user named \" OR '1'='1\" exists. Attack failed.")
print("  The OR condition never reached the database as SQL logic.")


# ------------------------------------------------------------------
# Attack 4 against secure function
#
# Attacker sends: ' UNION SELECT id, username, password, role FROM users--
# sqlite3 searches for a product LITERALLY with that name.
# No product has that name. 0 rows returned.
# The UNION was never executed. It was just a search string.
# ------------------------------------------------------------------
print()
print("-" * 60)
print("Attack 4: UNION attack to steal user data")
search_product_safe("' UNION SELECT id, username, password, role FROM users--")
print("  RESULT: 0 rows. The UNION was treated as a plain search string.")
print("  sqlite3 searched for a product with that exact name. Finds nothing.")


# ==================================================================
# EXPLANATION
# ==================================================================
print()
print("=" * 60)
print("  WHY PARAMETERISED QUERIES WORK")
print("=" * 60)
print()
print("  With f-strings (VULNERABLE):")
print("  Python builds ONE string before sqlite3 sees it.")
print("  The database gets:  SELECT ... WHERE name LIKE '%' OR 1=1--'")
print("  It cannot tell which part the developer wrote.")
print("  It runs all of it - including the attacker's SQL.")
print()
print("  With ? placeholders (SECURE):")
print("  sqlite3 receives TWO separate things:")
print("    1. Query structure: SELECT ... WHERE name LIKE ?")
print("    2. The value:       %' OR 1=1--%")
print()
print("  sqlite3 compiles the structure first - it is now fixed.")
print("  Then it inserts the value as pure data - NEVER as SQL.")
print("  The ' and OR and -- are just characters in the value.")
print("  They cannot change the query structure.")
print()
print("  Next: run 'python3 secure.py' again after adding validation (Task 5).")

conn.close()
