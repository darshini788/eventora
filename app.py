from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3, uuid
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = Path(__file__).with_name("eventora.db")

EVENTS = [
    {"id": 1, "title": "Campus Hackathon", "category": "Technical", "date": "2027-01-18", "time": "09:00 AM", "venue": "Innovation Centre", "fee": 100, "description": "Build creative solutions, collaborate with talented students and present your prototype to industry mentors.", "image": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?w=1200"},
    {"id": 2, "title": "AI & ML Workshop", "category": "Workshop", "date": "2027-01-22", "time": "10:00 AM", "venue": "Computer Science Block", "fee": 50, "description": "Explore machine learning fundamentals, practical AI tools and hands-on activities with experienced mentors.", "image": "https://images.unsplash.com/photo-1485827404703-89b55fcc595e?w=1200"},
    {"id": 3, "title": "Cultural Fest", "category": "Cultural", "date": "2027-02-05", "time": "04:00 PM", "venue": "Main Auditorium", "fee": 150, "description": "Celebrate music, dance, art and campus creativity in a vibrant day of performances.", "image": "/static/images/photo-2.png"},
    {"id": 4, "title": "Paper Presentation", "category": "Academic", "date": "2027-02-12", "time": "11:00 AM", "venue": "Seminar Hall", "fee": 0, "description": "Present your research ideas, exchange knowledge and receive feedback from faculty members.", "image": "https://images.unsplash.com/photo-1475721027785-f74eccf877e2?w=1200"},
    {"id": 5, "title": "Interdepartment Sports Meet", "category": "Sports", "date": "2027-02-20", "time": "08:00 AM", "venue": "College Sports Ground", "fee": 75, "description": "Represent your department and compete in a range of team and individual sports.", "image": "/static/images/photo-1.png"},
    {"id": 6, "title": "Web Development Bootcamp", "category": "Workshop", "date": "2027-03-02", "time": "09:30 AM", "venue": "Lab 3", "fee": 50, "description": "Learn how to plan, design and build responsive web applications from the ground up.", "image": "https://images.unsplash.com/photo-1498050108023-c5249f4df085?w=1200"}
]

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT, reg_code TEXT UNIQUE,
            name TEXT NOT NULL, usn TEXT NOT NULL, email TEXT NOT NULL,
            phone TEXT, college TEXT, department TEXT, semester TEXT,
            event_id INTEGER NOT NULL, participation TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

def get_registration_counts():
    with db() as con:
        rows = con.execute("SELECT event_id, COUNT(*) AS cnt FROM registrations GROUP BY event_id").fetchall()
    return {r["event_id"]: r["cnt"] for r in rows}

@app.context_processor
def inject_globals():
    counts = get_registration_counts()
    enriched = [{**e, "registered_count": counts.get(e["id"], 0)} for e in EVENTS]
    return {"events": enriched, "reg_counts": counts}

@app.route("/")
def home():
    return render_template("index.html", featured=EVENTS[:3])

@app.route("/events")
def event_list():
    category = request.args.get("category", "All")
    search = request.args.get("q", "").lower()
    filtered = [e for e in EVENTS if (category == "All" or e["category"] == category) and (search in e["title"].lower() or search in e["description"].lower())]
    return render_template("events.html", items=filtered, category=category, search=search)

@app.route("/event/<int:event_id>")
def event_detail(event_id):
    event = next((e for e in EVENTS if e["id"] == event_id), None)
    if not event:
        return "Event not found", 404
    registered_count = get_registration_counts().get(event_id, 0)
    return render_template("detail.html", event=event, registered_count=registered_count)

@app.route("/register/<int:event_id>", methods=["GET", "POST"])
def register(event_id):
    event = next((e for e in EVENTS if e["id"] == event_id), None)
    if not event:
        return "Event not found", 404
    if request.method == "POST":
        data = {k: request.form.get(k, "").strip() for k in ["name","usn","email","phone","college","department","semester","participation"]}
        if not all(data[k] for k in ["name","usn","email","phone","department","semester"]):
            flash("Please complete all required fields.", "error")
            return render_template("register.html", event=event)
        code = "EVT-" + uuid.uuid4().hex[:8].upper()
        with db() as con:
            try:
                con.execute("""INSERT INTO registrations
                    (reg_code,name,usn,email,phone,college,department,semester,event_id,participation)
                    VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (code,data["name"],data["usn"],data["email"],data["phone"],data["college"],data["department"],data["semester"],event_id,data["participation"]))
            except sqlite3.IntegrityError:
                flash("Registration could not be saved. Please try again.", "error")
                return render_template("register.html", event=event)
        return render_template("success.html", event=event, data=data, code=code)
    return render_template("register.html", event=event)

@app.route("/my-events", methods=["GET", "POST"])
def my_events():
    records = []
    email = request.values.get("email", "").strip()
    if email:
        with db() as con:
            records = con.execute("SELECT * FROM registrations WHERE email=? ORDER BY created_at DESC", (email,)).fetchall()
    return render_template("my_events.html", records=records, email=email)

@app.route("/about")
def about():
    return render_template("about.html")

init_db()

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
