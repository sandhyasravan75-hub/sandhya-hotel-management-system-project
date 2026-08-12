from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "hotel123"


def get_db():
    return sqlite3.connect("hotel.db")


# Create database
def init_db():
    db = get_db()
    cur = db.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS rooms(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_no TEXT,
            room_type TEXT,
            price REAL,
            status TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS customers(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT,
            room_no TEXT,
            checkin TEXT,
            checkout TEXT
        )
    """)

    cur.execute(
        "SELECT * FROM users WHERE username=?",
        ("admin",)
    )

    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users(username,password) VALUES(?,?)",
            ("admin", "admin123")
        )

    db.commit()
    db.close()


@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cur.fetchone()
        db.close()

        if user:
            session["user"] = username
            return redirect("/dashboard")

        return "Invalid username or password"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT COUNT(*) FROM rooms")
    total_rooms = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM rooms WHERE status='Available'"
    )
    available_rooms = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM rooms WHERE status='Booked'"
    )
    booked_rooms = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM customers")
    customers = cur.fetchone()[0]

    db.close()

    return render_template(
        "dashboard.html",
        total_rooms=total_rooms,
        available_rooms=available_rooms,
        booked_rooms=booked_rooms,
        customers=customers
    )


@app.route("/rooms", methods=["GET", "POST"])
def rooms():

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":

        room_no = request.form["room_no"]
        room_type = request.form["room_type"]
        price = request.form["price"]

        cur.execute("""
            INSERT INTO rooms
            (room_no, room_type, price, status)
            VALUES (?, ?, ?, ?)
        """, (room_no, room_type, price, "Available"))

        db.commit()

    cur.execute("SELECT * FROM rooms")
    rooms = cur.fetchall()

    db.close()

    return render_template("rooms.html", rooms=rooms)


@app.route("/booking", methods=["GET", "POST"])
def booking():

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        room_no = request.form["room_no"]
        checkin = request.form["checkin"]
        checkout = request.form["checkout"]

        cur.execute("""
            INSERT INTO customers
            (name, phone, email, room_no, checkin, checkout)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, phone, email, room_no, checkin, checkout))

        cur.execute(
            "UPDATE rooms SET status='Booked' WHERE room_no=?",
            (room_no,)
        )

        db.commit()

        return redirect("/dashboard")

    cur.execute(
        "SELECT * FROM rooms WHERE status='Available'"
    )

    rooms = cur.fetchall()
    db.close()

    return render_template("booking.html", rooms=rooms)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)