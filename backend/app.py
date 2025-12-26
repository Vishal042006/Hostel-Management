from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
CORS(app)

DB = "database.db"

# -------------------------------------------------
# DATABASE CONNECTION
# -------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


# -------------------------------------------------
# INIT DATABASE (RUN ONCE)
# -------------------------------------------------
@app.route("/init")
def init_db():
    con = get_db()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS rooms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_no TEXT UNIQUE NOT NULL,
        capacity INTEGER NOT NULL,
        status TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS tenants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        room_no TEXT NOT NULL,
        rent INTEGER NOT NULL,
        paid TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_no TEXT NOT NULL,
        issue TEXT NOT NULL,
        status TEXT NOT NULL
    )
    """)

    # 🔥 RESET ADMIN (LOGIN FIX)
    cur.execute("DELETE FROM admin")
    cur.execute(
        "INSERT INTO admin (username, password) VALUES (?, ?)",
        ("admin", generate_password_hash("admin123"))
    )

    con.commit()
    con.close()

    return jsonify({
        "message": "Database initialized",
        "login": "admin / admin123"
    })


# -------------------------------------------------
# LOGIN
# -------------------------------------------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"success": False}), 400

    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM admin WHERE username=?", (username,))
    user = cur.fetchone()
    con.close()

    if user and check_password_hash(user["password"], password):
        return jsonify({"success": True})

    return jsonify({"success": False}), 401


# -------------------------------------------------
# ROOMS
# -------------------------------------------------
@app.route("/rooms", methods=["GET", "POST"])
def rooms():
    con = get_db()
    cur = con.cursor()

    try:
        if request.method == "POST":
            data = request.json or {}
            if not data.get("room_no") or not data.get("capacity"):
                return jsonify({"error": "Invalid room data"}), 400

            cur.execute("""
            INSERT INTO rooms (room_no, capacity, status)
            VALUES (?, ?, 'Available')
            """, (data["room_no"], data["capacity"]))
            con.commit()

        cur.execute("SELECT * FROM rooms")
        return jsonify([dict(r) for r in cur.fetchall()])

    except sqlite3.IntegrityError:
        return jsonify({"error": "Room already exists"}), 409
    finally:
        con.close()


# -------------------------------------------------
# TENANTS
# -------------------------------------------------
@app.route("/tenants", methods=["GET", "POST", "PUT"])
def tenants():
    con = get_db()
    cur = con.cursor()

    try:
        if request.method == "POST":
            data = request.json or {}
            if not data.get("name") or not data.get("room_no") or not data.get("rent"):
                return jsonify({"error": "Invalid tenant data"}), 400

            cur.execute("SELECT capacity FROM rooms WHERE room_no=?", (data["room_no"],))
            room = cur.fetchone()
            if not room:
                return jsonify({"error": "Room not found"}), 404

            cur.execute("SELECT COUNT(*) FROM tenants WHERE room_no=?", (data["room_no"],))
            count = cur.fetchone()[0]

            if count >= room["capacity"]:
                return jsonify({"error": "Room is full"}), 409

            cur.execute("""
            INSERT INTO tenants (name, room_no, rent, paid)
            VALUES (?, ?, ?, 'Unpaid')
            """, (data["name"], data["room_no"], data["rent"]))

            status = "Occupied" if count + 1 == room["capacity"] else "Available"
            cur.execute("UPDATE rooms SET status=? WHERE room_no=?", (status, data["room_no"]))
            con.commit()

        elif request.method == "PUT":
            data = request.json or {}
            cur.execute("UPDATE tenants SET paid=? WHERE id=?", (data["paid"], data["id"]))
            con.commit()

        cur.execute("SELECT * FROM tenants")
        return jsonify([dict(t) for t in cur.fetchall()])

    finally:
        con.close()


# -------------------------------------------------
# RESET MONTH
# -------------------------------------------------
@app.route("/reset", methods=["PUT"])
def reset_month():
    con = get_db()
    con.execute("UPDATE tenants SET paid='Unpaid'")
    con.commit()
    con.close()
    return jsonify({"message": "Month reset"})


# -------------------------------------------------
# COMPLAINTS
# -------------------------------------------------
@app.route("/complaints", methods=["GET", "POST", "PUT"])
def complaints():
    con = get_db()
    cur = con.cursor()

    try:
        if request.method == "POST":
            data = request.json or {}
            cur.execute("""
            INSERT INTO complaints (room_no, issue, status)
            VALUES (?, ?, 'Open')
            """, (data["room_no"], data["issue"]))
            con.commit()

        elif request.method == "PUT":
            cur.execute(
                "UPDATE complaints SET status='Resolved' WHERE id=?",
                (request.json["id"],)
            )
            con.commit()

        cur.execute("SELECT * FROM complaints")
        return jsonify([dict(c) for c in cur.fetchall()])

    finally:
        con.close()


# -------------------------------------------------
# ANALYTICS (CARDS)
# -------------------------------------------------
@app.route("/analytics")
def analytics():
    con = get_db()
    cur = con.cursor()

    cur.execute("SELECT COUNT(*) FROM complaints")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM complaints WHERE status='Open'")
    open_c = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'")
    resolved = cur.fetchone()[0]

    rate = round((resolved / total) * 100, 1) if total else 0
    con.close()

    return jsonify({
        "total": total,
        "open": open_c,
        "resolved": resolved,
        "rate": rate
    })


# -------------------------------------------------
# COMPLAINTS PER ROOM
# -------------------------------------------------
@app.route("/analytics/complaints-per-room")
def complaints_per_room():
    con = get_db()
    cur = con.cursor()

    cur.execute("""
        SELECT room_no, COUNT(*) as count
        FROM complaints
        GROUP BY room_no
    """)

    data = {row["room_no"]: row["count"] for row in cur.fetchall()}
    con.close()
    return jsonify(data)


# -------------------------------------------------
# MONTHLY COMPLAINT TREND (FIXED)
# -------------------------------------------------
@app.route("/analytics/monthly-complaints")
def monthly_complaints():
    con = get_db()
    cur = con.cursor()

    # Bucket complaints into 5 logical months (demo-safe)
    cur.execute("""
        SELECT ((rowid - 1) / 5) + 1 AS month, COUNT(*) AS count
        FROM complaints
        GROUP BY month
        ORDER BY month
    """)

    rows = cur.fetchall()
    con.close()

    return jsonify({
        "months": [f"Month {r['month']}" for r in rows],
        "counts": [r["count"] for r in rows]
    })


# -------------------------------------------------
# TENANT → COMPLAINT HISTORY
# -------------------------------------------------
@app.route("/analytics/tenant-complaints")
def tenant_complaints():
    con = get_db()
    cur = con.cursor()

    cur.execute("""
        SELECT t.name, c.room_no, c.issue, c.status
        FROM complaints c
        JOIN tenants t ON t.room_no = c.room_no
        ORDER BY t.name
    """)

    result = {}
    for row in cur.fetchall():
        result.setdefault(row["name"], []).append({
            "room": row["room_no"],
            "issue": row["issue"],
            "status": row["status"]
        })

    con.close()
    return jsonify(result)


# -------------------------------------------------
# RUN SERVER
# -------------------------------------------------
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
