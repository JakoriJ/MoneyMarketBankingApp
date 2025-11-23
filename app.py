from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
import random
import string

app = Flask(__name__)
app.secret_key = "change_me_to_something_random"  # change this in a real app

@app.context_processor
def inject_globals():
    return {"current_year": datetime.now().year}


def generate_account_number(prefix: str) -> str:
    """Generate a simple fake account number like CHK-48291037."""
    digits = "".join(random.choices(string.digits, k=8))
    return f"{prefix}-{digits}"


class Account:
    def __init__(self, account_type: str, balance: float = 0.0):
        self.account_type = account_type
        self.balance = float(balance)
        # give each account a number
        if account_type.lower().startswith("check"):
            self.account_number = generate_account_number("CHK")
        else:
            self.account_number = generate_account_number("SAV")

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.balance += amount

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.balance:
            raise ValueError("Insufficient funds.")
        self.balance -= amount


class User:
    def __init__(self, username: str, password: str, full_name: str = ""):
        self.username = username
        self.full_name = full_name or username
        self._password = password  # in a real app, hash this!
        self.checking = Account("Checking", 0.0)
        self.savings = Account("Savings", 0.0)
        self.transactions = []  # list of transaction dicts

    def verify_password(self, password: str) -> bool:
        return self._password == password


class BankSystem:
    def __init__(self):
        # simple in-memory "database"
        self.users = {}  # username -> User

    def register_user(self, username: str, password: str, full_name: str = ""):
        if username in self.users:
            raise ValueError("Username already exists.")
        self.users[username] = User(username, password, full_name)

    def login(self, username: str, password: str) -> User:
        user = self.users.get(username)
        if not user or not user.verify_password(password):
            raise ValueError("Invalid username or password.")
        return user


# ---- create bank + demo user ----
bank = BankSystem()
bank.register_user("testuser", "password123", "Demo User")


def get_current_user():
    username = session.get("username")
    if not username:
        return None
    return bank.users.get(username)


def add_transaction(user, tx_type, amount, account=None, direction=None):
    """Helper to log a transaction for the user."""
    user.transactions.append(
        {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "type": tx_type,
            "amount": float(amount),
            "account": account,
            "direction": direction,
            "checking": user.checking.balance,
            "savings": user.savings.balance,
        }
    )


# ---------- AUTH ROUTES ----------

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        try:
            user = bank.login(username, password)
            session["username"] = user.username
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))
        except ValueError as e:
            flash(str(e), "error")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        confirm = request.form.get("confirm_password", "").strip()

        if not username or not password:
            flash("Username and password are required.", "error")
            return redirect(url_for("register"))
        if password != confirm:
            flash("Passwords do not match.", "error")
            return redirect(url_for("register"))

        try:
            bank.register_user(username, password, full_name)
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except ValueError as e:
            flash(str(e), "error")
            return redirect(url_for("register"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------- DASHBOARD & BANKING ----------

@app.route("/dashboard")
def dashboard():
    user = get_current_user()
    if not user:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    recent_transactions = user.transactions[-10:]

    return render_template(
        "dashboard.html",
        username=user.username,
        full_name=user.full_name,
        checking_balance=user.checking.balance,
        savings_balance=user.savings.balance,
        checking_number=user.checking.account_number,
        savings_number=user.savings.account_number,
        transactions=recent_transactions,
    )


@app.route("/deposit", methods=["POST"])
def deposit():
    user = get_current_user()
    if not user:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    account_type = request.form.get("account_type")
    amount_str = request.form.get("amount", "0")

    try:
        amount = float(amount_str)
        if account_type == "checking":
            user.checking.deposit(amount)
            add_transaction(user, "Deposit", amount, account="Checking")
            flash(f"Deposited ${amount:.2f} into Checking.", "success")
        elif account_type == "savings":
            user.savings.deposit(amount)
            add_transaction(user, "Deposit", amount, account="Savings")
            flash(f"Deposited ${amount:.2f} into Savings.", "success")
        else:
            flash("Invalid account type.", "error")
    except ValueError as e:
        flash(f"Error: {e}", "error")

    return redirect(url_for("dashboard"))


@app.route("/withdraw", methods=["POST"])
def withdraw():
    user = get_current_user()
    if not user:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    account_type = request.form.get("account_type")
    amount_str = request.form.get("amount", "0")

    try:
        amount = float(amount_str)
        if account_type == "checking":
            user.checking.withdraw(amount)
            add_transaction(user, "Withdraw", amount, account="Checking")
            flash(f"Withdrew ${amount:.2f} from Checking.", "success")
        elif account_type == "savings":
            user.savings.withdraw(amount)
            add_transaction(user, "Withdraw", amount, account="Savings")
            flash(f"Withdrew ${amount:.2f} from Savings.", "success")
        else:
            flash("Invalid account type.", "error")
    except ValueError as e:
        flash(f"Error: {e}", "error")

    return redirect(url_for("dashboard"))


@app.route("/transfer", methods=["POST"])
def transfer():
    user = get_current_user()
    if not user:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    direction = request.form.get("direction")
    amount_str = request.form.get("amount", "0")

    try:
        amount = float(amount_str)
        if direction == "c_to_s":
            user.checking.withdraw(amount)
            user.savings.deposit(amount)
            add_transaction(
                user, "Transfer", amount, direction="Checking → Savings"
            )
            flash(f"Transferred ${amount:.2f} from Checking to Savings.", "success")
        elif direction == "s_to_c":
            user.savings.withdraw(amount)
            user.checking.deposit(amount)
            add_transaction(
                user, "Transfer", amount, direction="Savings → Checking"
            )
            flash(f"Transferred ${amount:.2f} from Savings to Checking.", "success")
        else:
            flash("Invalid transfer direction.", "error")
    except ValueError as e:
        flash(f"Error: {e}", "error")

    return redirect(url_for("dashboard"))


@app.route("/apply_interest", methods=["POST"])
def apply_interest():
    """Apply simple monthly interest to savings (e.g., 1%)"""
    user = get_current_user()
    if not user:
        flash("Please log in first.", "error")
        return redirect(url_for("login"))

    interest_rate = 0.01  # 1% monthly just for demo
    interest_amount = user.savings.balance * interest_rate
    if interest_amount <= 0:
        flash("No balance in savings to apply interest.", "error")
        return redirect(url_for("dashboard"))

    user.savings.deposit(interest_amount)
    add_transaction(
        user,
        "Interest",
        interest_amount,
        account="Savings",
        direction="Monthly interest",
    )
    flash(
        f"Applied 1% interest: +${interest_amount:.2f} to Savings.",
        "success",
    )
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    # host="0.0.0.0" lets you see it on your phone on the same Wi-Fi
    app.run(host="0.0.0.0", port=5000, debug=True)
