"""
TalentSphere Elevate - Database Layer
Handles all SQLite operations: users, profiles, skills, quizzes, career paths,
courses, progress tracking, and admin data.
"""
import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "talentsphere.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',  -- 'user' or 'admin'
            category TEXT,  -- 'High School', 'College', 'Professional'
            created_at TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            interests TEXT,
            recommended_careers TEXT,
            recommended_skills TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS resume_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            score INTEGER,
            missing_skills TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS skill_assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role_target TEXT,
            known_skills TEXT,
            missing_skills TEXT,
            readiness_score INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            task_name TEXT,
            status TEXT DEFAULT 'Pending',  -- Pending / In Progress / Done
            updated_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS career_paths (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            required_skills TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            skill_tag TEXT,
            level TEXT,
            link TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS student_profiles (
            user_id INTEGER PRIMARY KEY,
            category TEXT,
            data_json TEXT,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS personality_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            trait_scores TEXT,
            top_trait TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS aptitude_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category_scores TEXT,
            overall_score INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT,
            raw_text TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS job_listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_type TEXT,      -- 'Internship' or 'Job'
            title TEXT NOT NULL,
            company TEXT,
            location TEXT,
            required_skills TEXT,
            description TEXT,
            link TEXT,
            target_category TEXT    -- 'College' or 'Professional'
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS interview_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role_target TEXT,
            qa_json TEXT,
            overall_feedback TEXT,
            overall_score INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS linkedin_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT,
            target_role TEXT,
            overall_score INTEGER,
            completeness_score INTEGER,
            keyword_score INTEGER,
            sections_json TEXT,
            missing_skills TEXT,
            suggestions_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS network_contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            company TEXT,
            role_title TEXT,
            status TEXT NOT NULL DEFAULT 'Not Contacted',
            notes TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS pro_skill_assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category_scores TEXT,
            overall_score INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS promotion_readiness (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            technical INTEGER,
            leadership INTEGER,
            communication INTEGER,
            team_contribution INTEGER,
            overall_score INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS salary_insights (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            current_salary REAL,
            target_role TEXT,
            market_average REAL,
            expected_salary REAL,
            growth_pct INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS leadership_evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            team_coordination INTEGER,
            mentoring INTEGER,
            decision_making INTEGER,
            project_ownership INTEGER,
            overall_score INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    conn.commit()

    # seed data if empty
    c.execute("SELECT COUNT(*) FROM career_paths")
    if c.fetchone()[0] == 0:
        seed_career_paths(conn)
    c.execute("SELECT COUNT(*) FROM courses")
    if c.fetchone()[0] == 0:
        seed_courses(conn)
    c.execute("SELECT COUNT(*) FROM job_listings")
    if c.fetchone()[0] == 0:
        seed_job_listings(conn)
    c.execute("SELECT COUNT(*) FROM users WHERE email='admin@demo.com'")
    if c.fetchone()[0] == 0:
        seed_demo_accounts(conn)

    conn.close()


def seed_demo_accounts(conn):
    """Seed the four demo accounts (matching the team's reference demo) with
    sample activity so every dashboard looks populated on first run."""
    demo_users = [
        ("Aarav Sharma", "school@demo.com", "demo123", "user", "High School"),
        ("Maya Iyer", "college@demo.com", "demo123", "user", "College"),
        ("Shreya M Rathod", "pro@demo.com", "demo123", "user", "Professional"),
        ("Admin", "admin@demo.com", "demo123", "admin", None),
    ]
    now = datetime.now().isoformat()
    for name, email, pw, role, category in demo_users:
        conn.execute(
            "INSERT INTO users (name, email, password_hash, role, category, created_at) VALUES (?,?,?,?,?,?)",
            (name, email, hash_password(pw), role, category, now),
        )
    conn.commit()

    school_id = conn.execute("SELECT id FROM users WHERE email='school@demo.com'").fetchone()["id"]
    college_id = conn.execute("SELECT id FROM users WHERE email='college@demo.com'").fetchone()["id"]
    pro_id = conn.execute("SELECT id FROM users WHERE email='pro@demo.com'").fetchone()["id"]

    conn.execute(
        "INSERT INTO quiz_results (user_id, interests, recommended_careers, recommended_skills, created_at) VALUES (?,?,?,?,?)",
        (school_id, "Mathematics,Computers", "AI Engineer,Data Scientist,Software Developer",
         "Python,Communication Skills,Logical Thinking,Data Structures,Mathematics", now),
    )
    for t, s in [("Coding: Variables & Printing", "Done"), ("Coding: If / Else Logic", "In Progress"),
                 ("STEM Practice", "Done"), ("Communication: 30-Second Introduction", "Done")]:
        conn.execute("INSERT INTO progress (user_id, task_name, status, updated_at) VALUES (?,?,?,?)", (school_id, t, s, now))

    conn.execute(
        "INSERT INTO resume_scores (user_id, score, missing_skills, created_at) VALUES (?,?,?,?)",
        (college_id, 78, "SQL,Git,APIs,Object-Oriented Programming", now),
    )
    conn.execute(
        "INSERT INTO skill_assessments (user_id, role_target, known_skills, missing_skills, readiness_score, created_at) VALUES (?,?,?,?,?,?)",
        (college_id, "Software Developer (Entry Level)", "Python,Data Structures", "SQL,Git,APIs,Object-Oriented Programming", 70, now),
    )
    for t, s in [("Coding Practice", "In Progress"), ("Resume Builder", "Done"), ("Mock Interviews", "Pending")]:
        conn.execute("INSERT INTO progress (user_id, task_name, status, updated_at) VALUES (?,?,?,?)", (college_id, t, s, now))

    import json
    conn.execute(
        "INSERT INTO student_profiles (user_id, category, data_json, updated_at) VALUES (?,?,?,?)",
        (pro_id, "Professional", json.dumps({
            "current_role": "Software Development Engineer (Aspiring)",
            "experience_years": 0,
            "career_goal": "Software Development Engineer / Full Stack Developer / Generative AI Engineer",
            "skills_known": "Python, Java, C, HTML, CSS, React, AWS, GCP, MongoDB, MySQL, DevOps",
            "certifications": "",
        }), now),
    )
    conn.execute(
        "INSERT INTO skill_assessments (user_id, role_target, known_skills, missing_skills, readiness_score, created_at) VALUES (?,?,?,?,?,?)",
        (pro_id, "Cloud / DevOps Engineer", "Linux,System Design", "Docker,Kubernetes,AWS", 82, now),
    )
    for t, s in [("Docker and AWS basics", "In Progress"), ("Kubernetes", "Pending"), ("System Design", "Done")]:
        conn.execute("INSERT INTO progress (user_id, task_name, status, updated_at) VALUES (?,?,?,?)", (pro_id, t, s, now))

    conn.execute("INSERT INTO notifications (message, created_at) VALUES (?,?)",
                 ("Welcome to TalentSphere Elevate! Explore your personalized dashboard and complete today's recommended task.", now))
    conn.commit()


def seed_career_paths(conn):
    paths = [
        ("AI Engineer", "Builds intelligent systems and ML models.",
         "Python,Machine Learning,Mathematics,Logical Thinking,Data Structures"),
        ("Data Scientist", "Analyzes data to extract insights.",
         "Python,Statistics,SQL,Machine Learning,Data Visualization"),
        ("Software Developer", "Builds applications and software systems.",
         "Python,Java,Data Structures,Object-Oriented Programming,Git"),
        ("Web Developer", "Builds websites and web applications.",
         "HTML,CSS,JavaScript,React,Backend Development"),
        ("Cybersecurity Analyst", "Protects systems from security threats.",
         "Networking,Linux,Security Fundamentals,Python,Cryptography"),
        ("Cloud Engineer", "Designs and manages cloud infrastructure.",
         "AWS,Docker,Kubernetes,Linux,Networking"),
        ("Business Analyst", "Bridges business needs and technical solutions.",
         "Excel,SQL,Communication Skills,Data Analysis,Problem Solving"),
    ]
    conn.executemany(
        "INSERT INTO career_paths (title, description, required_skills) VALUES (?,?,?)",
        paths,
    )
    conn.commit()


def seed_courses(conn):
    courses = [
        ("Python for Everybody", "Python", "Beginner", "https://www.coursera.org/specializations/python"),
        ("SQL Fundamentals", "SQL", "Beginner", "https://www.khanacademy.org/computing/computer-programming/sql"),
        ("Git & GitHub Basics", "Git", "Beginner", "https://docs.github.com/en/get-started"),
        ("REST APIs Crash Course", "APIs", "Intermediate", "https://developer.mozilla.org/en-US/docs/Web/API"),
        ("Object-Oriented Programming", "Object-Oriented Programming", "Intermediate", "https://realpython.com/python3-object-oriented-programming/"),
        ("Docker for Beginners", "Docker", "Beginner", "https://docs.docker.com/get-started/"),
        ("Kubernetes Basics", "Kubernetes", "Intermediate", "https://kubernetes.io/docs/tutorials/"),
        ("AWS Cloud Practitioner", "AWS", "Beginner", "https://aws.amazon.com/certification/certified-cloud-practitioner/"),
        ("System Design Primer", "System Design", "Advanced", "https://github.com/donnemartin/system-design-primer"),
        ("Generative AI Basics", "Generative AI", "Intermediate", "https://www.deeplearning.ai/short-courses/"),
        ("Logical Reasoning Practice", "Logical Thinking", "Beginner", "https://www.indiabix.com/logical-reasoning/"),
        ("Communication Skills 101", "Communication Skills", "Beginner", "https://www.coursera.org/learn/wharton-communication-skills"),
    ]
    conn.executemany(
        "INSERT INTO courses (title, skill_tag, level, link) VALUES (?,?,?,?)",
        courses,
    )
    conn.commit()


def seed_job_listings(conn):
    listings = [
        ("Internship", "Python Development Intern", "Infosys", "Bengaluru (Remote-friendly)",
         "Python,Git,SQL", "6-month internship building internal tools and APIs.",
         "https://www.infosys.com/careers.html", "College"),
        ("Internship", "Frontend Intern", "Zoho", "Chennai",
         "HTML,CSS,JavaScript,React", "Work on customer-facing React dashboards with a senior mentor.",
         "https://www.zoho.com/careers/", "College"),
        ("Internship", "Data Analyst Intern", "TCS", "Hyderabad (Remote-friendly)",
         "SQL,Excel,Python,Data Visualization", "Support analytics team with reporting and dashboards.",
         "https://www.tcs.com/careers", "College"),
        ("Job", "Software Developer (Entry Level)", "Infosys", "Bengaluru",
         "Python,Data Structures,Object-Oriented Programming,Git,SQL,APIs",
         "Build and maintain backend services for enterprise clients.",
         "https://www.infosys.com/careers.html", "College"),
        ("Job", "Full Stack Developer", "Wipro", "Pune",
         "HTML,CSS,JavaScript,React,Backend Development,Git,APIs",
         "Develop and ship features across the stack for internal products.",
         "https://careers.wipro.com/", "College"),
        ("Job", "Data Analyst", "Cognizant", "Chennai",
         "SQL,Excel,Python,Data Visualization,Statistics",
         "Turn raw business data into actionable dashboards and reports.",
         "https://careers.cognizant.com/", "College"),
        ("Job", "Senior Backend Engineer", "Infosys", "Bengaluru",
         "Python,System Design,Docker,AWS,SQL",
         "Own backend architecture for core platform services.",
         "https://www.infosys.com/careers.html", "Professional"),
        ("Job", "Cloud / DevOps Engineer", "TCS", "Pune",
         "Docker,Kubernetes,AWS,Linux,System Design",
         "Manage cloud infrastructure and CI/CD pipelines for client platforms.",
         "https://www.tcs.com/careers", "Professional"),
        ("Job", "Engineering Lead", "Zoho", "Chennai",
         "System Design,Python,Communication Skills,Roadmapping",
         "Lead a small backend team and own delivery for a product area.",
         "https://www.zoho.com/careers/", "Professional"),
        ("Job", "AI/ML Engineer", "Wipro", "Bengaluru",
         "Python,Machine Learning,Mathematics,Data Structures,Generative AI",
         "Build and deploy ML models for internal automation products.",
         "https://careers.wipro.com/", "Professional"),
    ]
    conn.executemany(
        "INSERT INTO job_listings (listing_type, title, company, location, required_skills, "
        "description, link, target_category) VALUES (?,?,?,?,?,?,?,?)",
        listings,
    )
    conn.commit()


def create_user(name, email, password, role="user", category=None):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (name, email, password_hash, role, category, created_at) VALUES (?,?,?,?,?,?)",
            (name, email, hash_password(password), role, category, datetime.now().isoformat()),
        )
        conn.commit()
        return True, "Account created successfully."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."
    finally:
        conn.close()


def authenticate_user(email, password):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE email=? AND password_hash=?",
        (email, hash_password(password)),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def update_user_category(user_id, category):
    conn = get_connection()
    conn.execute("UPDATE users SET category=? WHERE id=?", (category, user_id))
    conn.commit()
    conn.close()


def save_quiz_result(user_id, interests, careers, skills):
    conn = get_connection()
    conn.execute(
        "INSERT INTO quiz_results (user_id, interests, recommended_careers, recommended_skills, created_at) VALUES (?,?,?,?,?)",
        (user_id, ",".join(interests), ",".join(careers), ",".join(skills), datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def save_resume_score(user_id, score, missing_skills):
    conn = get_connection()
    conn.execute(
        "INSERT INTO resume_scores (user_id, score, missing_skills, created_at) VALUES (?,?,?,?)",
        (user_id, score, ",".join(missing_skills), datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def save_skill_assessment(user_id, role_target, known_skills, missing_skills, readiness_score):
    conn = get_connection()
    conn.execute(
        "INSERT INTO skill_assessments (user_id, role_target, known_skills, missing_skills, readiness_score, created_at) VALUES (?,?,?,?,?,?)",
        (user_id, role_target, ",".join(known_skills), ",".join(missing_skills), readiness_score, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def add_or_update_task(user_id, task_name, status):
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM progress WHERE user_id=? AND task_name=?", (user_id, task_name)
    ).fetchone()
    if existing:
        conn.execute(
            "UPDATE progress SET status=?, updated_at=? WHERE id=?",
            (status, datetime.now().isoformat(), existing["id"]),
        )
    else:
        conn.execute(
            "INSERT INTO progress (user_id, task_name, status, updated_at) VALUES (?,?,?,?)",
            (user_id, task_name, status, datetime.now().isoformat()),
        )
    conn.commit()
    conn.close()


def get_progress(user_id):
    conn = get_connection()
    rows = conn.execute("SELECT * FROM progress WHERE user_id=? ORDER BY updated_at DESC", (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_users():
    conn = get_connection()
    rows = conn.execute("SELECT id, name, email, role, category, created_at FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_user(user_id):
    """Remove a non-admin user and their activity rows."""
    conn = get_connection()
    row = conn.execute("SELECT role FROM users WHERE id=?", (user_id,)).fetchone()
    if row and row["role"] == "admin":
        conn.close()
        return False
    child_tables = [
        "quiz_results", "resume_scores", "skill_assessments", "progress",
        "student_profiles", "personality_results", "aptitude_results",
        "resumes", "interview_sessions",
    ]
    for t in child_tables:
        conn.execute(f"DELETE FROM {t} WHERE user_id=?", (user_id,))
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
    return True


def get_career_paths():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM career_paths").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_career_path(path_id):
    conn = get_connection()
    conn.execute("DELETE FROM career_paths WHERE id=?", (path_id,))
    conn.commit()
    conn.close()


def add_career_path(title, description, required_skills):
    conn = get_connection()
    conn.execute(
        "INSERT INTO career_paths (title, description, required_skills) VALUES (?,?,?)",
        (title, description, required_skills),
    )
    conn.commit()
    conn.close()


def get_courses():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM courses").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_course(course_id):
    conn = get_connection()
    conn.execute("DELETE FROM courses WHERE id=?", (course_id,))
    conn.commit()
    conn.close()


def add_course(title, skill_tag, level, link):
    conn = get_connection()
    conn.execute(
        "INSERT INTO courses (title, skill_tag, level, link) VALUES (?,?,?,?)",
        (title, skill_tag, level, link),
    )
    conn.commit()
    conn.close()


def add_notification(message):
    conn = get_connection()
    conn.execute(
        "INSERT INTO notifications (message, created_at) VALUES (?,?)",
        (message, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_notifications(limit=10):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM notifications ORDER BY created_at DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_notification(notif_id):
    conn = get_connection()
    conn.execute("DELETE FROM notifications WHERE id=?", (notif_id,))
    conn.commit()
    conn.close()


def get_user_history(user_id, table):
    conn = get_connection()
    rows = conn.execute(f"SELECT * FROM {table} WHERE user_id=? ORDER BY created_at DESC", (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Student Profile (generic per-category JSON profile)
# ---------------------------------------------------------------------------
def save_profile(user_id, category, data: dict):
    import json
    conn = get_connection()
    existing = conn.execute("SELECT user_id FROM student_profiles WHERE user_id=?", (user_id,)).fetchone()
    now = datetime.now().isoformat()
    if existing:
        conn.execute("UPDATE student_profiles SET category=?, data_json=?, updated_at=? WHERE user_id=?",
                     (category, json.dumps(data), now, user_id))
    else:
        conn.execute("INSERT INTO student_profiles (user_id, category, data_json, updated_at) VALUES (?,?,?,?)",
                     (user_id, category, json.dumps(data), now))
    conn.commit()
    conn.close()


def get_profile(user_id):
    import json
    conn = get_connection()
    row = conn.execute("SELECT * FROM student_profiles WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if not row:
        return {}
    d = dict(row)
    d["data"] = json.loads(d["data_json"]) if d["data_json"] else {}
    return d


# ---------------------------------------------------------------------------
# Personality & Aptitude results
# ---------------------------------------------------------------------------
def save_personality_result(user_id, trait_scores: dict, top_trait: str):
    import json
    conn = get_connection()
    conn.execute("INSERT INTO personality_results (user_id, trait_scores, top_trait, created_at) VALUES (?,?,?,?)",
                 (user_id, json.dumps(trait_scores), top_trait, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def save_aptitude_result(user_id, category_scores: dict, overall_score: int):
    import json
    conn = get_connection()
    conn.execute("INSERT INTO aptitude_results (user_id, category_scores, overall_score, created_at) VALUES (?,?,?,?)",
                 (user_id, json.dumps(category_scores), overall_score, datetime.now().isoformat()))
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Resume uploads (raw parsed text, distinct from resume_scores history)
# ---------------------------------------------------------------------------
def save_resume_upload(user_id, filename, raw_text):
    conn = get_connection()
    conn.execute("INSERT INTO resumes (user_id, filename, raw_text, created_at) VALUES (?,?,?,?)",
                 (user_id, filename, raw_text, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_latest_resume(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM resumes WHERE user_id=? ORDER BY created_at DESC LIMIT 1", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------------------------------------------------------------------------
# Job / Internship listings
# ---------------------------------------------------------------------------
def get_job_listings(target_category=None, listing_type=None):
    conn = get_connection()
    q = "SELECT * FROM job_listings WHERE 1=1"
    params = []
    if target_category:
        q += " AND target_category=?"
        params.append(target_category)
    if listing_type:
        q += " AND listing_type=?"
        params.append(listing_type)
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_job_listing(listing_type, title, company, location, required_skills, description, link, target_category):
    conn = get_connection()
    conn.execute(
        "INSERT INTO job_listings (listing_type, title, company, location, required_skills, "
        "description, link, target_category) VALUES (?,?,?,?,?,?,?,?)",
        (listing_type, title, company, location, required_skills, description, link, target_category),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Mock Interview sessions
# ---------------------------------------------------------------------------
def save_interview_session(user_id, role_target, qa_list: list, overall_feedback: str, overall_score: int):
    import json
    conn = get_connection()
    conn.execute(
        "INSERT INTO interview_sessions (user_id, role_target, qa_json, overall_feedback, overall_score, created_at) "
        "VALUES (?,?,?,?,?,?)",
        (user_id, role_target, json.dumps(qa_list), overall_feedback, overall_score, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# LinkedIn Profile Analyzer
# ---------------------------------------------------------------------------
def save_linkedin_analysis(user_id, filename, target_role, result: dict):
    """result is the dict returned by ai_engine.analyze_linkedin_profile()."""
    import json
    conn = get_connection()
    conn.execute(
        "INSERT INTO linkedin_analyses (user_id, filename, target_role, overall_score, completeness_score, "
        "keyword_score, sections_json, missing_skills, suggestions_json, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (
            user_id, filename, target_role,
            result["overall_score"], result["completeness_score"], result["keyword_score"],
            json.dumps(result["sections"]), ", ".join(result["missing_skills"]),
            json.dumps(result["suggestions"]), datetime.now().isoformat(),
        ),
    )
    conn.commit()
    conn.close()


def get_latest_linkedin_analysis(user_id):
    import json
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM linkedin_analyses WHERE user_id=? ORDER BY created_at DESC LIMIT 1", (user_id,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["sections"] = json.loads(d["sections_json"]) if d["sections_json"] else {}
    d["suggestions"] = json.loads(d["suggestions_json"]) if d["suggestions_json"] else []
    return d


# ---------------------------------------------------------------------------
# Networking Tracker (recruiter / alumni outreach)
# ---------------------------------------------------------------------------
def add_network_contact(user_id, name, company, role_title, status, notes):
    conn = get_connection()
    now = datetime.now().isoformat()
    conn.execute(
        "INSERT INTO network_contacts (user_id, name, company, role_title, status, notes, created_at, updated_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (user_id, name, company, role_title, status, notes, now, now),
    )
    conn.commit()
    conn.close()


def get_network_contacts(user_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM network_contacts WHERE user_id=? ORDER BY created_at DESC", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_network_contact_status(contact_id, status):
    conn = get_connection()
    conn.execute(
        "UPDATE network_contacts SET status=?, updated_at=? WHERE id=?",
        (status, datetime.now().isoformat(), contact_id),
    )
    conn.commit()
    conn.close()


def delete_network_contact(contact_id):
    conn = get_connection()
    conn.execute("DELETE FROM network_contacts WHERE id=?", (contact_id,))
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Professional module: AI Skill Assessment, Promotion Readiness,
# Salary Insights, Leadership Evaluation
# ---------------------------------------------------------------------------
def save_pro_skill_assessment(user_id, category_scores: dict, overall_score: int):
    import json
    conn = get_connection()
    conn.execute(
        "INSERT INTO pro_skill_assessments (user_id, category_scores, overall_score, created_at) VALUES (?,?,?,?)",
        (user_id, json.dumps(category_scores), overall_score, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_latest_pro_skill_assessment(user_id):
    import json
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM pro_skill_assessments WHERE user_id=? ORDER BY created_at DESC LIMIT 1", (user_id,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["category_scores"] = json.loads(d["category_scores"]) if d["category_scores"] else {}
    return d


def save_promotion_readiness(user_id, technical, leadership, communication, team_contribution, overall_score):
    conn = get_connection()
    conn.execute(
        "INSERT INTO promotion_readiness (user_id, technical, leadership, communication, team_contribution, "
        "overall_score, created_at) VALUES (?,?,?,?,?,?,?)",
        (user_id, technical, leadership, communication, team_contribution, overall_score, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_latest_promotion_readiness(user_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM promotion_readiness WHERE user_id=? ORDER BY created_at DESC LIMIT 1", (user_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def save_salary_insight(user_id, current_salary, target_role, market_average, expected_salary, growth_pct):
    conn = get_connection()
    conn.execute(
        "INSERT INTO salary_insights (user_id, current_salary, target_role, market_average, expected_salary, "
        "growth_pct, created_at) VALUES (?,?,?,?,?,?,?)",
        (user_id, current_salary, target_role, market_average, expected_salary, growth_pct, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_latest_salary_insight(user_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM salary_insights WHERE user_id=? ORDER BY created_at DESC LIMIT 1", (user_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def save_leadership_evaluation(user_id, team_coordination, mentoring, decision_making, project_ownership, overall_score):
    conn = get_connection()
    conn.execute(
        "INSERT INTO leadership_evaluations (user_id, team_coordination, mentoring, decision_making, "
        "project_ownership, overall_score, created_at) VALUES (?,?,?,?,?,?,?)",
        (user_id, team_coordination, mentoring, decision_making, project_ownership, overall_score, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_latest_leadership_evaluation(user_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM leadership_evaluations WHERE user_id=? ORDER BY created_at DESC LIMIT 1", (user_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None
