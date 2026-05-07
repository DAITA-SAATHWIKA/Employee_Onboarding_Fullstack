"""
TalentEdge Employee Onboarding Management System
Main Flask Application
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, Response
import pymysql
import os
import csv
import io
from functools import wraps

app = Flask(__name__)
app.secret_key = "talentedge_secret_key_2024"  # Change this in production

# ─── MySQL Configuration ────────────────────────────────────────────────────
def _mysql_config():
    return {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),//use your mysql password
        "database": os.getenv("MYSQL_DB", "talentedge"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
    }

def _get_server_conn():
    cfg = _mysql_config()
    return pymysql.connect(
        host=cfg["host"],
        user=cfg["user"],
        password=cfg["password"],
        port=cfg["port"],
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )

def get_db():
    cfg = _mysql_config()
    return pymysql.connect(
        host=cfg["host"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        port=cfg["port"],
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )

def _stringify_datetimes(rows, keys):
    for r in rows:
        for k in keys:
            v = r.get(k)
            if hasattr(v, "strftime"):
                r[k] = v.strftime("%Y-%m-%d %H:%M:%S")
    return rows

def init_db():
    cfg = _mysql_config()
    server_conn = _get_server_conn()
    with server_conn.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{cfg['database']}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    server_conn.close()

    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                employee_id INT PRIMARY KEY AUTO_INCREMENT,
                name        VARCHAR(255) NOT NULL,
                email       VARCHAR(255) NOT NULL UNIQUE,
                password    VARCHAR(255) NOT NULL,
                role        ENUM('hr','employee') NOT NULL,
                department  VARCHAR(255),
                start_date  VARCHAR(50),
                created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB;
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id          INT PRIMARY KEY AUTO_INCREMENT,
                title       VARCHAR(255) NOT NULL,
                description TEXT,
                category    VARCHAR(120),
                order_num   INT DEFAULT 0
            ) ENGINE=InnoDB;
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employee_task_progress (
                id           INT PRIMARY KEY AUTO_INCREMENT,
                employee_id  INT NOT NULL,
                task_id      INT NOT NULL,
                completed    TINYINT(1) DEFAULT 0,
                completed_at DATETIME NULL,
                UNIQUE KEY uniq_employee_task (employee_id, task_id),
                CONSTRAINT fk_progress_employee FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE,
                CONSTRAINT fk_progress_task     FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
            ) ENGINE=InnoDB;
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resources (
                id          INT PRIMARY KEY AUTO_INCREMENT,
                title       VARCHAR(255) NOT NULL,
                description TEXT,
                category    VARCHAR(120),
                url         TEXT,
                icon        VARCHAR(20) DEFAULT '📄'
            ) ENGINE=InnoDB;
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id INT PRIMARY KEY AUTO_INCREMENT,
                employee_id INT NOT NULL,
                sender_role ENUM('hr','employee') NOT NULL,
                message     TEXT NOT NULL,
                rating      INT NULL,
                onboarding_clarity VARCHAR(50),
                resources_helpful  VARCHAR(50),
                difficulties       TEXT,
                suggestions        TEXT,
                date        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_feedback_employee FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
            ) ENGINE=InnoDB;
        """)

        cursor.execute("SELECT COUNT(*) AS cnt FROM employees")
        if (cursor.fetchone() or {}).get("cnt", 0) == 0:
            cursor.execute(
                "INSERT INTO employees (name, email, password, role, department, start_date) VALUES (%s,%s,%s,%s,%s,%s)",
                ("Sarah Mitchell", "hr@talentedge.com", "hr123", "hr", "Human Resources", "2022-01-10"),
            )

            cursor.executemany(
                "INSERT INTO employees (name, email, password, role, department, start_date) VALUES (%s,%s,%s,%s,%s,%s)",
                [
                    ("Alex Johnson", "alex@talentedge.com", "emp123", "employee", "Engineering", "2024-11-01"),
                    ("Priya Sharma", "priya@talentedge.com", "emp123", "employee", "Marketing", "2024-11-05"),
                    ("Marcus Lee", "marcus@talentedge.com", "emp123", "employee", "Design", "2024-11-08"),
                    ("Aisha Patel", "aisha@talentedge.com", "emp123", "employee", "Finance", "2024-11-12"),
                ],
            )

            cursor.executemany(
                "INSERT INTO tasks (title, description, category, order_num) VALUES (%s,%s,%s,%s)",
                [
                    ("Submit Personal Documents", "Upload ID, address proof, and bank details.", "Documentation", 1),
                    ("Complete IT Setup", "Set up laptop, email, and required software tools.", "IT", 2),
                    ("Read Company Policies", "Review the employee handbook and HR policies.", "Policy", 3),
                    ("Attend Orientation Session", "Attend the 2-hour virtual onboarding orientation.", "Training", 4),
                    ("Meet Your Team", "Schedule intro calls with your direct team members.", "Social", 5),
                    ("Set Up Benefits & Payroll", "Complete enrollment for health benefits and payroll.", "HR", 6),
                    ("Complete Security Training", "Finish the mandatory cybersecurity awareness course.", "Training", 7),
                    ("Review Role & Responsibilities", "Go through your job description with your manager.", "Role", 8),
                ],
            )

            cursor.executemany(
                "INSERT INTO employee_task_progress (employee_id, task_id, completed, completed_at) VALUES (%s,%s,%s,%s)",
                [
                    (2, 1, 1, "2024-11-02 09:00:00"),
                    (2, 2, 1, "2024-11-02 11:00:00"),
                    (2, 3, 1, "2024-11-03 10:00:00"),
                    (2, 4, 1, "2024-11-04 14:00:00"),
                    (2, 5, 1, "2024-11-05 16:00:00"),
                    (2, 6, 0, None),
                    (2, 7, 0, None),
                    (2, 8, 0, None),
                    (3, 1, 1, "2024-11-06 09:00:00"),
                    (3, 2, 1, "2024-11-06 10:00:00"),
                    (3, 3, 1, "2024-11-07 09:00:00"),
                    (3, 4, 1, "2024-11-07 14:00:00"),
                    (3, 5, 1, "2024-11-08 11:00:00"),
                    (3, 6, 1, "2024-11-08 15:00:00"),
                    (3, 7, 1, "2024-11-09 10:00:00"),
                    (3, 8, 1, "2024-11-09 13:00:00"),
                    (4, 1, 1, "2024-11-09 09:00:00"),
                    (4, 2, 1, "2024-11-09 11:00:00"),
                    (4, 3, 0, None),
                    (4, 4, 0, None),
                    (4, 5, 0, None),
                    (4, 6, 0, None),
                    (4, 7, 0, None),
                    (4, 8, 0, None),
                ],
            )

            cursor.executemany(
                """INSERT INTO feedback (employee_id, sender_role, message, rating, onboarding_clarity, resources_helpful, difficulties, suggestions, date)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                [
                    (2, "employee", "General check in.", 4, "Yes", "Yes", "IT setup took a while.", "Maybe provide a clearer guide for VPN.", "2024-11-06 17:00:00"),
                    (2, "hr", "Welcome to the team Alex! Let us know if you need anything.", None, None, None, None, None, "2024-11-06 18:00:00"),
                    (3, "employee", "All good over here.", 5, "Yes", "Yes", "None!", "No suggestions, it was great.", "2024-11-10 16:00:00"),
                    (4, "employee", "Process was okay.", 3, "Partially", "Somewhat", "Benefits portal was confusing.", "Include a video tutorial for benefits enrollment.", "2024-11-11 10:00:00"),
                ],
            )

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def hr_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("role") != "hr":
            flash("Access denied. HR only.", "danger")
            return redirect(url_for("employee_dashboard"))
        return f(*args, **kwargs)
    return decorated

@app.route("/")
def index():
    if "user_id" in session:
        if session["role"] == "hr":
            return redirect(url_for("hr_dashboard"))
        return redirect(url_for("employee_dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        conn = get_db()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM employees WHERE email = %s AND password = %s",
                (email, password)
            )
            user = cursor.fetchone()
        conn.close()

        if user:
            session["user_id"] = user["employee_id"]
            session["user_name"] = user["name"]
            session["role"] = user["role"]
            flash(f"Welcome back, {user['name']}! 👋", "success")
            if user["role"] == "hr":
                return redirect(url_for("hr_dashboard"))
            return redirect(url_for("employee_dashboard"))
        else:
            flash("Invalid email or password. Please try again.", "danger")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def employee_dashboard():
    if session["role"] == "hr":
        return redirect(url_for("hr_dashboard"))

    emp_id = session["user_id"]
    conn   = get_db()

    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT t.*, COALESCE(p.completed, 0) AS completed, p.completed_at
            FROM tasks t
            LEFT JOIN employee_task_progress p
                ON t.id = p.task_id AND p.employee_id = %s
            ORDER BY t.order_num
        """, (emp_id,))
        tasks = cursor.fetchall()
    _stringify_datetimes(tasks, ["completed_at"])

    total     = len(tasks)
    completed = sum(1 for t in tasks if t["completed"])
    percent   = int((completed / total) * 100) if total > 0 else 0

    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT feedback_id FROM feedback WHERE employee_id = %s AND sender_role = 'employee'", (emp_id,)
        )
        has_feedback = cursor.fetchone()
    
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT * FROM feedback WHERE employee_id = %s AND sender_role = 'hr' ORDER BY date DESC
        """, (emp_id,))
        hr_messages = cursor.fetchall()
    _stringify_datetimes(hr_messages, ["date"])

    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM employees WHERE employee_id = %s", (emp_id,)
        )
        employee = cursor.fetchone()

    conn.close()
    return render_template(
        "employee_dashboard.html",
        tasks=tasks,
        total=total,
        completed=completed,
        percent=percent,
        employee=employee,
        has_feedback=has_feedback,
        hr_messages=hr_messages
    )

@app.route("/task/toggle/<int:task_id>", methods=["POST"])
@login_required
def toggle_task(task_id):
    emp_id = session["user_id"]
    conn   = get_db()

    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM employee_task_progress WHERE employee_id = %s AND task_id = %s",
            (emp_id, task_id)
        )
        existing = cursor.fetchone()

        if existing:
            new_state = 1 - int(existing["completed"])
            if new_state == 1:
                cursor.execute(
                    "UPDATE employee_task_progress SET completed = %s, completed_at = NOW() WHERE employee_id = %s AND task_id = %s",
                    (new_state, emp_id, task_id),
                )
            else:
                cursor.execute(
                    "UPDATE employee_task_progress SET completed = %s, completed_at = NULL WHERE employee_id = %s AND task_id = %s",
                    (new_state, emp_id, task_id),
                )
        else:
            cursor.execute(
                "INSERT INTO employee_task_progress (employee_id, task_id, completed, completed_at) VALUES (%s,%s,1,NOW())",
                (emp_id, task_id),
            )

        conn.commit()

        cursor.execute("""
            SELECT COALESCE(p.completed, 0) AS completed
            FROM tasks t
            LEFT JOIN employee_task_progress p ON t.id = p.task_id AND p.employee_id = %s
        """, (emp_id,))
        tasks = cursor.fetchall()
    conn.close()

    total     = len(tasks)
    completed = sum(1 for t in tasks if t["completed"])
    percent   = int((completed / total) * 100) if total > 0 else 0

    return jsonify({"success": True, "completed": completed, "total": total, "percent": percent})

@app.route("/resources")
@login_required
def resources():
    conn      = get_db()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM resources ORDER BY category, title")
        resources = cursor.fetchall()
    conn.close()
    return render_template("resources.html", resources=resources)

@app.route("/feedback", methods=["GET", "POST"])
@login_required
def feedback():
    emp_id = session["user_id"]
    conn   = get_db()

    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM feedback WHERE employee_id = %s AND sender_role = 'employee'", (emp_id,)
        )
        existing = cursor.fetchone()
    if existing:
        _stringify_datetimes([existing], ["date"])

    if request.method == "POST":
        if existing:
            flash("You have already submitted your feedback.", "warning")
            return redirect(url_for("employee_dashboard"))

        rating   = request.form.get("rating")
        clarity = request.form.get("onboarding_clarity", "")
        resources_val = request.form.get("resources_helpful", "")
        difficulties = request.form.get("difficulties", "").strip()
        suggestions = request.form.get("suggestions", "").strip()

        if not rating:
            flash("Please select a rating.", "danger")
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM employees WHERE employee_id = %s", (emp_id,))
                employee = cursor.fetchone()
            conn.close()
            return render_template("feedback.html", existing=existing, employee=employee)

        with conn.cursor() as cursor:
            cursor.execute(
                """INSERT INTO feedback (
                    employee_id, sender_role, rating, message,
                    onboarding_clarity, resources_helpful, difficulties, suggestions
                ) VALUES (%s, 'employee', %s, 'Detailed Feedback Submitted', %s, %s, %s, %s)""",
                (emp_id, int(rating), clarity, resources_val, difficulties, suggestions)
            )
            conn.commit()
        conn.close()
        flash("Thank you for your feedback! 🎉", "success")
        return redirect(url_for("employee_dashboard"))

    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM employees WHERE employee_id = %s", (emp_id,)
        )
        employee = cursor.fetchone()
    conn.close()
    return render_template("feedback.html", existing=existing, employee=employee)

@app.route("/hr/dashboard")
@login_required
@hr_required
def hr_dashboard():
    conn = get_db()

    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM tasks")
        total_tasks = (cursor.fetchone() or {}).get("cnt", 0)

        cursor.execute("""
            SELECT
                e.employee_id,
                e.name,
                e.email,
                e.department,
                e.start_date,
                COUNT(CASE WHEN p.completed = 1 THEN 1 END) AS completed_tasks
            FROM employees e
            LEFT JOIN employee_task_progress p ON e.employee_id = p.employee_id
            WHERE e.role = 'employee'
            GROUP BY e.employee_id
            ORDER BY e.name
        """)
        employees = cursor.fetchall()

    total_employees = len(employees)
    fully_done      = sum(1 for e in employees if e["completed_tasks"] == total_tasks)
    avg_progress    = int(
        sum(e["completed_tasks"] for e in employees) / (total_employees * total_tasks) * 100
    ) if total_employees > 0 and total_tasks > 0 else 0

    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM feedback WHERE sender_role = 'employee'")
        feedback_count = (cursor.fetchone() or {}).get("cnt", 0)

    conn.close()
    return render_template(
        "hr_dashboard.html",
        employees=employees,
        total_tasks=total_tasks,
        total_employees=total_employees,
        fully_done=fully_done,
        avg_progress=avg_progress,
        feedback_count=feedback_count
    )

@app.route("/hr/employee/add", methods=["POST"])
@login_required
@hr_required
def hr_add_employee():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    department = request.form.get("department", "").strip()
    start_date = request.form.get("start_date", "").strip()
    password = request.form.get("password", "emp123").strip()

    if not name or not email:
        flash("Name and Email are required.", "danger")
        return redirect(url_for("hr_dashboard"))

    conn = get_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """INSERT INTO employees (name, email, password, role, department, start_date)
                   VALUES (%s, %s, %s, 'employee', %s, %s)""",
                (name, email, password, department, start_date)
            )
        conn.commit()
        flash(f"Employee {name} added successfully.", "success")
    except pymysql.err.IntegrityError:
        flash("Email already exists.", "danger")
    finally:
        conn.close()

    return redirect(url_for("hr_dashboard"))

@app.route("/hr/employee/delete/<int:emp_id>", methods=["POST"])
@login_required
@hr_required
def hr_delete_employee(emp_id):
    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM employee_task_progress WHERE employee_id = %s", (emp_id,))
        cursor.execute("DELETE FROM feedback WHERE employee_id = %s", (emp_id,))
        cursor.execute("DELETE FROM employees WHERE employee_id = %s AND role = 'employee'", (emp_id,))
    conn.commit()
    conn.close()

    flash("Employee deleted successfully.", "success")
    return redirect(url_for("hr_dashboard"))

@app.route("/hr/employee/<int:emp_id>")
@login_required
@hr_required
def hr_employee_detail(emp_id):
    conn = get_db()

    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM employees WHERE employee_id = %s AND role = 'employee'", (emp_id,)
        )
        employee = cursor.fetchone()

    if not employee:
        flash("Employee not found.", "danger")
        return redirect(url_for("hr_dashboard"))

    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT t.*, COALESCE(p.completed, 0) AS completed, p.completed_at
            FROM tasks t
            LEFT JOIN employee_task_progress p
                ON t.id = p.task_id AND p.employee_id = %s
            ORDER BY t.order_num
        """, (emp_id,))
        tasks = cursor.fetchall()
    _stringify_datetimes(tasks, ["completed_at"])

    total     = len(tasks)
    completed = sum(1 for t in tasks if t["completed"])
    percent   = int((completed / total) * 100) if total > 0 else 0

    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM feedback WHERE employee_id = %s AND sender_role = 'employee' ORDER BY date DESC LIMIT 1", (emp_id,)
        )
        emp_feedback = cursor.fetchone()
    if emp_feedback:
        _stringify_datetimes([emp_feedback], ["date"])
    
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM feedback WHERE employee_id = %s ORDER BY date ASC", (emp_id,)
        )
        feedback_history = cursor.fetchall()
    _stringify_datetimes(feedback_history, ["date"])

    conn.close()
    return render_template(
        "hr_employee_detail.html",
        employee=employee,
        tasks=tasks,
        total=total,
        completed=completed,
        percent=percent,
        emp_feedback=emp_feedback,
        feedback_history=feedback_history
    )
    
