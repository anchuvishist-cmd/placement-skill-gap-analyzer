import csv
import io
import json
import os
import re
from collections import Counter
from functools import wraps
from typing import Optional
import joblib
import pandas as pd
from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from config import ADMIN_CONFIG, SECRET_KEY
from db_init import get_db_connection, init_database
from skill_engine.analyzer import analyze_skill_gap, compare_all_roles, get_all_skills
from skill_engine.quiz_bank import (
    build_adaptive_quiz,
    get_available_quiz_skills,
    grade_quiz,
    hydrate_questions,
)
from skill_engine.roles import JOB_ROLES

app = Flask(__name__)
app.secret_key = SECRET_KEY

MODEL_PATH = os.path.join("models", "placement_model.pkl")
META_PATH = os.path.join("models", "model_metadata.json")
model = joblib.load(MODEL_PATH)

# Ensure schema migrations and single main admin seed run idempotently on startup
_db_init_ok, _db_init_msg = init_database()

FEATURE_COLS = [
    "cgpa",
    "aptitude_score",
    "communication_score",
    "coding_score",
    "projects",
    "internships",
    "certifications",
    "backlogs",
]

FORM_SKILLS = get_all_skills()
QUIZ_SKILLS = get_available_quiz_skills()

PRESETS = {
    "strong": {
        "form": {
            "cgpa": 9.1,
            "aptitude_score": 92,
            "communication_score": 90,
            "coding_score": 94,
            "projects": 4,
            "internships": 2,
            "certifications": 5,
            "backlogs": 0,
            "target_role": "ML Engineer",
        },
        "skills": {
            "Python": 5, "SQL": 4, "Excel": 4, "Statistics": 4,
            "Power BI": 3, "OOP": 5, "Flask": 4, "Git": 5,
            "NumPy": 5, "Pandas": 5, "Scikit-learn": 5,
            "DSA": 4, "HTML/CSS": 4, "JavaScript": 3,
        },
    },
    "average": {
        "form": {
            "cgpa": 7.8,
            "aptitude_score": 75,
            "communication_score": 80,
            "coding_score": 72,
            "projects": 2,
            "internships": 1,
            "certifications": 3,
            "backlogs": 0,
            "target_role": "Data Analyst",
        },
        "skills": {
            "Python": 4, "SQL": 3, "Excel": 4, "Statistics": 2,
            "Power BI": 0, "OOP": 3, "Flask": 2, "Git": 3,
            "NumPy": 3, "Pandas": 3, "Scikit-learn": 2,
            "DSA": 2, "HTML/CSS": 3, "JavaScript": 2,
        },
    },
    "needs_work": {
        "form": {
            "cgpa": 6.4,
            "aptitude_score": 55,
            "communication_score": 58,
            "coding_score": 48,
            "projects": 1,
            "internships": 0,
            "certifications": 1,
            "backlogs": 2,
            "target_role": "Python Developer",
        },
        "skills": {
            "Python": 2, "SQL": 2, "Excel": 2, "Statistics": 1,
            "Power BI": 0, "OOP": 2, "Flask": 1, "Git": 2,
            "NumPy": 1, "Pandas": 1, "Scikit-learn": 0,
            "DSA": 1, "HTML/CSS": 2, "JavaScript": 1,
        },
    },
}


# ---------------------------------------------------------------------------
# Auth helpers & decorators
# ---------------------------------------------------------------------------
def current_user() -> Optional[dict]:
    return session.get("user")


def is_admin() -> bool:
    user = current_user()
    return bool(user and user.get("role") == "admin")


