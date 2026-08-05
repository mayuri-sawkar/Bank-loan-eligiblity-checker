from flask import Flask, render_template, request, redirect, url_for, session
from functools import wraps

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

users = {}


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_name" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return wrapped_view


@app.route("/")
@login_required
def home():
    return render_template("index.html", page="home")


@app.route("/how-it-works")
@login_required
def how_it_works():
    return render_template("how_it_works.html", page="how")


@app.route("/faq")
@login_required
def faq():
    return render_template("faq.html", page="faq")


@app.route("/about")
@login_required
def about():
    return render_template("about.html", page="about")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_name" in session:
        return redirect(url_for("home"))

    error = None
    success = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not name or not email or not password:
            error = "All fields are required."
        elif password != confirm:
            error = "Passwords do not match."
        elif email in users:
            error = "An account with this email already exists."
        else:
            users[email] = {"name": name, "password": password}
            success = "Registration successful. You can now log in."

    return render_template("register.html", page="login", error=error, success=success)


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_name" in session:
        return redirect(url_for("home"))

    error = None

    if request.method == "POST":
        email = request.form.get("login_email", "").strip().lower()
        password = request.form.get("login_password", "")

        user = users.get(email)
        if not user or user["password"] != password:
            error = "Invalid email or password."
        else:
            session["user_name"] = user["name"]
            return redirect(url_for("home"))

    return render_template("login.html", page="login", error=error)


@app.route("/logout")
def logout():
    session.pop("user_name", None)
    return redirect(url_for("home"))

@app.route("/check", methods=["POST"])
@login_required
def check():
    name = request.form["name"]
    age = int(request.form["age"])
    income = int(request.form["income"])
    cibil = int(request.form["cibil"])
    loan = int(request.form["loan"])

    if age < 21:
        status = "Not Eligible"
        reason = "Age must be 21 or above"
        color = "red"
    elif income < 15000:
        status = "Not Eligible"
        reason = "Low Income"
        color = "red"
    elif cibil < 650:
        status = "Not Eligible"
        reason = "Poor CIBIL Score"
        color = "red"
    elif loan > income * 20:
        status = "Not Eligible"
        reason = "Loan Amount Too High"
        color = "red"
    else:
        status = "Eligible"
        reason = "All conditions satisfied"
        color = "green"

    return render_template(
        "result.html",
        page="result",
        name=name,
        age=age,
        income=income,
        cibil=cibil,
        loan=loan,
        status=status,
        reason=reason,
        color=color
    )

if __name__ == "__main__":
    app.run(debug=True)
