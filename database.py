import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'placement_system.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

def get_db_connection():
    """Establish a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Initialize the SQLite database with tables defined in schema.sql."""
    # Only initialize if the database does not already exist or is empty
    db_exists = os.path.exists(DATABASE_PATH)
    
    conn = get_db_connection()
    if not db_exists or len(conn.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()) == 0:
        print("Initializing database schema...")
        with open(SCHEMA_PATH, 'r') as f:
            conn.executescript(f.read())
        conn.commit()
        
        # Insert a default admin user
        from werkzeug.security import generate_password_hash
        admin_pass = generate_password_hash("admin123")
        try:
            conn.execute(
                "INSERT INTO Users (username, password, role) VALUES (?, ?, ?);",
                ("admin", admin_pass, "admin")
            )
            conn.commit()
            print("Default admin account created: username 'admin', password 'admin123'")
        except sqlite3.IntegrityError:
            pass
    conn.close()

# --- User Queries ---
def create_user(username, password_hash, role='student'):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Users (username, password, role) VALUES (?, ?, ?);",
            (username, password_hash, role)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_user_by_username(username):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM Users WHERE username = ?;", (username,)).fetchone()
    conn.close()
    return user

def get_user_by_id(user_id):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM Users WHERE id = ?;", (user_id,)).fetchone()
    conn.close()
    return user

# --- Student Queries ---
def add_student_record(user_id, name, age, gender, cgpa, attendance, projects, internships, communication, aptitude, technical):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO Students 
        (user_id, name, age, gender, cgpa, attendance, projects, internships, communication, aptitude, technical)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
        (user_id, name, age, gender, cgpa, attendance, projects, internships, communication, aptitude, technical)
    )
    conn.commit()
    student_id = cursor.lastrowid
    conn.close()
    return student_id

# --- Prediction Queries ---
def add_prediction_record(student_id, placed_probability, prediction_result, recommendations):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO Predictions (student_id, placed_probability, prediction_result, recommendations)
        VALUES (?, ?, ?, ?);""",
        (student_id, placed_probability, prediction_result, recommendations)
    )
    conn.commit()
    prediction_id = cursor.lastrowid
    conn.close()
    return prediction_id

def get_prediction_history_by_user_id(user_id):
    conn = get_db_connection()
    history = conn.execute(
        """SELECT s.name, s.cgpa, s.attendance, s.projects, s.internships, 
                  s.communication, s.aptitude, s.technical,
                  p.placed_probability, p.prediction_result, p.recommendations, p.created_at, p.id as prediction_id
           FROM Students s
           JOIN Predictions p ON s.id = p.student_id
           WHERE s.user_id = ?
           ORDER BY p.created_at DESC;""",
        (user_id,)
    ).fetchall()
    conn.close()
    return history

def get_all_records(search_query=None, gender_filter=None, placement_filter=None):
    """Retrieve all student and prediction records for the admin panel with optional search and filters."""
    conn = get_db_connection()
    sql = """SELECT s.id as student_id, s.name, s.age, s.gender, s.cgpa, s.attendance, 
                    s.projects, s.internships, s.communication, s.aptitude, s.technical,
                    p.placed_probability, p.prediction_result, p.recommendations, p.created_at
             FROM Students s
             LEFT JOIN Predictions p ON s.id = p.student_id
             WHERE 1=1"""
    params = []
    
    if search_query:
        sql += " AND s.name LIKE ?"
        params.append(f"%{search_query}%")
        
    if gender_filter:
        sql += " AND s.gender = ?"
        params.append(gender_filter)
        
    if placement_filter is not None and placement_filter != '':
        sql += " AND p.prediction_result = ?"
        params.append(int(placement_filter))
        
    sql += " ORDER BY s.created_at DESC"
    
    records = conn.execute(sql, params).fetchall()
    conn.close()
    return records

def delete_student_record(student_id):
    """Deletes a student record. Foreign keys with ON DELETE CASCADE will delete their predictions too."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Students WHERE id = ?;", (student_id,))
    conn.commit()
    rows_deleted = cursor.rowcount
    conn.close()
    return rows_deleted > 0

# --- Analytics Summary Queries ---
def get_analytics_metrics():
    """Retrieve statistical summaries for analytics charts and indicators."""
    conn = get_db_connection()
    
    # Simple totals
    total_records = conn.execute("SELECT COUNT(*) FROM Students;").fetchone()[0]
    total_predictions = conn.execute("SELECT COUNT(*) FROM Predictions;").fetchone()[0]
    placed_count = conn.execute("SELECT COUNT(*) FROM Predictions WHERE prediction_result = 1;").fetchone()[0]
    unplaced_count = conn.execute("SELECT COUNT(*) FROM Predictions WHERE prediction_result = 0;").fetchone()[0]
    
    # Averages
    averages = conn.execute(
        """SELECT AVG(cgpa) as avg_cgpa, AVG(attendance) as avg_attendance,
                  AVG(projects) as avg_projects, AVG(internships) as avg_internships,
                  AVG(communication) as avg_comm, AVG(aptitude) as avg_apt, AVG(technical) as avg_tech
           FROM Students;"""
    ).fetchone()
    
    # CGPA intervals for distribution chart (e.g. <6, 6-7, 7-8, 8-9, >9)
    cgpa_dist = conn.execute(
        """SELECT 
            SUM(CASE WHEN cgpa < 6.0 THEN 1 ELSE 0 END) as range_under_6,
            SUM(CASE WHEN cgpa >= 6.0 AND cgpa < 7.0 THEN 1 ELSE 0 END) as range_6_7,
            SUM(CASE WHEN cgpa >= 7.0 AND cgpa < 8.0 THEN 1 ELSE 0 END) as range_7_8,
            SUM(CASE WHEN cgpa >= 8.0 AND cgpa < 9.0 THEN 1 ELSE 0 END) as range_8_9,
            SUM(CASE WHEN cgpa >= 9.0 THEN 1 ELSE 0 END) as range_above_9
           FROM Students;"""
    ).fetchone()

    # Skill ranges (Average skills for Placed vs Not Placed)
    skill_comparison = conn.execute(
        """SELECT p.prediction_result,
                  AVG(s.cgpa) as avg_cgpa,
                  AVG(s.communication) as avg_comm,
                  AVG(s.technical) as avg_tech,
                  AVG(s.aptitude) as avg_apt,
                  AVG(s.projects) as avg_proj,
                  AVG(s.internships) as avg_intern
           FROM Students s
           JOIN Predictions p ON s.id = p.student_id
           GROUP BY p.prediction_result;"""
    ).fetchall()
    
    conn.close()
    
    # Map averages
    avg_data = dict(averages) if averages else {}
    cgpa_dist_data = dict(cgpa_dist) if cgpa_dist else {}
    
    comparison_data = {
        'placed': {},
        'unplaced': {}
    }
    for row in skill_comparison:
        res = 'placed' if row['prediction_result'] == 1 else 'unplaced'
        comparison_data[res] = dict(row)
        
    return {
        'total_students': total_records,
        'total_predictions': total_predictions,
        'placed_count': placed_count,
        'unplaced_count': unplaced_count,
        'averages': avg_data,
        'cgpa_distribution': cgpa_dist_data,
        'comparison': comparison_data
    }
