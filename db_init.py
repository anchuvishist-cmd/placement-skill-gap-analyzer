import mysql.connector
from werkzeug.security import generate_password_hash
from config import ADMIN_CONFIG, DB_CONFIG


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def _column_exists(cursor, table_name: str, column_name: str) -> bool:
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s
        """,
        (DB_CONFIG["database"], table_name, column_name),
    )
    return cursor.fetchone()[0] > 0


def init_database() -> tuple[bool, str]:
    """Idempotently migrate schema and ensure one main admin account exists."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 1. Ensure students table exists
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(20) NOT NULL DEFAULT 'student',
                contact_number VARCHAR(20) NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Add role column to existing students table if missing
        if not _column_exists(cursor, "students", "role"):
            cursor.execute(
                "ALTER TABLE students ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'student' AFTER password_hash"
            )
        if not _column_exists(cursor, "students", "contact_number"):
            cursor.execute(
                "ALTER TABLE students ADD COLUMN contact_number VARCHAR(20) NULL AFTER role"
            )

        # 2. Ensure prediction_history table exists
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NULL,
                cgpa FLOAT,
                aptitude_score FLOAT,
                communication_score FLOAT,
                coding_score FLOAT,
                projects INT,
                internships INT,
                certifications INT,
                backlogs INT,
                target_role VARCHAR(100),
                role_readiness_pct FLOAT,
                prediction VARCHAR(50),
                probability FLOAT,
                skill_gaps_json TEXT NULL,
                skills_json TEXT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_pred_student (student_id)
            )
            """
        )

        if not _column_exists(cursor, "prediction_history", "student_id"):
            cursor.execute(
                "ALTER TABLE prediction_history ADD COLUMN student_id INT NULL AFTER id, ADD INDEX idx_pred_student (student_id)"
            )
        if not _column_exists(cursor, "prediction_history", "skill_gaps_json"):
            cursor.execute(
                "ALTER TABLE prediction_history ADD COLUMN skill_gaps_json TEXT NULL AFTER probability"
            )
        if not _column_exists(cursor, "prediction_history", "skills_json"):
            cursor.execute(
                "ALTER TABLE prediction_history ADD COLUMN skills_json TEXT NULL AFTER skill_gaps_json"
            )

        # 3. Ensure quiz_attempts table exists
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                prediction_id INT NULL,
                target_role VARCHAR(100) NOT NULL,
                quiz_mode VARCHAR(40) NOT NULL DEFAULT 'adaptive',
                focus_skills VARCHAR(255) NOT NULL DEFAULT '',
                score INT NOT NULL,
                total_questions INT NOT NULL,
                accuracy_pct FLOAT NOT NULL,
                weak_skills_json TEXT NULL,
                details_json LONGTEXT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_quiz_student (student_id)
            )
            """
        )

        # 4. Seed exactly one main admin account if none exists
        cursor.execute("SELECT id, email FROM students WHERE role = 'admin' LIMIT 1")
        existing_admin = cursor.fetchone()
        if not existing_admin:
            admin_email = ADMIN_CONFIG["email"].strip().lower()
            cursor.execute("SELECT id FROM students WHERE email = %s", (admin_email,))
            by_email = cursor.fetchone()
            pw_hash = generate_password_hash(ADMIN_CONFIG["password"])
            if by_email:
                cursor.execute(
                    "UPDATE students SET role = 'admin', full_name = %s, password_hash = %s WHERE id = %s",
                    (ADMIN_CONFIG["full_name"], pw_hash, by_email[0]),
                )
            else:
                cursor.execute(
                    "INSERT INTO students (full_name, email, password_hash, role) VALUES (%s, %s, %s, 'admin')",
                    (ADMIN_CONFIG["full_name"], admin_email, pw_hash),
                )

        conn.commit()
        return True, "Database initialized successfully."
    except Exception as e:
        return False, f"Database initialization error: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


if __name__ == "__main__":
    ok, msg = init_database()
    print(f"OK={ok}: {msg}")
