# =============================================================
# Task 5 - secure.py (updated with input validation)
# Adds validation on top of the parameterised queries
# Command: python3 secure.py
# =============================================================

import sqlite3
import re

conn = sqlite3.connect('nyondo_stock.db')
conn.row_factory = sqlite3.Row


# ==================================================================
# VALIDATION FUNCTIONS
#
# Parameterised queries protect the DATABASE from injection.
# Validation protects the APPLICATION from bad/unexpected data.
# You need BOTH - they solve different problems.
#
# Validation runs BEFORE the query.
# If validation fails, we reject the input and never touch the database.
# ==================================================================

def is_valid_name(name):
    """
    A product name must:
    - Not be empty
    - Be at least 2 characters long
    - Not contain dangerous HTML/SQL display characters: < > ;

    We do not ban ' because parameterised queries handle that safely.
    We ban < > ; because those are dangerous in HTML output.
    """
    if not name:
        return False
    if len(str(name).strip()) < 2:
        return False
    if re.search(r'[<>;]', str(name)):
        return False
    return True

def is_valid_price(price):
    """
    A price must be a positive number less than 100 million.
    We use try/except to safely handle non-numeric input.
    """
    try:
        p = float(price)
        return p > 0 and p < 100_000_000
    except (TypeError, ValueError):
        # If float(price) fails (e.g. price = "abc"), return False
        return False

def is_valid_username(username):
    """
    A username must:
    - Be 3 to 20 characters long
    - Contain only letters, numbers, or underscore
    - No spaces, no special characters

    re.match checks if the WHOLE string matches the pattern.
    ^ = start of string
    [a-zA-Z0-9_] = letters, numbers, underscore only
    {3,20} = minimum 3, maximum 20 characters
    $ = end of string
    """
    return bool(re.match(r'^[a-zA-Z0-9_]{3,20}$', str(username)))

def is_valid_password(password):
    """
    A password must be a string of at least 6 characters.
    isinstance checks it is actually a string (not a number or object).
    """
    return isinstance(password, str) and len(password) >= 6


# ==================================================================
# SECURE FUNCTIONS (same as Task 4, now with validation added)
# ==================================================================

def search_product_safe(name):
    # ------------------------------------------------------------------
    # STEP 1: VALIDATE
    # Check the input BEFORE it reaches the database.
    # If validation fails, we return immediately - database never touched.
    # ------------------------------------------------------------------
    if not is_valid_name(name):
        print(f"\n  REJECTED: name={name!r}")
        print(f"  Reason: must be 2+ characters, no < > ; characters")
        return []

    # ------------------------------------------------------------------
    # STEP 2: PARAMETERISED QUERY
    # ? placeholder - value is sent separately from the query structure
    # ------------------------------------------------------------------
    query = 'SELECT id, name, cost_price, sell_price FROM products WHERE name LIKE ?'
    value = f'%{name}%'   # % wildcards added here in Python, safely

    print(f"\n  Query structure: {query}")
    print(f"  Value sent:      {value!r}")

    rows = conn.execute(query, (value,)).fetchall()
    print(f"  Rows returned: {len(rows)}")
    for r in rows:
        print(f"    -> {r['name']}")
    return rows


def login_safe(username, password):
    # ------------------------------------------------------------------
    # STEP 1: VALIDATE both fields before touching the database
    # ------------------------------------------------------------------
    if not is_valid_username(username):
        print(f"\n  REJECTED username={username!r}")
        print(f"  Reason: 3-20 chars, letters/numbers/underscore only, no spaces")
        return None

    if not is_valid_password(password):
        print(f"\n  REJECTED: password too short")
        print(f"  Reason: must be at least 6 characters")
        return None

    # ------------------------------------------------------------------
    # STEP 2: QUERY only by username using ? placeholder
    # Password check happens in Python (Step 3), not in SQL
    # ------------------------------------------------------------------
    query = 'SELECT id, username, password, role FROM users WHERE username = ?'
    print(f"\n  Query structure: {query}")
    print(f"  Value sent:      {username!r}")

    row = conn.execute(query, (username,)).fetchone()

    if not row:
        print(f"  LOGIN FAILED: username not found")
        return None

    # ------------------------------------------------------------------
    # STEP 3: COMPARE password in Python
    # Simple string comparison - no SQL involved
    # ------------------------------------------------------------------
    if row['password'] == password:
        print(f"  LOGIN SUCCESS: {row['username']} | role: {row['role']}")
        return row
    else:
        print(f"  LOGIN FAILED: wrong password")
        return None


# ==================================================================
# TASK 5: TEST THE 6 VALIDATION TEST CASES
# ==================================================================
print("=" * 60)
print("  TASK 5 - VALIDATION TEST CASES")
print("  Expected result is shown for each test.")
print("=" * 60)

print()
print("--- Search validation ---")

# Test 1: valid search - should work and return results
print("\nTest 1: search 'cement'  ->  EXPECTED: works, returns Cement (bag)")
search_product_safe("cement")

# Test 2: empty string - should be rejected by is_valid_name
print("\nTest 2: search ''  ->  EXPECTED: REJECTED (empty input)")
search_product_safe("")

# Test 3: script tag - should be rejected by is_valid_name (contains <)
print("\nTest 3: search '<script>'  ->  EXPECTED: REJECTED (contains <)")
search_product_safe("<script>")

print()
print("--- Login validation ---")

# Test 4: valid login - should work
print("\nTest 4: login 'admin' / 'admin123'  ->  EXPECTED: LOGIN SUCCESS")
login_safe("admin", "admin123")

# Test 5: password too short - should be rejected by is_valid_password
print("\nTest 5: login 'admin' / 'ab'  ->  EXPECTED: REJECTED (password too short)")
login_safe("admin", "ab")

# Test 6: space in username - should be rejected by is_valid_username
print("\nTest 6: login 'ad min' / 'pass123'  ->  EXPECTED: REJECTED (space in username)")
login_safe("ad min", "pass123")


print()
print("=" * 60)
print("  HOW VALIDATION AND PARAMETERISED QUERIES WORK TOGETHER")
print("=" * 60)
print()
print("  Parameterised queries (?) protect the DATABASE:")
print("    - Stop SQL injection attacks")
print("    - Work even if valid-looking data contains SQL syntax")
print()
print("  Validation protects the APPLICATION:")
print("    - Rejects empty fields before the database is touched")
print("    - Rejects wrong formats (too short, wrong characters)")
print("    - Rejects negative prices, impossible quantities")
print()
print("  Order of operations:")
print("    1. Validate the input")
print("    2. Sanitise if needed (strip dangerous display characters)")
print("    3. Use parameterised query to query/insert safely")

conn.close()