def _redirect_for_role(user: dict):
    if user.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("student_dashboard"))


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            flash("Please sign in to access your workspace.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            flash("Please sign in with the admin account to continue.", "warning")
            return redirect(url_for("login"))
        if user.get("role") != "admin":
            flash("Access restricted: Only the main admin can view all students' data.", "danger")
            return redirect(url_for("student_dashboard"))
        return fn(*args, **kwargs)
    return wrapper


@app.context_processor
def inject_globals():
    user = current_user()
    return {
        "current_user": user,
        "is_admin": bool(user and user.get("role") == "admin"),
        "admin_email_hint": ADMIN_CONFIG["email"],
    }


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------
def _safe_float(raw, default: Optional[float] = None, min_val: float = 0.0, max_val: float = 100.0) -> Optional[float]:
    if raw is None or str(raw).strip() == "":
        return default
    try:
        value = float(raw)
        return max(min_val, min(max_val, value))
    except (TypeError, ValueError):
        return default


def _safe_int(raw, default: int = 0, min_val: int = 0, max_val: int = 20) -> int:
    if raw is None or str(raw).strip() == "":
        return default
    try:
        value = int(float(raw))
        return max(min_val, min(max_val, value))
    except (TypeError, ValueError):
        return default


def _format_dt(dt) -> str:
    if dt is not None:
        try:
            return dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            return str(dt)
    return "—"


def _parse_json_safe(raw, fallback):
    if not raw:
        return fallback
    try:
        return json.loads(raw)
    except Exception:
        return fallback


def load_model_metadata() -> dict:
    if os.path.exists(META_PATH):
        try:
            with open(META_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "active_model": type(model).__name__,
        "trained_at": "Unknown",
        "dataset_path": "dataset/placement_data.csv",
        "dataset_rows": 0,
        "train_rows": 0,
        "test_rows": 0,
        "class_distribution": {"placed": 0, "not_placed": 0},
        "benchmarks": [],
        "confusion_matrix": {"labels": ["Not Placed", "Placed"], "matrix": [[0, 0], [0, 0]]},
        "feature_importances": get_feature_importances(),
    }


def predict_placement(student_input: dict) -> dict:
    df_input = pd.DataFrame([[student_input[col] for col in FEATURE_COLS]], columns=FEATURE_COLS)
    pred_class = int(model.predict(df_input)[0])

    if hasattr(model, "predict_proba"):
        prob_placed = float(model.predict_proba(df_input)[0][1])
        prob_pct = round(prob_placed * 100, 2)
    else:
        prob_pct = 100.0 if pred_class == 1 else 0.0

    if prob_pct >= 75:
        confidence = "Strong Chance"
    elif prob_pct >= 50:
        confidence = "Moderate Chance"
    else:
        confidence = "Needs Improvement"

    return {
        "status": "Placed" if pred_class == 1 else "Not Placed",
        "probability_pct": prob_pct,
        "confidence_label": confidence,
    }


def build_profile_insights(form_values: dict) -> list[dict]:
    insights = []
    if form_values["backlogs"] > 0:
        insights.append({
            "severity": "danger",
            "title": f"Clear {form_values['backlogs']} active backlog(s)",
            "detail": "Many recruiters require 0 active backlogs during campus shortlisting.",
        })
    if form_values["coding_score"] < 70:
        insights.append({
            "severity": "warning",
            "title": "Boost coding score above 75",
            "detail": "Solve timed DSA and SQL problems regularly to pass online assessments.",
        })
    if form_values["internships"] == 0:
        insights.append({
            "severity": "warning",
            "title": "Gain practical internship experience",
            "detail": "Even a short virtual or startup internship strongly lifts placement odds.",
        })
    if form_values["projects"] < 2:
        insights.append({
            "severity": "info",
            "title": "Build at least 2–3 end-to-end projects",
            "detail": "Deploy projects on GitHub with clear READMEs matching your target role.",
        })
    if form_values["aptitude_score"] < 65:
        insights.append({
            "severity": "info",
            "title": "Strengthen quantitative aptitude",
            "detail": "Practice probability, percentages, logical reasoning, and timed mocks.",
        })
    if form_values["communication_score"] < 65:
        insights.append({
            "severity": "info",
            "title": "Practice mock interviews",
            "detail": "Work on explaining your projects clearly using the STAR method.",
        })
    if not insights:
        insights.append({
            "severity": "success",
            "title": "Well-rounded placement profile",
            "detail": "Focus on mock interviews, role depth, and targeted MCQ practice.",
        })
    return insights


def get_feature_importances() -> list[dict]:
    estimator = model
    if hasattr(model, "named_steps") and "model" in model.named_steps:
        estimator = model.named_steps["model"]

    if hasattr(estimator, "feature_importances_"):
        pairs = list(zip(FEATURE_COLS, estimator.feature_importances_))
        total = sum(float(v) for _, v in pairs) or 1.0
        pairs.sort(key=lambda x: x[1], reverse=True)
        return [{"feature": k, "importance": round((float(v) / total) * 100, 2)} for k, v in pairs]
    if hasattr(estimator, "coef_"):
        coefs = [abs(float(v)) for v in estimator.coef_[0]]
        total = sum(coefs) or 1.0
        pairs = sorted(zip(FEATURE_COLS, coefs), key=lambda x: x[1], reverse=True)
        return [{"feature": k, "importance": round((v / total) * 100, 2)} for k, v in pairs]
    return [{"feature": col, "importance": 0.0} for col in FEATURE_COLS]


# ---------------------------------------------------------------------------
# Database query helpers (row-level isolation enforced via student_id)
# ---------------------------------------------------------------------------
def save_prediction_to_db(
    student_id: int,
    form_values: dict,
    skill_levels: dict,
    placement_res: dict,
    gap_res: dict,
) -> tuple[bool, Optional[int], str]:
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        compact_gaps = [
            {
                "skill": step["skill"],
                "gap": step["gap"],
                "current_level": step["current_level"],
                "required_level": step["required_level"],
                "severity": step["severity"],
            }
            for step in gap_res.get("learning_roadmap", [])
        ]

        sql = """
            INSERT INTO prediction_history (
                student_id, cgpa, aptitude_score, communication_score, coding_score,
                projects, internships, certifications, backlogs,
                target_role, role_readiness_pct, prediction, probability,
                skill_gaps_json, skills_json
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            student_id,
            form_values["cgpa"],
            form_values["aptitude_score"],
            form_values["communication_score"],
            form_values["coding_score"],
            form_values["projects"],
            form_values["internships"],
            form_values["certifications"],
            form_values["backlogs"],
            form_values["target_role"],
            gap_res["role_readiness_pct"],
            placement_res["status"],
            placement_res["probability_pct"],
            json.dumps(compact_gaps),
            json.dumps(skill_levels),
        )

        cursor.execute(sql, values)
        conn.commit()
        return True, cursor.lastrowid, "Analysis saved to your account successfully!"
    except Exception as e:
        return False, None, f"Could not save analysis to MySQL: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_history_records(
    student_id: Optional[int] = None,
    role_filter: Optional[str] = None,
    prediction_filter: Optional[str] = None,
    min_cgpa: Optional[float] = None,
    max_cgpa: Optional[float] = None,
    include_all_cols: bool = False,
) -> tuple[list, Optional[str]]:
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        if include_all_cols:
            cols = """
                p.id, p.student_id, s.full_name AS student_name, s.email AS student_email,
                s.contact_number AS student_contact,
                p.cgpa, p.aptitude_score, p.communication_score, p.coding_score,
                p.projects, p.internships, p.certifications, p.backlogs,
                p.target_role, p.role_readiness_pct, p.prediction, p.probability,
                p.skill_gaps_json, p.created_at
            """
        else:
            cols = """
                p.id, p.student_id, s.full_name AS student_name, s.email AS student_email,
                s.contact_number AS student_contact,
                p.cgpa, p.aptitude_score, p.communication_score, p.coding_score,
                p.target_role, p.role_readiness_pct, p.prediction, p.probability,
                p.skill_gaps_json, p.created_at
            """

        query = f"""
            SELECT {cols}
            FROM prediction_history p
            LEFT JOIN students s ON p.student_id = s.id
            WHERE 1=1
        """
        params = []
        if student_id is not None:
            query += " AND p.student_id = %s"
            params.append(student_id)
        if role_filter:
            query += " AND p.target_role = %s"
            params.append(role_filter)
        if prediction_filter in ("Placed", "Not Placed"):
            query += " AND p.prediction = %s"
            params.append(prediction_filter)
        if min_cgpa is not None:
            query += " AND p.cgpa >= %s"
            params.append(min_cgpa)
        if max_cgpa is not None:
            query += " AND p.cgpa <= %s"
            params.append(max_cgpa)
        query += " ORDER BY p.id DESC"

        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        for r in rows:
            r["created_at_str"] = _format_dt(r.get("created_at"))
            r["student_name"] = r.get("student_name") or "Legacy Record"
            r["student_email"] = r.get("student_email") or "—"
            r["student_contact"] = r.get("student_contact") or "—"
            r["skill_gaps"] = _parse_json_safe(r.get("skill_gaps_json"), [])
        return rows, None
    except Exception as e:
        return [], f"Database error: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_latest_prediction_for_student(student_id: int) -> Optional[dict]:
    rows, err = get_history_records(student_id=student_id, include_all_cols=True)
    if err or not rows:
        return None
    return rows[0]


def get_quiz_attempts(student_id: Optional[int] = None, limit: int = 50) -> tuple[list, Optional[str]]:
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT q.id, q.student_id, s.full_name AS student_name, s.email AS student_email,
                   q.prediction_id, q.target_role, q.quiz_mode, q.focus_skills,
                   q.score, q.total_questions, q.accuracy_pct, q.weak_skills_json, q.created_at
            FROM quiz_attempts q
            LEFT JOIN students s ON q.student_id = s.id
            WHERE 1=1
        """
        params = []
        if student_id is not None:
            query += " AND q.student_id = %s"
            params.append(student_id)
        query += " ORDER BY q.id DESC LIMIT %s"
        params.append(limit)

        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        for r in rows:
            r["created_at_str"] = _format_dt(r.get("created_at"))
            r["student_name"] = r.get("student_name") or "Student"
            r["weak_skills"] = _parse_json_safe(r.get("weak_skills_json"), [])
            r["focus_list"] = [s.strip() for s in (r.get("focus_skills") or "").split(",") if s.strip()]
        return rows, None
    except Exception as e:
        return [], f"Database error: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def get_all_students_summary() -> tuple[list, Optional[str]]:
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT s.id, s.full_name, s.email, s.contact_number, s.role, s.created_at,
                   COUNT(DISTINCT p.id) AS total_predictions,
                   (SELECT p2.target_role FROM prediction_history p2
                    WHERE p2.student_id = s.id ORDER BY p2.id DESC LIMIT 1) AS latest_role,
                   (SELECT p2.prediction FROM prediction_history p2
                    WHERE p2.student_id = s.id ORDER BY p2.id DESC LIMIT 1) AS latest_prediction,
                   (SELECT p2.probability FROM prediction_history p2
                    WHERE p2.student_id = s.id ORDER BY p2.id DESC LIMIT 1) AS latest_probability,
                   (SELECT p2.role_readiness_pct FROM prediction_history p2
                    WHERE p2.student_id = s.id ORDER BY p2.id DESC LIMIT 1) AS latest_readiness,
                   (SELECT p2.cgpa FROM prediction_history p2
                    WHERE p2.student_id = s.id ORDER BY p2.id DESC LIMIT 1) AS latest_cgpa,
                   (SELECT COUNT(*) FROM quiz_attempts q WHERE q.student_id = s.id) AS total_quizzes,
                   (SELECT ROUND(AVG(q.accuracy_pct), 1) FROM quiz_attempts q WHERE q.student_id = s.id) AS avg_quiz_accuracy
            FROM students s
            LEFT JOIN prediction_history p ON p.student_id = s.id
            WHERE s.role = 'student'
            GROUP BY s.id, s.full_name, s.email, s.contact_number, s.role, s.created_at
            ORDER BY s.id DESC
            """
        )
        rows = cursor.fetchall()
        for r in rows:
            r["joined_str"] = _format_dt(r.get("created_at"))
            r["avg_quiz_accuracy"] = float(r["avg_quiz_accuracy"]) if r.get("avg_quiz_accuracy") is not None else None
        return rows, None
    except Exception as e:
        return [], f"Database error: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def compute_kpi_stats(rows: list, quiz_rows: list) -> dict:
    total = len(rows)
    placed_count = sum(1 for r in rows if r["prediction"] == "Placed")
    not_placed_count = total - placed_count
    placement_rate = round((placed_count / total) * 100, 1) if total else 0.0
    avg_readiness = round(sum(float(r["role_readiness_pct"]) for r in rows) / total, 1) if total else 0.0
    avg_probability = round(sum(float(r["probability"]) for r in rows) / total, 1) if total else 0.0

    quiz_count = len(quiz_rows)
    avg_quiz = round(sum(float(q["accuracy_pct"]) for q in quiz_rows) / quiz_count, 1) if quiz_count else 0.0

    role_counts = Counter(r["target_role"] for r in rows)
    return {
        "total": total,
        "placed_count": placed_count,
        "not_placed_count": not_placed_count,
        "placement_rate": placement_rate,
        "avg_readiness": avg_readiness,
        "avg_probability": avg_probability,
        "quiz_count": quiz_count,
        "avg_quiz": avg_quiz,
        "role_chart": {
            "labels": list(role_counts.keys()),
            "counts": list(role_counts.values()),
        },
    }


# ---------------------------------------------------------------------------
# Entry & Auth Routes (Login + Signup in the front!)
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    user = current_user()
    if user:
        return _redirect_for_role(user)
    return render_template("auth.html", auth_tab="login")


@app.route("/dashboard")
@login_required
def dashboard():
    return _redirect_for_role(current_user())


@app.route("/login", methods=["GET", "POST"])
def login():
    user = current_user()
    if user and request.method == "GET":
        return _redirect_for_role(user)

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, full_name, email, password_hash, role FROM students WHERE email = %s",
                (email,),
            )
            account = cursor.fetchone()
            if account and check_password_hash(account["password_hash"], password):
                role = account.get("role") or "student"
                session["user"] = {
                    "id": account["id"],
                    "full_name": account["full_name"],
                    "email": account["email"],
                    "role": role,
                }
                session.pop("active_quiz", None)
                if role == "admin":
                    flash(f"Welcome back, {account['full_name']}! Full cohort visibility unlocked.", "success")
                else:
                    flash(f"Welcome back, {account['full_name']}! Ready to boost your placement score?", "success")
                return _redirect_for_role(session["user"])

            flash("Invalid email or password. Please double-check your credentials.", "danger")
            return render_template("auth.html", auth_tab="login", login_email=email)
        except Exception as e:
            flash(f"Login failed: {e}", "danger")
            return render_template("auth.html", auth_tab="login", login_email=email)
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template("auth.html", auth_tab="login")


@app.route("/register", methods=["GET", "POST"])
def register():
    user = current_user()
    if user and request.method == "GET":
        return _redirect_for_role(user)

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        contact_number = request.form.get("contact_number", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        digits_only = re.sub(r"\D", "", contact_number)
        if not full_name or not email or len(password) < 6:
            flash("Please enter your full name, a valid email, and a password of at least 6 characters.", "danger")
            return render_template(
                "auth.html",
                auth_tab="signup",
                full_name=full_name,
                signup_email=email,
                contact_number=contact_number,
            )
        if not (10 <= len(digits_only) <= 15):
            flash("Please enter a valid contact number (10 to 15 digits).", "danger")
            return render_template(
                "auth.html",
                auth_tab="signup",
                full_name=full_name,
                signup_email=email,
                contact_number=contact_number,
            )
        if password != confirm:
            flash("Passwords do not match.", "danger")
            return render_template(
                "auth.html",
                auth_tab="signup",
                full_name=full_name,
                signup_email=email,
                contact_number=contact_number,
            )

        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id FROM students WHERE email = %s", (email,))
            if cursor.fetchone():
                flash("An account with this email already exists. Please sign in.", "warning")
                return render_template("auth.html", auth_tab="login", login_email=email)

            pw_hash = generate_password_hash(password)
            # Public signups are strictly assigned 'student' role
            cursor.execute(
                "INSERT INTO students (full_name, email, contact_number, password_hash, role) VALUES (%s, %s, %s, %s, 'student')",
                (full_name, email, contact_number, pw_hash),
            )
            conn.commit()
            session["user"] = {
                "id": cursor.lastrowid,
                "full_name": full_name,
                "email": email,
                "contact_number": contact_number,
                "role": "student",
            }
            session.pop("active_quiz", None)
            flash(f"Welcome, {full_name}! Run your first analysis to unlock a personalized MCQ quiz.", "success")
            return redirect(url_for("student_dashboard"))
        except Exception as e:
            flash(f"Registration failed: {e}", "danger")
            return render_template(
                "auth.html",
                auth_tab="signup",
                full_name=full_name,
                signup_email=email,
                contact_number=contact_number,
            )
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template("auth.html", auth_tab="signup")


@app.route("/logout", methods=["POST", "GET"])
def logout():
    session.pop("user", None)
    session.pop("active_quiz", None)
    flash("You have been securely logged out.", "info")
    return redirect(url_for("home"))


# ---------------------------------------------------------------------------
# Admin Command Center (ALL students visible)
# ---------------------------------------------------------------------------
@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    rows, db_error = get_history_records(student_id=None)
    quiz_rows, q_err = get_quiz_attempts(student_id=None, limit=30)
    students_list, s_err = get_all_students_summary()
    stats = compute_kpi_stats(rows, quiz_rows)

    return render_template(
        "admin_dashboard.html",
        active_page="admin_dashboard",
        stats=stats,
        students_list=students_list,
        total_students=len(students_list),
        recent=rows[:8],
        recent_quizzes=quiz_rows[:8],
        db_message=db_error or q_err or s_err,
    )


@app.route("/admin/students/<int:student_id>")
@admin_required
def admin_student_detail(student_id: int):
    conn = None
    cursor = None
    student = None
    db_err = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, full_name, email, contact_number, role, created_at FROM students WHERE id = %s",
            (student_id,),
        )
        student = cursor.fetchone()
        if student:
            student["joined_str"] = _format_dt(student.get("created_at"))
    except Exception as e:
        db_err = f"Database error: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    if not student:
        flash("Student account not found.", "warning")
        return redirect(url_for("admin_dashboard"))

    rows, r_err = get_history_records(student_id=student_id, include_all_cols=True)
    quiz_rows, q_err = get_quiz_attempts(student_id=student_id, limit=50)
    stats = compute_kpi_stats(rows, quiz_rows)

    return render_template(
        "admin_student_detail.html",
        active_page="admin_dashboard",
        student=student,
        stats=stats,
        latest=rows[0] if rows else None,
        predictions=rows,
        quizzes=quiz_rows,
        db_message=db_err or r_err or q_err,
    )


# ---------------------------------------------------------------------------
# Student Personal Dashboard (OWN data only)
# ---------------------------------------------------------------------------
@app.route("/student/dashboard")
@login_required
def student_dashboard():
    user = current_user()
    if user.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    rows, db_error = get_history_records(student_id=user["id"])
    quiz_rows, q_err = get_quiz_attempts(student_id=user["id"], limit=20)
    stats = compute_kpi_stats(rows, quiz_rows)
    latest = rows[0] if rows else None

    # Trend chart data (oldest -> newest, up to 8 points)
    trend_slice = list(reversed(rows[:8]))
    trend_chart = {
        "labels": [f"#{r['id']} ({r['target_role'][:10]})" for r in trend_slice],
        "probability": [float(r["probability"]) for r in trend_slice],
        "readiness": [float(r["role_readiness_pct"]) for r in trend_slice],
    }

    return render_template(
        "student_dashboard.html",
        active_page="student_dashboard",
        stats=stats,
        latest=latest,
        recent=rows[:6],
        recent_quizzes=quiz_rows[:6],
        trend_chart=trend_chart,
        db_message=db_error or q_err,
    )


# ---------------------------------------------------------------------------
# Analyzer (Predictions & Skill Gap)
# ---------------------------------------------------------------------------
@app.route("/students", methods=["GET", "POST"])
@login_required
def students():
    user = current_user()
    result = None
    saved_prediction_id = None

    preset_key = request.args.get("preset", "average")
    selected_preset = PRESETS.get(preset_key, PRESETS["average"])
    form_values = dict(selected_preset["form"])
    skill_levels = {s: selected_preset["skills"].get(s, 0) for s in FORM_SKILLS}

    requested_role = request.args.get("role", "").strip()
    if requested_role in JOB_ROLES and request.method == "GET":
        form_values["target_role"] = requested_role

    if request.method == "POST":
        form_values["cgpa"] = _safe_float(request.form.get("cgpa"), 7.8, 0.0, 10.0)
        form_values["aptitude_score"] = _safe_float(request.form.get("aptitude_score"), 75.0, 0.0, 100.0)
        form_values["communication_score"] = _safe_float(request.form.get("communication_score"), 80.0, 0.0, 100.0)
        form_values["coding_score"] = _safe_float(request.form.get("coding_score"), 72.0, 0.0, 100.0)
        form_values["projects"] = _safe_int(request.form.get("projects"), 2, 0, 20)
        form_values["internships"] = _safe_int(request.form.get("internships"), 1, 0, 10)
        form_values["certifications"] = _safe_int(request.form.get("certifications"), 3, 0, 20)
        form_values["backlogs"] = _safe_int(request.form.get("backlogs"), 0, 0, 20)

        target_role = request.form.get("target_role", "Data Analyst")
        if target_role not in JOB_ROLES:
            target_role = "Data Analyst"
        form_values["target_role"] = target_role

        for skill in FORM_SKILLS:
            skill_levels[skill] = _safe_int(request.form.get(f"skill_{skill}"), 0, 0, 5)

        placement_res = predict_placement(form_values)
        gap_res = analyze_skill_gap(skill_levels, form_values["target_role"])
        role_matches = compare_all_roles(skill_levels)
        insights = build_profile_insights(form_values)
        saved_ok, saved_prediction_id, db_msg = save_prediction_to_db(
            user["id"], form_values, skill_levels, placement_res, gap_res
        )

        flash(db_msg, "success" if saved_ok else "warning")
        result = {
            "prediction_id": saved_prediction_id,
            "placement": placement_res,
            "skill_gap": gap_res,
            "role_matches": role_matches,
            "insights": insights,
        }

    role_skill_map = {role: list(data["required_skills"].keys()) for role, data in JOB_ROLES.items()}

    return render_template(
        "students.html",
        active_page="students",
        roles=list(JOB_ROLES.keys()),
        skills=FORM_SKILLS,
        role_skill_map=role_skill_map,
        form_values=form_values,
        skill_levels=skill_levels,
        result=result,
        preset_key=preset_key,
    )


# ---------------------------------------------------------------------------
# Adaptive MCQ Quiz Studio
# ---------------------------------------------------------------------------
@app.route("/quiz")
@login_required
def quiz_hub():
    user = current_user()
    latest = get_latest_prediction_for_student(user["id"])
    attempts, db_err = get_quiz_attempts(
        student_id=None if is_admin() else user["id"],
        limit=20,
    )

    # Preview recommended focus skills based on latest prediction
    recommended_skills = []
    if latest:
        for g in (latest.get("skill_gaps") or [])[:4]:
            if g.get("skill"):
                recommended_skills.append(g["skill"])
        if float(latest.get("aptitude_score") or 100) < 70 and "Aptitude" not in recommended_skills:
            recommended_skills.append("Aptitude")
        if float(latest.get("communication_score") or 100) < 70 and "Communication" not in recommended_skills:
            recommended_skills.append("Communication")
        if not recommended_skills and latest.get("target_role") in JOB_ROLES:
            recommended_skills = list(JOB_ROLES[latest["target_role"]]["required_skills"].keys())[:4]

    return render_template(
        "quiz_hub.html",
        active_page="quiz",
        latest=latest,
        recommended_skills=recommended_skills,
        quiz_skills=QUIZ_SKILLS,
        roles=list(JOB_ROLES.keys()),
        attempts=attempts,
        db_message=db_err,
    )


@app.route("/quiz/start", methods=["GET", "POST"])
@login_required
def quiz_start():
    user = current_user()
    mode = request.values.get("mode", "adaptive").strip().lower()
    skill = request.values.get("skill", "").strip()
    role = request.values.get("role", "").strip()
    count = _safe_int(request.values.get("count", 10), 10, 5, 15)

    latest = get_latest_prediction_for_student(user["id"])
    quiz_plan = build_adaptive_quiz(
        latest_prediction=latest if mode != "role" else None,
        requested_skill=skill if mode == "skill" and skill else None,
        requested_role=role if mode == "role" and role else None,
        num_questions=count,
    )

    session["active_quiz"] = {
        "user_id": user["id"],
        "prediction_id": latest["id"] if latest and quiz_plan["quiz_mode"] == "adaptive" else None,
        "quiz_mode": quiz_plan["quiz_mode"],
        "target_role": quiz_plan["target_role"],
        "focus_skills": quiz_plan["focus_skills"],
        "reason": quiz_plan["reason"],
        "question_ids": quiz_plan["question_ids"],
    }

    # IMPORTANT: include_answers=False so answers never leak to the browser
    questions = hydrate_questions(quiz_plan["question_ids"], include_answers=False)

    return render_template(
        "quiz_take.html",
        active_page="quiz",
        quiz_meta=session["active_quiz"],
        questions=questions,
        total_questions=len(questions),
    )


@app.route("/quiz/submit", methods=["POST"])
@login_required
def quiz_submit():
    user = current_user()
    active = session.get("active_quiz")
    if not active or active.get("user_id") != user["id"] or not active.get("question_ids"):
        flash("No active quiz session found. Start a new quiz to test your skills.", "warning")
        return redirect(url_for("quiz_hub"))

    submitted_answers = {}
    for qid in active["question_ids"]:
        raw = request.form.get(f"q_{qid}")
        if raw is not None and raw.strip() != "":
            try:
                val = int(raw)
                submitted_answers[qid] = val if 0 <= val <= 3 else None
            except ValueError:
                submitted_answers[qid] = None
        else:
            submitted_answers[qid] = None

    graded = grade_quiz(active["question_ids"], submitted_answers)

    conn = None
    cursor = None
    attempt_id = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO quiz_attempts (
                student_id, prediction_id, target_role, quiz_mode, focus_skills,
                score, total_questions, accuracy_pct, weak_skills_json, details_json
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user["id"],
                active.get("prediction_id"),
                active.get("target_role", "General"),
                active.get("quiz_mode", "adaptive"),
                ", ".join(active.get("focus_skills", [])),
                graded["score"],
                graded["total_questions"],
                graded["accuracy_pct"],
                json.dumps(graded["weak_skills"]),
                json.dumps(graded),
            ),
        )
        conn.commit()
        attempt_id = cursor.lastrowid
    except Exception as e:
        flash(f"Quiz graded, but could not save to database: {e}", "warning")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    session.pop("active_quiz", None)

    if attempt_id:
        return redirect(url_for("quiz_result", attempt_id=attempt_id))

    # Fallback direct render if DB write failed
    return render_template(
        "quiz_result.html",
        active_page="quiz",
        attempt={
            "id": 0,
            "target_role": active.get("target_role", "General"),
            "quiz_mode": active.get("quiz_mode", "adaptive"),
            "focus_skills": ", ".join(active.get("focus_skills", [])),
            "created_at_str": "Just now",
            "student_name": user["full_name"],
        },
        graded=graded,
    )


@app.route("/quiz/result/<int:attempt_id>")
@login_required
def quiz_result(attempt_id: int):
    user = current_user()
    conn = None
    cursor = None
    attempt = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT q.*, s.full_name AS student_name, s.email AS student_email
            FROM quiz_attempts q
            LEFT JOIN students s ON q.student_id = s.id
            WHERE q.id = %s
            """,
            (attempt_id,),
        )
        attempt = cursor.fetchone()
    except Exception as e:
        flash(f"Could not load quiz result: {e}", "danger")
        return redirect(url_for("quiz_hub"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    if not attempt:
        flash("Quiz attempt not found.", "warning")
        return redirect(url_for("quiz_hub"))

    # Strict access control: only owner or main admin can view
    if not is_admin() and attempt["student_id"] != user["id"]:
        flash("You can only view your own quiz results.", "danger")
        return redirect(url_for("quiz_hub"))

    attempt["created_at_str"] = _format_dt(attempt.get("created_at"))
    graded = _parse_json_safe(attempt.get("details_json"), {})
    if not graded:
        flash("Detailed quiz breakdown is unavailable for this record.", "warning")
        return redirect(url_for("quiz_hub"))

    return render_template(
        "quiz_result.html",
        active_page="quiz",
        attempt=attempt,
        graded=graded,
    )


# ---------------------------------------------------------------------------
# Roles, History, Export & Model Benchmarks
# ---------------------------------------------------------------------------
@app.route("/roles")
@login_required
def roles_page():
    return render_template(
        "roles.html",
        active_page="roles",
        job_roles=JOB_ROLES,
    )


@app.route("/history")
@login_required
def history_page():
    user = current_user()
    role_filter = request.args.get("role", "").strip()
    prediction_filter = request.args.get("prediction", "").strip()
    min_cgpa_raw = request.args.get("min_cgpa", "").strip()
    max_cgpa_raw = request.args.get("max_cgpa", "").strip()
    student_filter_raw = request.args.get("student_id", "").strip()

    min_cgpa = _safe_float(min_cgpa_raw, None, 0.0, 10.0) if min_cgpa_raw else None
    max_cgpa = _safe_float(max_cgpa_raw, None, 0.0, 10.0) if max_cgpa_raw else None

    if is_admin():
        scoped_student_id = _safe_int(student_filter_raw, 0, 1, 999999) if student_filter_raw else None
        students_list, _ = get_all_students_summary()
    else:
        scoped_student_id = user["id"]
        students_list = []

    has_filters = bool(
        role_filter or prediction_filter or min_cgpa_raw or max_cgpa_raw or (is_admin() and student_filter_raw)
    )

    rows, db_error = get_history_records(
        student_id=scoped_student_id,
        role_filter=role_filter or None,
        prediction_filter=prediction_filter or None,
        min_cgpa=min_cgpa,
        max_cgpa=max_cgpa,
    )
    return render_template(
        "history.html",
        active_page="history",
        history=rows,
        selected_role=role_filter,
        selected_prediction=prediction_filter,
        selected_student_id=student_filter_raw if is_admin() else "",
        students_list=students_list,
        min_cgpa=min_cgpa_raw,
        max_cgpa=max_cgpa_raw,
        has_filters=has_filters,
        roles=list(JOB_ROLES.keys()),
        db_message=db_error,
    )


@app.route("/history/delete/<int:record_id>", methods=["POST"])
@login_required
def delete_history_record(record_id: int):
    user = current_user()
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        if is_admin():
            cursor.execute("DELETE FROM prediction_history WHERE id = %s", (record_id,))
        else:
            cursor.execute(
                "DELETE FROM prediction_history WHERE id = %s AND student_id = %s",
                (record_id, user["id"]),
            )
        conn.commit()
        if cursor.rowcount > 0:
            flash(f"Deleted prediction record #{record_id}.", "success")
        else:
            flash(f"Record #{record_id} was not found or you don't have permission to delete it.", "warning")
    except Exception as e:
        flash(f"Could not delete record #{record_id}: {e}", "danger")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return redirect(url_for("history_page"))


@app.route("/export-history")
@login_required
def export_history():
    user = current_user()
    role_filter = request.args.get("role", "").strip()
    prediction_filter = request.args.get("prediction", "").strip()
    min_cgpa_raw = request.args.get("min_cgpa", "").strip()
    max_cgpa_raw = request.args.get("max_cgpa", "").strip()
    student_filter_raw = request.args.get("student_id", "").strip()

    min_cgpa = _safe_float(min_cgpa_raw, None, 0.0, 10.0) if min_cgpa_raw else None
    max_cgpa = _safe_float(max_cgpa_raw, None, 0.0, 10.0) if max_cgpa_raw else None

    if is_admin():
        scoped_student_id = _safe_int(student_filter_raw, 0, 1, 999999) if student_filter_raw else None
    else:
        scoped_student_id = user["id"]

    rows, db_error = get_history_records(
        student_id=scoped_student_id,
        role_filter=role_filter or None,
        prediction_filter=prediction_filter or None,
        min_cgpa=min_cgpa,
        max_cgpa=max_cgpa,
        include_all_cols=True,
    )
    if db_error:
        return f"Could not export history: {db_error}", 500

    header = [
        "id", "student_name", "student_email", "student_contact", "cgpa", "aptitude_score",
        "communication_score", "coding_score", "projects", "internships",
        "certifications", "backlogs", "target_role", "role_readiness_pct",
        "prediction", "probability", "created_at",
    ]

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(header)
    for r in rows:
        writer.writerow([
            r.get("created_at_str", "") if col == "created_at" else r.get(col, "")
            for col in header
        ])

    filename = "all_students_predictions.csv" if is_admin() else "my_prediction_history.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.route("/models")
@admin_required
def models_page():
    metadata = load_model_metadata()
    importances = metadata.get("feature_importances") or get_feature_importances()
    return render_template(
        "models.html",
        active_page="models",
        metadata=metadata,
        benchmarks=metadata.get("benchmarks", []),
        importances=importances,
    )


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    payload = request.get_json(silent=True) or {}
    target_role = payload.get("target_role", "Data Analyst")
    if target_role not in JOB_ROLES:
        return jsonify({"error": f"Unsupported target_role. Choose from {list(JOB_ROLES.keys())}"}), 400

    student_input = {
        "cgpa": _safe_float(payload.get("cgpa"), 7.5, 0.0, 10.0),
        "aptitude_score": _safe_float(payload.get("aptitude_score"), 70.0, 0.0, 100.0),
        "communication_score": _safe_float(payload.get("communication_score"), 70.0, 0.0, 100.0),
        "coding_score": _safe_float(payload.get("coding_score"), 70.0, 0.0, 100.0),
        "projects": _safe_int(payload.get("projects"), 2, 0, 20),
        "internships": _safe_int(payload.get("internships"), 0, 0, 10),
        "certifications": _safe_int(payload.get("certifications"), 1, 0, 20),
        "backlogs": _safe_int(payload.get("backlogs"), 0, 0, 20),
        "target_role": target_role,
    }
    raw_skills = payload.get("skills") or {}
    skill_levels = {s: _safe_int(raw_skills.get(s, 0), 0, 0, 5) for s in FORM_SKILLS}

    placement_res = predict_placement(student_input)
    gap_res = analyze_skill_gap(skill_levels, target_role)
    role_matches = compare_all_roles(skill_levels)
    insights = build_profile_insights(student_input)

    return jsonify({
        "placement": placement_res,
        "skill_gap": gap_res,
        "role_matches": role_matches,
        "insights": insights,
    })


if __name__ == "__main__":
    app.run(debug=True)
