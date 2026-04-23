# =============================================================
# Task 2 - queries.py
# Practice SELECT, UPDATE queries on the Nyondo Stock database
# Run after setup.py
# Command: python3 queries.py or python queries.py
# =============================================================

import sqlite3

conn = sqlite3.connect('nyondo_stock.db')
conn.row_factory = sqlite3.Row  # access columns by name

print("=" * 55)
print("  TASK 2 - QUERIES")
print("=" * 55)


# ------------------------------------------------------------------
# QUERY A - SELECT * FROM products
#
# SELECT = read data from the database
# *      = give me ALL columns
#          (id, name, description, cost_price, sell_price, stock)
# FROM   = which table to read
#
# No WHERE clause = no filter = returns EVERY row in the table
# ------------------------------------------------------------------
print("\n--- Query A: All products ---")
rows = conn.execute('SELECT * FROM products').fetchall()
print(type(rows))  # rows is a list of Row objects
for r in rows:
    print(f"  [{r['id']}] {r['name']}")
print(f"  Total: {len(rows)} products returned")


# ------------------------------------------------------------------
# QUERY B - SELECT with specific column names
#
# Instead of * (all columns), we list only the columns we want.
# This is useful when:
#   - You only need certain data (saves memory)
#   - You want to hide sensitive columns like cost_price
#     (a sales attendant should not see the cost price)
# ------------------------------------------------------------------
print("\n--- Query B: Name and sell price only ---")
rows = conn.execute('SELECT id, name, sell_price FROM products').fetchall()
for r in rows:
    print(f"  [{r['id']}] {r['name']:20s}  UGX {r['sell_price']:,.0f}")


# ------------------------------------------------------------------
# QUERY C - SELECT with WHERE id = 3
#
# WHERE = a filter. Only returns rows that match the condition.
# id = 3 means: only return the product whose id is exactly 3
#
# .fetchone() = we only expect ONE row back (ids are unique)
# ------------------------------------------------------------------
print("\n--- Query C: Product with id = 3 ---")
row = conn.execute('SELECT * FROM products WHERE id = 3').fetchone()
print(f"  Name:       {row['name']}")
print(f"  Cost price: UGX {row['cost_price']:,.0f}")
print(f"  Sell price: UGX {row['sell_price']:,.0f}")
print(f"  Stock:      {row['stock']} units")


# ------------------------------------------------------------------
# QUERY D - SELECT with WHERE LIKE (partial search)
#
# LIKE = a flexible text search
# % is a wildcard that means "anything can go here"
#
# '%sheet%' means:
#   - Start with anything (%)
#   - Then contain the word "sheet"
#   - Then end with anything (%)
#
# So it matches: "Iron Sheet 3m", "Sheet Metal", "bed sheet"
# It would NOT match: "sheetrock" only at the start without the first %
#
# This is how a search box works on a website
# ------------------------------------------------------------------
print("\n--- Query D: Products with 'sheet' in the name ---")
rows = conn.execute("SELECT * FROM products WHERE name LIKE '%sheet%'").fetchall()
if rows:
    for r in rows:
        print(f"  Found: {r['name']}")
else:
    print("  No products found with 'sheet' in the name")


# ------------------------------------------------------------------
# QUERY E - SELECT with ORDER BY (sort the results)
#
# ORDER BY sell_price = sort the results by the sell_price column
# DESC = descending order = highest number first (most expensive first)
# ASC  = ascending order  = lowest number first (cheapest first)
#        ASC is the default if you don't write anything
# ------------------------------------------------------------------
print("\n--- Query E: Sorted by price, highest first ---")
rows = conn.execute(
    'SELECT name, sell_price FROM products ORDER BY sell_price DESC'
).fetchall()
for r in rows:
    print(f"  {r['name']:20s}  UGX {r['sell_price']:,.0f}")


# ------------------------------------------------------------------
# QUERY F - SELECT with LIMIT (cap how many rows come back)
#
# LIMIT 2 = stop after the first 2 rows
# Combined with ORDER BY sell_price DESC:
#   - First sort by price highest to lowest
#   - Then take only the top 2
# This gives us the 2 most expensive products
# ------------------------------------------------------------------
print("\n--- Query F: Top 2 most expensive products ---")
rows = conn.execute(
    'SELECT name, sell_price FROM products ORDER BY sell_price DESC LIMIT 2'
).fetchall()
for r in rows:
    print(f"  {r['name']:20s}  UGX {r['sell_price']:,.0f}")


# ------------------------------------------------------------------
# QUERY G - UPDATE (change existing data)
#
# UPDATE = change values in rows that already exist
# SET    = which column to change and what to change it to
# WHERE  = which rows to update (ALWAYS include this!)
#
# WARNING: If you forget the WHERE clause, EVERY row in the table
#          gets updated. That means all 5 products would have
#          their sell_price set to 38000. This cannot be undone easily.
#
# After updating, we run SELECT to confirm the change happened.
# ------------------------------------------------------------------
print("\n--- Query G: Update Cement price to 38,000 ---")

# Show the price BEFORE
before = conn.execute('SELECT sell_price FROM products WHERE id = 1').fetchone()
print(f"  Price before: UGX {before['sell_price']:,.0f}")

# UPDATE the price
conn.execute('UPDATE products SET sell_price = 38000 WHERE id = 1')
conn.commit()  # save the change to disk

# Show the price AFTER
after = conn.execute('SELECT * FROM products WHERE id = 1').fetchone()
print(f"  Price after:  UGX {after['sell_price']:,.0f}")
print(f"  Product name: {after['name']}")

conn.close()
print("\nDone. Run 'python3 vulnerable.py' next.")
