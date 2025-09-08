from cs50 import SQL

db = SQL("sqlite:///finance.db")
# rows_affected = db.execute("UPDATE purchases SET shares = shares + ? WHERE symbol = ? AND user_id = ?", 0, 'NFLX', 1)
rows = db.execute("SELECT * FROM users")

print(rows)



