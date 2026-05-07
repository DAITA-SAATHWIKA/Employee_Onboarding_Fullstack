# TalentEdge — Employee Onboarding Management System

A simple Flask web application that helps HR teams manage employee onboarding.

---

## 📁 Project Structure

```
talentedge/
├── app.py                    # Main Flask application (routes, DB logic)
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── instance/
│   └── onboarding.db         # SQLite database (auto-created on first run)
├── templates/
│   ├── base.html             # Base layout with navbar
│   ├── login.html            # Login page
│   ├── employee_dashboard.html  # Employee checklist view
│   ├── resources.html        # Resource library
│   ├── feedback.html         # Feedback form
│   ├── hr_dashboard.html     # HR overview & progress report
│   ├── hr_employee_detail.html  # HR: single employee detail
│   └── hr_feedback.html      # HR: all feedback
└── static/
    ├── css/
    │   └── style.css         # All styling
    └── js/
        └── main.js           # Task toggling, filters, star ratings
```

---

## 🗄️ Database Schema

```sql
-- Users (both HR and employees share this table)
CREATE TABLE employees (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    email       TEXT UNIQUE NOT NULL,
    password    TEXT NOT NULL,
    role        TEXT NOT NULL CHECK(role IN ('hr', 'employee')),
    department  TEXT,
    start_date  TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Master list of onboarding tasks
CREATE TABLE tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT,
    category    TEXT,
    order_num   INTEGER DEFAULT 0
);

-- Which tasks each employee has completed
CREATE TABLE employee_task_progress (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id  INTEGER NOT NULL,
    task_id      INTEGER NOT NULL,
    completed    INTEGER DEFAULT 0,
    completed_at DATETIME,
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    FOREIGN KEY (task_id)     REFERENCES tasks(id),
    UNIQUE(employee_id, task_id)
);

-- Company resources (documents, guides, links)
CREATE TABLE resources (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT,
    category    TEXT,
    url         TEXT,
    icon        TEXT DEFAULT '📄'
);

-- Onboarding feedback from employees
CREATE TABLE feedback (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    rating      INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
    comments    TEXT,
    submitted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id)
);
```

---

## 🚀 How to Run Locally

### 1. Make sure Python is installed
```
python --version   # Should be 3.8 or higher
```

### 2. (Optional but recommended) Create a virtual environment
```bash
python -m venv venv

# Activate on Windows:
venv\Scripts\activate

# Activate on Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://127.0.0.1:5000
```

---

## 🔑 Demo Login Credentials

| Role     | Email                     | Password |
|----------|---------------------------|----------|
| HR Admin | hr@talentedge.com         | hr123    |
| Employee | alex@talentedge.com       | emp123   |
| Employee | priya@talentedge.com      | emp123   |
| Employee | marcus@talentedge.com     | emp123   |
| Employee | aisha@talentedge.com      | emp123   |

---

## ✨ Features

- **Login System** — Two roles: HR and Employee
- **Employee Dashboard** — Checklist with AJAX task toggling, live progress bar
- **Resource Library** — Filterable cards linking to documents/guides
- **Feedback Form** — Star rating + comments, stored in DB
- **HR Dashboard** — Progress report table for all employees
- **HR Employee Detail** — Per-employee task breakdown + feedback view
- **HR Feedback View** — All submitted feedback with average rating

---

## 📝 Notes for Students

- Passwords are stored in plain text for simplicity. In production, use `werkzeug.security` to hash them.
- The `secret_key` in `app.py` should be changed to a random string in production.
- Sample data is automatically inserted when the database is first created.
- To reset the database, simply delete `instance/onboarding.db` and restart the app.