@app.route("/hr/feedback/send/<int:emp_id>", methods=["POST"])
@login_required
@hr_required
def hr_send_feedback(emp_id):
    message = request.form.get("message", "").strip()
    if not message:
        flash("Message cannot be empty.", "danger")
        return redirect(url_for('hr_employee_detail', emp_id=emp_id))
        
    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO feedback (employee_id, sender_role, message) VALUES (%s, 'hr', %s)",
            (emp_id, message)
        )
    conn.commit()
    conn.close()
    
    flash("Feedback sent to employee successfully.", "success")
    return redirect(url_for('hr_employee_detail', emp_id=emp_id))

@app.route("/hr/feedback")
@login_required
@hr_required
def hr_feedback():
    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT f.*, e.name AS employee_name, e.department
            FROM feedback f
            JOIN employees e ON f.employee_id = e.employee_id
            WHERE f.sender_role = 'employee'
            ORDER BY f.date DESC
        """)
        all_feedback = cursor.fetchall()
    _stringify_datetimes(all_feedback, ["date"])

    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT AVG(rating) AS avg_rating FROM feedback WHERE sender_role = 'employee' AND rating IS NOT NULL"
        )
        avg_rating = (cursor.fetchone() or {}).get("avg_rating")
    avg_rating = round(avg_rating, 1) if avg_rating else 0

    conn.close()
    return render_template(
        "hr_feedback.html",
        all_feedback=all_feedback,
        avg_rating=avg_rating
    )

@app.route("/hr/resource/add", methods=["POST"])
@login_required
@hr_required
def hr_add_resource():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category = request.form.get("category", "General").strip()
    url = request.form.get("url", "").strip()
    icon = request.form.get("icon", "📄").strip()

    if not title or not url:
        flash("Title and URL are required.", "danger")
        return redirect(url_for("resources"))
        
    if not icon:
        icon = '📄'

    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO resources (title, description, category, url, icon) VALUES (%s, %s, %s, %s, %s)",
            (title, description, category, url, icon)
        )
    conn.commit()
    conn.close()

    flash(f"Resource '{title}' added successfully.", "success")
    return redirect(url_for("resources"))

@app.route("/hr/resource/delete/<int:res_id>", methods=["POST"])
@login_required
@hr_required
def hr_delete_resource(res_id):
    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM resources WHERE id = %s", (res_id,))
    conn.commit()
    conn.close()

    flash("Resource deleted successfully.", "success")
    return redirect(url_for("resources"))

@app.route("/hr/tasks")
@login_required
@hr_required
def hr_tasks():
    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM tasks ORDER BY order_num")
        tasks = cursor.fetchall()
    conn.close()
    return render_template("hr_tasks.html", tasks=tasks)

@app.route("/hr/task/add", methods=["POST"])
@login_required
@hr_required
def hr_add_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category = request.form.get("category", "General").strip()
    order_num = request.form.get("order_num", 0)

    if not title:
        flash("Task title is required.", "danger")
        return redirect(url_for("hr_tasks"))

    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO tasks (title, description, category, order_num) VALUES (%s, %s, %s, %s)",
            (title, description, category, order_num)
        )
    conn.commit()
    conn.close()

    flash(f"Task '{title}' added.", "success")
    return redirect(url_for("hr_tasks"))

@app.route("/hr/task/edit", methods=["POST"])
@login_required
@hr_required
def hr_edit_task():
    task_id = request.form.get("task_id")
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category = request.form.get("category", "General").strip()
    order_num = request.form.get("order_num", 0)

    if not task_id or not title:
        flash("Invalid task data.", "danger")
        return redirect(url_for("hr_tasks"))

    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE tasks SET title = %s, description = %s, category = %s, order_num = %s WHERE id = %s",
            (title, description, category, order_num, task_id)
        )
    conn.commit()
    conn.close()

    flash(f"Task '{title}' updated.", "success")
    return redirect(url_for("hr_tasks"))

@app.route("/hr/task/delete/<int:task_id>", methods=["POST"])
@login_required
@hr_required
def hr_delete_task(task_id):
    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM employee_task_progress WHERE task_id = %s", (task_id,))
        cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    conn.commit()
    conn.close()

    flash("Task deleted successfully.", "success")
    return redirect(url_for("hr_tasks"))

@app.route("/download_report")
@login_required
@hr_required
def download_report():
    conn = get_db()
    
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS cnt FROM tasks")
        total_tasks = (cursor.fetchone() or {}).get("cnt", 0)
    
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT 
                e.employee_id, 
                e.name, 
                COUNT(CASE WHEN p.completed = 1 THEN 1 END) AS completed_tasks,
                (SELECT rating FROM feedback f WHERE f.employee_id = e.employee_id AND f.sender_role = 'employee' ORDER BY date DESC LIMIT 1) as latest_rating
            FROM employees e
            LEFT JOIN employee_task_progress p ON e.employee_id = p.employee_id AND p.completed = 1
            WHERE e.role = 'employee'
            GROUP BY e.employee_id
            ORDER BY e.employee_id
        """)
        employees = cursor.fetchall()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Employee ID', 'Name', 'Total Tasks', 'Completed', 'Remaining', 'Progress', 'Latest Rating'])
    
    for emp in employees:
        emp_id_str = f"EMP{emp['employee_id']:03d}"
        completed = emp['completed_tasks']
        remaining = total_tasks - completed
        progress = f"{int((completed / total_tasks) * 100) if total_tasks > 0 else 0}%"
        rating = emp['latest_rating'] if emp['latest_rating'] else "N/A"
        writer.writerow([emp_id_str, emp['name'], total_tasks, completed, remaining, progress, rating])
        
    conn.close()
    
    response = Response(
        output.getvalue(),
        mimetype="text/csv",
        content_type="text/csv"
    )
    response.headers["Content-Disposition"] = "attachment; filename=onboarding_report.csv"
    return response

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
