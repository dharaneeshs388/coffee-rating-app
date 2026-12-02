import sqlite3
from flask import Flask, jsonify, render_template

app = Flask(__name__)
DB_NAME = "coffee.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS coffees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            votes INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Seed initial coffee items if the table is empty
    cursor.execute("SELECT COUNT(*) FROM coffees")
    if cursor.fetchone()[0] == 0:
        initial_coffees = [
            ("Ethiopian Yirgacheffe", "Floral and bright with citrus notes.", 12),
            ("Sumatra Mandheling", "Full-bodied, earthy, and rich dark chocolate flavor.", 15),
            ("Cold Brew Nitro", "Smooth, creamy, and slow-steeped for 18 hours.", 20),
            ("Vanilla Latte", "Espresso with steamed milk and natural vanilla.", 18),
            ("Caramel Macchiato", "Velvety espresso layered with caramel drizzle.", 10),
        ]
        cursor.executemany(
            "INSERT INTO coffees (name, description, votes) VALUES (?, ?, ?)",
            initial_coffees,
        )

    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/coffees", methods=["GET"])
def get_coffees():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, description, votes FROM coffees ORDER BY votes DESC")
    coffees = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(coffees)


@app.route("/api/coffees/<int:coffee_id>/vote", methods=["POST"])
def vote_coffee(coffee_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("UPDATE coffees SET votes = votes + 1 WHERE id = ?", (coffee_id,))
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Coffee item not found"}), 404

    conn.commit()
    cursor.execute("SELECT votes FROM coffees WHERE id = ?", (coffee_id,))
    updated_votes = cursor.fetchone()[0]
    conn.close()

    return jsonify({"id": coffee_id, "votes": updated_votes})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
