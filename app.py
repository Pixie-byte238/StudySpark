from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB = Path(__file__).with_name("studyspark.db")

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS homework (
          id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT NOT NULL,
          task TEXT NOT NULL, due_date TEXT, done INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS todos (
          id INTEGER PRIMARY KEY AUTOINCREMENT, task TEXT NOT NULL,
          done INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS timetable (
          id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT NOT NULL,
          time TEXT NOT NULL, subject TEXT NOT NULL
        );
        """)
        if db.execute("SELECT COUNT(*) FROM timetable").fetchone()[0] == 0:
            db.executemany("INSERT INTO timetable(day,time,subject) VALUES(?,?,?)", [
                ("Monday","08:00","Mathematics"), ("Monday","09:00","Science"),
                ("Tuesday","08:00","English"), ("Tuesday","09:00","History"),
                ("Wednesday","08:00","Computer"), ("Wednesday","09:00","Hindi")
            ])

@app.route("/")
def index():
    with connect() as db:
        homework = db.execute("SELECT * FROM homework ORDER BY done, due_date").fetchall()
        todos = db.execute("SELECT * FROM todos ORDER BY done, id DESC").fetchall()
        timetable = db.execute("""SELECT * FROM timetable ORDER BY
          CASE day WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2
          WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4
          WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 ELSE 7 END, time""").fetchall()
    total = len(homework)
    completed = sum(x["done"] for x in homework)
    progress = round(completed / total * 100) if total else 0
    return render_template("index.html", homework=homework, todos=todos,
        timetable=timetable, total=total, completed=completed, progress=progress)

@app.post("/homework/add")
def homework_add():
    subject, task = request.form.get("subject","").strip(), request.form.get("task","").strip()
    due = request.form.get("due_date","").strip()
    if subject and task:
        with connect() as db:
            db.execute("INSERT INTO homework(subject,task,due_date) VALUES(?,?,?)",(subject,task,due))
    return redirect(url_for("index") + "#homework")

@app.post("/homework/<int:item_id>/toggle")
def homework_toggle(item_id):
    with connect() as db: db.execute("UPDATE homework SET done=1-done WHERE id=?",(item_id,))
    return redirect(url_for("index") + "#homework")

@app.post("/homework/<int:item_id>/delete")
def homework_delete(item_id):
    with connect() as db: db.execute("DELETE FROM homework WHERE id=?",(item_id,))
    return redirect(url_for("index") + "#homework")

@app.post("/todo/add")
def todo_add():
    task = request.form.get("task","").strip()
    if task:
        with connect() as db: db.execute("INSERT INTO todos(task) VALUES(?)",(task,))
    return redirect(url_for("index") + "#todo")

@app.post("/todo/<int:item_id>/toggle")
def todo_toggle(item_id):
    with connect() as db: db.execute("UPDATE todos SET done=1-done WHERE id=?",(item_id,))
    return redirect(url_for("index") + "#todo")

@app.post("/todo/<int:item_id>/delete")
def todo_delete(item_id):
    with connect() as db: db.execute("DELETE FROM todos WHERE id=?",(item_id,))
    return redirect(url_for("index") + "#todo")

@app.post("/timetable/add")
def timetable_add():
    day, time, subject = (request.form.get(k,"").strip() for k in ("day","time","subject"))
    if day and time and subject:
        with connect() as db:
            db.execute("INSERT INTO timetable(day,time,subject) VALUES(?,?,?)",(day,time,subject))
    return redirect(url_for("index") + "#timetable")

@app.post("/timetable/<int:item_id>/delete")
def timetable_delete(item_id):
    with connect() as db: db.execute("DELETE FROM timetable WHERE id=?",(item_id,))
    return redirect(url_for("index") + "#timetable")

@app.get("/api/progress")
def progress_api():
    with connect() as db:
        total = db.execute("SELECT COUNT(*) FROM homework").fetchone()[0]
        done = db.execute("SELECT COUNT(*) FROM homework WHERE done=1").fetchone()[0]
    return jsonify(total=total, completed=done, percent=round(done/total*100) if total else 0)

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
