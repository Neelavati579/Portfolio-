from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "b7f3c9e2a1d84f6b9c0e2a7d4f1b8c3e"  # change this in production

# Ensure instance folder exists (Flask convention for SQLite DBs)
os.makedirs(app.instance_path, exist_ok=True)
DB_PATH = os.path.join(app.instance_path, "example.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Creates the hotels table if it doesn't already exist.
    Safe to run even if example.db already exists — it won't
    overwrite existing data, it just ensures the table is present."""
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS hotels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            rooms INTEGER NOT NULL,
            price_per_night REAL NOT NULL,
            contact TEXT
        )
    """)
    conn.commit()
    conn.close()


# ---------- CREATE + READ ----------
@app.route("/", methods=["GET", "POST"])
def index():
    conn = get_db_connection()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        location = request.form.get("location", "").strip()
        rooms = request.form.get("rooms", "").strip()
        price = request.form.get("price_per_night", "").strip()
        contact = request.form.get("contact", "").strip()

        if not name or not location or not rooms or not price:
            flash("Please fill in all required fields.", "error")
        else:
            conn.execute(
                "INSERT INTO hotels (name, location, rooms, price_per_night, contact) VALUES (?, ?, ?, ?, ?)",
                (name, location, rooms, price, contact)
            )
            conn.commit()
            flash("Hotel registered successfully!", "success")
        conn.close()
        return redirect(url_for("index"))

    hotels = conn.execute("SELECT * FROM hotels ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", hotels=hotels)


# ---------- UPDATE ----------
@app.route("/edit/<int:hotel_id>", methods=["GET", "POST"])
def edit(hotel_id):
    conn = get_db_connection()
    hotel = conn.execute("SELECT * FROM hotels WHERE id = ?", (hotel_id,)).fetchone()

    if hotel is None:
        conn.close()
        flash("Hotel not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        location = request.form.get("location", "").strip()
        rooms = request.form.get("rooms", "").strip()
        price = request.form.get("price_per_night", "").strip()
        contact = request.form.get("contact", "").strip()

        conn.execute(
            """UPDATE hotels
               SET name = ?, location = ?, rooms = ?, price_per_night = ?, contact = ?
               WHERE id = ?""",
            (name, location, rooms, price, contact, hotel_id)
        )
        conn.commit()
        conn.close()
        flash("Hotel updated successfully!", "success")
        return redirect(url_for("index"))

    hotels = conn.execute("SELECT * FROM hotels ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", hotels=hotels, edit_hotel=hotel)


# ---------- DELETE ----------
@app.route("/delete/<int:hotel_id>", methods=["POST"])
def delete(hotel_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM hotels WHERE id = ?", (hotel_id,))
    conn.commit()
    conn.close()
    flash("Hotel deleted.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)