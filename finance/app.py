# Project not yet finishsed

import os

# from cs50 import SQL
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from tempfile import mkdtemp
from werkzeug.security import check_password_hash, generate_password_hash
import regex as re

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")

# Make sure API key is set
if not os.environ.get("API_KEY"):
    raise RuntimeError("API_KEY not set")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    user_id = session["user_id"]

    if user_id:
        rows1 = db.execute("SELECT cash FROM users WHERE id = ?", user_id)
        cash_balance = rows1[0]["cash"]
        total_value = cash_balance

    rows = db.execute("SELECT symbol, shares, price,name FROM purchases WHERE user_id = ? GROUP BY symbol",user_id)

    u_data = []

    for row in rows:
        # symbol = row["symbol"]
        shares = row["shares"]
        price = row["price"]
        # name  = row["name"]
        total_price = price * shares
        total_value += shares + total_price

        u_data.append({
            "symbol" : row["symbol"],
            "shares" : row["shares"],
            "price" : row["price"],
            "name"  : row["name"],
            "total_price" : round(row["price"] * row["shares"], 2)
        })
    
    
    return render_template("index.html", uData = u_data, cashBalance = round(cash_balance,2),totalvalue = round(total_value,2))


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "POST":
        symbol = request.form.get("symbol")
        shares = request.form.get("shares")

        user_id = session["user_id"]

        stock = lookup(symbol)

        if stock is None or symbol is None:
            return apology("Stock symbol does not exist")
        
        if not shares.isdigit() or int(shares) <= 0 or isinstance(int(shares),float):
            return apology("Shares must be a valid integer!")
        
        db.execute("INSERT INTO history(user_id,transactions,symbol) VALUES (?,0 + ?,?)",user_id,shares,symbol)
      
        
        price = stock["price"]
        total_cost = price * int(shares)

        rows = db.execute("SELECT cash FROM users WHERE id = ?", user_id)
        
        cash_balance = rows[0]["cash"]

        if cash_balance < total_cost:
            return apology("Not enough money")
        
        new_balance = cash_balance - total_cost
        db.execute("UPDATE users SET cash = ? WHERE id = ? ",new_balance,user_id)

        existing_purchase = db.execute("SELECT * FROM purchases WHERE user_id = ? AND symbol = ?", user_id, symbol)
        if existing_purchase:
            db.execute("UPDATE purchases SET shares = shares + ? WHERE user_id = ? AND symbol = ?",
                       int(shares), user_id, symbol)
        else:
            db.execute("INSERT INTO purchases (user_id, symbol, shares, price,name) VALUES (?, ?, ?, ?,?)",
                       user_id, symbol, int(shares), price, stock["name"])
        return redirect("/")
    
    return render_template("buy.html")


@app.route("/history", methods=["GET","POST"])
@login_required
def history():
    """Show history of transactions"""
    user_id = session["user_id"]

    if request.method == "POST":
        db.execute("DELETE FROM history WHERE user_id = ?",user_id)

        return redirect("/")

    rows = db.execute("SELECT * FROM history WHERE user_id = ?",user_id)

    if not rows:
        return apology("No history Yet")

    uDaTa = []
    
    sNo = 1

    for row in rows:
        data_of_stock = lookup(row["symbol"])
        Time = row["timestamp"]
        transaction_type = "buy" if row["transactions"] > 0 else "sold"
        uDaTa.append({
            "sNo" : sNo,
            "name" : data_of_stock["name"],
            "symbol" : data_of_stock["symbol"],
            "price" : data_of_stock["price"],
            "no_of_shares" : abs(row["transactions"]),
            "transaction_type" : transaction_type,
            "time" : Time
        }) 

        sNo += 1

    return render_template("history.html", uData=uDaTa)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":

        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], request.form.get("password")):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == "POST":
        symbol = request.form.get("symbol")
        stock = lookup(symbol)

        if stock is None:
            return apology("Stock does not exist")
        
        return render_template("quoted.html", Stock=stock)
        
    return render_template("quote.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        Cpassword = request.form.get("Cpassword")
        print(request.form) 
        print(username,password,Cpassword)
        # password_pattern = r"^(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&\-_'*()])[A-Za-z\d!@#$%^&\-_'*()]{8,26}$"
        

        if not username:
            print("Username is empty")
            return apology("Enter a username")
        
        if not password:
            print("Password is empty")
            return apology("Enter a password")
        
        # if not re.match(password_pattern,password):
        #     print("Password does not meet requirements")
        #     return apology("Password does not meet requirements")

        if not password == Cpassword:
            print(password,Cpassword)
            print("Passwords do not match")
            return apology("Passwords should match")
        
        rows = db.execute("SELECT * FROM users WHERE username = ?",request.form.get("username"))
        if len(rows) > 0:
            print("Username already exists")
            return apology("Username already exists")

        hashed_password = generate_password_hash(password)

        user_id = db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", username, hashed_password)
        session["user_id"] = user_id

        return redirect("/login")

    return render_template("register.html")



@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    user_id = session["user_id"]
    
    if request.method == "POST":
        symbol = request.form.get("symbol")
        shares = request.form.get("shares")

        if symbol is None or lookup(symbol) is None:
            return apology("Stock symbol does not exist")
        
        if not shares.isdigit() or int(shares) <= 0 or isinstance(int(shares),float):
            return apology("Shares must be a valid number!")
        
        shares = int(shares)
        
        db.execute("INSERT INTO history(user_id, transactions, symbol) VALUES (?, ?, ?)", user_id, -shares, symbol)
        
        rows = db.execute("SELECT * FROM purchases WHERE user_id = ? AND symbol = ?", user_id, symbol)
        current_shares = rows[0]["shares"]

        if current_shares < shares:
            return apology("Not enough shares")
        
        db.execute("UPDATE purchases SET shares = ? WHERE symbol = ? AND user_id = ?", current_shares - shares, symbol, user_id)
        
        price = rows[0]["price"]
        total_price = round(price * shares, 2)
        
        db.execute("UPDATE users SET cash = cash + ? WHERE id = ?", total_price, user_id)
        
        if current_shares - shares == 0:
            db.execute("DELETE FROM purchases WHERE user_id = ? AND symbol = ?", user_id, symbol)

        return redirect("/")
    
    return render_template("sell.html")
