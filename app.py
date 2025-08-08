from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB_PATH = "employees.db"


def init_sqlite_db():
    # single-line (concatenated) SQL string avoids triple-quote copy/paste problems
    sql = (
        "CREATE TABLE IF NOT EXISTS employees ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "name TEXT NOT NULL, "
        "department TEXT NOT NULL, "
        "salary REAL NOT NULL)"
    )
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(sql)
        conn.commit()


init_sqlite_db()


@app.route("/")
def index():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM employees")
        employees = cur.fetchall()
    return render_template("index.html", employees=employees)


@app.route("/add", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        name = request.form["name"]
        dept = request.form["department"]
        salary = request.form["salary"]
        with sqlite3.connect(DB_PATH) as conn:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO employees (name, department, salary) VALUES (?, ?, ?)",
                (name, dept, salary),
            )
            conn.commit()
        return redirect(url_for("index"))
    return render_template("add.html")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_employee(id):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        if request.method == "POST":
            name = request.form["name"]
            dept = request.form["department"]
            salary = request.form["salary"]
            cur.execute(
                "UPDATE employees SET name=?, department=?, salary=? WHERE id=?",
                (name, dept, salary, id),
            )
            conn.commit()
            return redirect(url_for("index"))

        cur.execute("SELECT * FROM employees WHERE id=?", (id,))
        employee = cur.fetchone()
    return render_template("edit.html", employee=employee)


@app.route("/delete/<int:id>")
def delete_employee(id):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM employees WHERE id=?", (id,))
        conn.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
