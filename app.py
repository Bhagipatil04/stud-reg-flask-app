import os
import re
import pymysql
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for


def load_dotenv_file(path=".env"):
    """Load simple KEY=VALUE pairs from a local .env file if present."""
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)


load_dotenv_file()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "flaskuser"),
    "password": os.environ.get("DB_PASSWORD", "StrongPass123!"),
    "database": os.environ.get("DB_NAME", "student_db"),
    "cursorclass": pymysql.cursors.DictCursor,
    "connect_timeout": 5,
}

COURSES = [
    "MCA",
    "BCA",
    "B.Tech Computer Science",
    "B.Sc IT",
    "M.Sc Computer Science",
    "Data Science",
]

NAME_REGEX = re.compile(r"^[A-Za-z][A-Za-z\s.'-]{1,99}$")
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^[0-9]{10}$")


def get_db_connection():
    return pymysql.connect(**DB_CONFIG)


def ensure_table_exists():
    """Create the students table automatically if MySQL is already reachable."""
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    phone VARCHAR(20) NOT NULL,
                    course VARCHAR(100) NOT NULL,
                    address TEXT NOT NULL
                )
                """
            )
        conn.commit()
    except pymysql.MySQLError as exc:
        app.logger.warning("Skipping auto table check at startup: %s", exc)
    finally:
        if conn:
            conn.close()


def extract_form_data(form):
    return {
        "name": form.get("name", "").strip(),
        "email": form.get("email", "").strip(),
        "phone": form.get("phone", "").strip(),
        "course": form.get("course", "").strip(),
        "address": form.get("address", "").strip(),
    }


def validate_student(data):
    errors = []
    if not data["name"] or not NAME_REGEX.match(data["name"]):
        errors.append(
            "Name must be 2 to 100 characters and contain only letters, spaces, dots, apostrophes, or hyphens."
        )
    if not data["email"] or len(data["email"]) > 100 or not EMAIL_REGEX.match(data["email"]):
        errors.append("Please enter a valid email address (max 100 characters).")
    if not data["phone"] or not PHONE_REGEX.match(data["phone"]):
        errors.append("Phone number must be exactly 10 digits.")
    if data["course"] not in COURSES:
        errors.append("Please select a valid course from the list.")
    if not data["address"] or len(data["address"]) < 5 or len(data["address"]) > 500:
        errors.append("Address must be between 5 and 500 characters.")
    return errors


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", courses=COURSES, form_data={})


@app.route("/register", methods=["POST"])
def register():
    form_data = extract_form_data(request.form)
    errors = validate_student(form_data)
    if errors:
        for err in errors:
            flash(err, "error")
        return render_template("index.html", courses=COURSES, form_data=form_data), 400

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO students (name, email, phone, course, address)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    form_data["name"],
                    form_data["email"],
                    form_data["phone"],
                    form_data["course"],
                    form_data["address"],
                ),
            )
        conn.commit()
        flash("Student registered successfully!", "success")
        return redirect(url_for("index"))
    except pymysql.MySQLError as exc:
        app.logger.error("Database insert error: %s", exc)
        flash("Database error while saving student details. Please try again.", "error")
        return render_template("index.html", courses=COURSES, form_data=form_data), 500
    finally:
        if conn:
            conn.close()


@app.route("/students", methods=["GET"])
def view_students():
    conn = None
    students = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, name, email, phone, course, address FROM students ORDER BY id DESC"
            )
            students = cursor.fetchall()
    except pymysql.MySQLError as exc:
        app.logger.error("Database fetch error: %s", exc)
        flash("Could not load student records from the database.", "error")
    finally:
        if conn:
            conn.close()

    return render_template("students.html", students=students)


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    if request.method == "GET":
        conn = None
        student = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, name, email, phone, course, address FROM students WHERE id = %s",
                    (student_id,),
                )
                student = cursor.fetchone()
        except pymysql.MySQLError as exc:
            app.logger.error("Database fetch error on edit: %s", exc)
            flash("Database error while loading student record.", "error")
            return redirect(url_for("view_students"))
        finally:
            if conn:
                conn.close()

        if not student:
            flash("Student record not found.", "error")
            return redirect(url_for("view_students"))

        course_options = list(COURSES)
        if student["course"] and student["course"] not in course_options:
            course_options.append(student["course"])
        return render_template("edit.html", student=student, courses=course_options)

    form_data = extract_form_data(request.form)
    form_data["id"] = student_id
    errors = validate_student(form_data)
    if errors:
        for err in errors:
            flash(err, "error")
        return render_template("edit.html", student=form_data, courses=COURSES), 400

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            updated = cursor.execute(
                """
                UPDATE students
                SET name = %s, email = %s, phone = %s, course = %s, address = %s
                WHERE id = %s
                """,
                (
                    form_data["name"],
                    form_data["email"],
                    form_data["phone"],
                    form_data["course"],
                    form_data["address"],
                    student_id,
                ),
            )
            if updated == 0:
                cursor.execute("SELECT id FROM students WHERE id = %s", (student_id,))
                if not cursor.fetchone():
                    flash("Student record not found.", "error")
                    return redirect(url_for("view_students"))
        conn.commit()
        flash("Student record updated successfully!", "success")
        return redirect(url_for("view_students"))
    except pymysql.MySQLError as exc:
        app.logger.error("Database update error: %s", exc)
        flash("Database error while updating student record.", "error")
        return render_template("edit.html", student=form_data, courses=COURSES), 500
    finally:
        if conn:
            conn.close()


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            deleted = cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
        conn.commit()
        if deleted:
            flash("Student record deleted successfully.", "success")
        else:
            flash("Student record not found.", "error")
    except pymysql.MySQLError as exc:
        app.logger.error("Database delete error: %s", exc)
        flash("Database error while deleting student record.", "error")
    finally:
        if conn:
            conn.close()

    return redirect(url_for("view_students"))


if __name__ == "__main__":
    ensure_table_exists()
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
