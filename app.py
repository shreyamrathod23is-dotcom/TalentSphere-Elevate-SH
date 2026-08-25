"""
TalentSphere Elevate
One AI-powered platform for career guidance across High School, College,
and Working Professional stages.
Run with: streamlit run app.py
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import re
from datetime import datetime

import db
import ai_engine
import llm_client
import report

st.set_page_config(page_title="TalentSphere Elevate", page_icon="🚀", layout="wide")
db.init_db()

# ---------------------------------------------------------------------------
# Global styling — dark navy sidebar, gradient banners, card components
# ---------------------------------------------------------------------------
CSS = """
<style>
[data-testid="stSidebar"] {
    background-color: #101a33;
}
[data-testid="stSidebar"] * { color: #e7ebf5 !important; }
[data-testid="stSidebar"] .stButton>button {
    background-color: #1c2c50; border: 1px solid #2c3f6b; color: #e7ebf5;
}
[data-testid="stSidebar"] hr { border-color: #26355c; }

.ts-banner {
    background: linear-gradient(135deg, #142547 0%, #1e3a68 100%);
    color: white; padding: 26px 28px; border-radius: 12px; margin-bottom: 22px;
}
.ts-banner h1 { margin: 0; font-size: 25px; font-weight: 700; }
.ts-banner p { margin: 6px 0 0 0; opacity: 0.85; font-size: 14px; }

.metric-card {
    background: white; border: 1px solid #e6e9f0; border-radius: 10px;
    padding: 16px 18px; height: 100%;
}
.metric-label {
    font-size: 11px; letter-spacing: .06em; text-transform: uppercase;
    color: #8992a6; font-weight: 700; margin-bottom: 6px;
}
.metric-value { font-size: 26px; font-weight: 700; color: #14213d; }
.metric-sub { font-size: 12px; color: #9aa2b5; margin-top: 4px; }

.section-title { font-size: 19px; font-weight: 700; color: #14213d; margin: 6px 0 12px 0; }

.toolkit-card {
    background: white; border: 1px solid #e6e9f0; border-radius: 10px;
    padding: 14px 16px; margin-bottom: 12px; height: 92px;
}
.toolkit-card h4 { margin: 0 0 4px 0; font-size: 14.5px; color: #14213d; }
.toolkit-card p { margin: 0; font-size: 12.5px; color: #7c8397; line-height: 1.35; }

.ai-box {
    background: #eaf7ee; border-left: 4px solid #34a853; border-radius: 8px;
    padding: 16px 18px; font-size: 13.5px; color: #234a2e; line-height: 1.6;
}
.roadmap-item {
    background: #eaf7ee; border-radius: 6px; padding: 9px 14px;
    margin-bottom: 8px; font-size: 13.3px; color: #234a2e;
}
div.stButton > button[kind="secondary"], .toolkit-btn button {
    text-align: left !important; justify-content: flex-start !important;
}
.hero-login {
    background: linear-gradient(120deg, #0f1c3f 0%, #1e3a68 50%, #1c7a72 130%);
    color: white; padding: 46px 42px; border-radius: 18px; margin-bottom: 28px;
    position: relative; overflow: hidden;
}
.hero-login h1 { font-size: 32px; margin: 0; font-weight: 800; letter-spacing: -0.5px; }
.hero-login p { font-size: 15px; opacity: 0.9; margin: 10px 0 0 0; max-width: 620px; line-height: 1.5; }
.hero-badges { display: flex; gap: 10px; margin-top: 20px; flex-wrap: wrap; }
.hero-badge {
    background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.28);
    padding: 6px 14px; border-radius: 20px; font-size: 12.5px; font-weight: 500;
}

.role-card {
    background: white; border-radius: 14px; padding: 20px 18px; border: 1px solid #e6e9f0;
    border-top: 4px solid #2ca8a0; height: 178px; margin-bottom: 8px;
    display: flex; flex-direction: column; justify-content: flex-start;
}
.role-card .icon { font-size: 28px; margin-bottom: 6px; }
.role-card h4 { margin: 0 0 5px 0; font-size: 15.5px; color: #14213d; }
.role-card p { margin: 0; font-size: 12.3px; color: #7c8397; line-height: 1.4; }

.feature-card {
    background: white; border-radius: 14px; text-align: center; padding: 22px 14px;
    border: 1px solid #e6e9f0; height: 100%;
}
.feature-card .icon { font-size: 26px; margin-bottom: 8px; }
.feature-card h5 { margin: 0 0 6px 0; font-size: 14.5px; color: #14213d; }
.feature-card p { margin: 0; font-size: 12.3px; color: #7c8397; line-height: 1.4; }

/* --- Interactivity: hover/press motion on cards and buttons --- */
.toolkit-card, .role-card, .feature-card, .metric-card {
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.toolkit-card:hover, .role-card:hover, .feature-card:hover, .metric-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(20, 33, 61, 0.10);
    border-color: #c8d3e8;
}
div.stButton > button {
    transition: transform 0.12s ease, box-shadow 0.12s ease !important;
}
div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 14px rgba(20, 33, 61, 0.14);
}
div.stButton > button:active { transform: translateY(0px) scale(0.98); }

/* --- Achievement badges --- */
.badge-row { display: flex; gap: 10px; flex-wrap: wrap; margin: 4px 0 6px 0; }
.badge {
    display: flex; align-items: center; gap: 6px; padding: 7px 13px;
    border-radius: 20px; font-size: 12.5px; font-weight: 600;
}
.badge-earned { background: #eaf7ee; color: #1c6b34; border: 1px solid #b7e3c4; }
.badge-locked { background: #f2f3f6; color: #a5abba; border: 1px solid #e6e9f0; }
.badge .icon { font-size: 15px; }

/* --- Quiz stepper --- */
.quiz-progress-track {
    background: #e9edf5; border-radius: 20px; height: 10px; width: 100%; margin: 6px 0 16px 0;
    overflow: hidden;
}
.quiz-progress-fill {
    background: linear-gradient(90deg, #2ca8a0, #34a853); height: 100%; border-radius: 20px;
    transition: width 0.3s ease;
}
.quiz-step-label { font-size: 12.5px; color: #8992a6; font-weight: 600; letter-spacing: .03em; }

</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "user" not in st.session_state:
    st.session_state.user = None
if "active_tool" not in st.session_state:
    st.session_state.active_tool = None


def get_quiz_questions(session_key, generator_fn, static_fallback, gen_args=()):
    """Fetch a cached quiz question set, or live-generate a fresh one via the
    LLM when a key is connected. Shows a 'New Questions' button so users can
    pull a different live set instead of always seeing the same fixed bank."""
    version_key = f"{session_key}_version"
    source_key = f"{session_key}_source"
    if session_key not in st.session_state:
        st.session_state[session_key] = None
        st.session_state[version_key] = 0

    col1, col2 = st.columns([3, 1])
    with col2:
        regenerate = st.button("🔄 New Questions", key=f"regen_{session_key}", use_container_width=True)

    if st.session_state[session_key] is None or regenerate:
        if llm_client.has_llm_key():
            with st.spinner("Generating fresh questions with AI..."):
                generated = generator_fn(*gen_args)
            if generated:
                st.session_state[session_key] = generated
                st.session_state[source_key] = "live"
                st.session_state[version_key] += 1
            elif st.session_state[session_key] is None:
                st.session_state[session_key] = static_fallback
                st.session_state[source_key] = "fallback"
                st.session_state[version_key] += 1
        elif st.session_state[session_key] is None:
            st.session_state[session_key] = static_fallback
            st.session_state[source_key] = "static"
            st.session_state[version_key] += 1

    with col1:
        if st.session_state.get(source_key) == "live":
            st.caption("🟢 Live AI-generated questions — click New Questions for a different set.")
        elif st.session_state.get(source_key) == "fallback":
            st.caption("⚪ AI generation failed, showing the built-in question bank instead.")
        else:
            st.caption("⚪ Built-in question bank — add an API key in the sidebar for fresh live questions each time.")

    return st.session_state[session_key], st.session_state[version_key]


def stepped_quiz(session_prefix, questions, qv):
    """Renders one question at a time with a progress bar and Back/Next
    controls, instead of one long form. Returns (answers, is_complete)
    where answers maps question index -> chosen option label."""
    step_key = f"{session_prefix}_step_{qv}"
    answers_key = f"{session_prefix}_answers_{qv}"
    if step_key not in st.session_state:
        st.session_state[step_key] = 0
    if answers_key not in st.session_state:
        st.session_state[answers_key] = {}

    step = st.session_state[step_key]
    total = len(questions)
    pct = int(100 * step / total) if total else 0
    st.markdown(f'<div class="quiz-step-label">QUESTION {min(step + 1, total)} OF {total}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{pct}%;"></div></div>', unsafe_allow_html=True)

    if step >= total:
        return st.session_state[answers_key], True

    q = questions[step]
    labels = [opt[0] for opt in q["options"]]
    prev_choice = st.session_state[answers_key].get(step)
    choice = st.radio(
        q["question"], labels,
        index=labels.index(prev_choice) if prev_choice in labels else None,
        key=f"{session_prefix}_radio_{qv}_{step}",
    )

    col_back, col_next = st.columns(2)
    with col_back:
        if step > 0:
            if st.button("← Back", key=f"{session_prefix}_back_{qv}_{step}", use_container_width=True):
                st.session_state[step_key] -= 1
                st.rerun()
    with col_next:
        btn_label = "Finish ✓" if step == total - 1 else "Next →"
        if st.button(btn_label, key=f"{session_prefix}_next_{qv}_{step}", type="primary", use_container_width=True):
            if choice is None:
                st.warning("Pick an answer to continue.")
            else:
                st.session_state[answers_key][step] = choice
                st.session_state[step_key] += 1
                st.rerun()
    return st.session_state[answers_key], False


def reset_stepped_quiz(session_prefix, qv):
    st.session_state.pop(f"{session_prefix}_step_{qv}", None)
    st.session_state.pop(f"{session_prefix}_answers_{qv}", None)


def metric_card(label, value, sub):
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>
    """, unsafe_allow_html=True)


def toolkit_button(title, desc, key):
    clicked = st.button(f"{title}", key=key, use_container_width=True)
    st.markdown(f"""
        <div class="toolkit-card" style="margin-top:-14px;">
            <h4>{title}</h4><p>{desc}</p>
        </div>
    """, unsafe_allow_html=True)
    if clicked:
        st.session_state.active_tool = key
        st.rerun()


def banner(title, subtitle):
    st.markdown(f"""
        <div class="ts-banner"><h1>{title}</h1><p>{subtitle}</p></div>
    """, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Login / signup screen
# ---------------------------------------------------------------------------
ROLE_CARDS = [
    {"role": "High School Student", "icon": "🎓", "email": "school@demo.com", "password": "demo123",
     "blurb": "Discover careers early with quizzes, roadmaps, and beginner skill-building.",
     "cta": "Enter as a Student"},
    {"role": "College Student", "icon": "🎯", "email": "college@demo.com", "password": "demo123",
     "blurb": "Get placement-ready with coding practice, resume scoring, and mock interviews.",
     "cta": "Enter as a Student"},
    {"role": "Working Professional", "icon": "💼", "email": "pro@demo.com", "password": "demo123",
     "blurb": "Plan promotions and career switches with skill assessments and market trends.",
     "cta": "Enter as a Professional"},
    {"role": "Administrator", "icon": "🛠️", "email": "admin@demo.com", "password": "demo123",
     "blurb": "Manage users, courses, career paths, and platform-wide analytics.",
     "cta": "Enter as Admin"},
]

FEATURE_HIGHLIGHTS = [
    ("🧭", "One Platform, Every Stage", "No more juggling five different apps — career guidance, skills, and placement tools live in one place."),
    ("🤖", "Live AI-Generated Quizzes", "Every quiz is written fresh by an AI model, so no two attempts are ever quite the same."),
    ("📈", "Real Progress Tracking", "Resume scores, skill gaps, and readiness percentages update as you actually use the tools."),
]


def login_signup_screen():
    st.markdown("""
        <div class="hero-login">
            <h1>🚀 TalentSphere Elevate</h1>
            <p>One intelligent platform that grows with you — from your first career quiz in
            school, through placement prep in college, to promotions as a working professional.</p>
            <div class="hero-badges">
                <span class="hero-badge">🎓 3 career stages</span>
                <span class="hero-badge">🤖 AI-generated quizzes</span>
                <span class="hero-badge">📊 10+ smart tools</span>
                <span class="hero-badge">🔒 Secure login</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("### Jump straight in")
    st.caption("Pick a role below to explore the platform instantly with a pre-loaded profile.")
    cols = st.columns(4)
    for col, card in zip(cols, ROLE_CARDS):
        with col:
            st.markdown(f"""
                <div class="role-card">
                    <div class="icon">{card['icon']}</div>
                    <h4>{card['role']}</h4>
                    <p>{card['blurb']}</p>
                </div>
            """, unsafe_allow_html=True)
            if st.button(card["cta"], key=f"role_{card['role']}", use_container_width=True):
                user = db.authenticate_user(card["email"], card["password"])
                if user:
                    st.session_state.user = user
                    st.rerun()

    st.markdown("---")
    st.markdown("### Why TalentSphere Elevate")
    fcols = st.columns(3)
    for col, (icon, title, desc) in zip(fcols, FEATURE_HIGHLIGHTS):
        with col:
            st.markdown(f"""
                <div class="feature-card">
                    <div class="icon">{icon}</div>
                    <h5>{title}</h5>
                    <p>{desc}</p>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    with st.expander("🔑 Already have an account, or want to create one?"):
        col_login, col_signup = st.columns(2)
        with col_login:
            st.markdown("#### Log In")
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_pw")
            if st.button("Login Now", use_container_width=True, type="primary"):
                user = db.authenticate_user(email, password)
                if user:
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("Invalid email or password.")
        with col_signup:
            st.markdown("#### Create an Account")
            with st.form("signup_form"):
                name = st.text_input("Full Name")
                email_s = st.text_input("Email", key="signup_email")
                password_s = st.text_input("Password", type="password", key="signup_pw")
                if st.form_submit_button("Create Account", use_container_width=True):
                    if not (name and email_s and password_s):
                        st.warning("Please fill in all fields.")
                    else:
                        ok, msg = db.create_user(name, email_s, password_s)
                        (st.success if ok else st.error)(msg)


def category_selection_screen(user):
    st.title(f"Welcome, {user['name']}! 👋")
    st.subheader("Which stage best describes you?")
    col1, col2, col3 = st.columns(3)
    choices = [("High School", "🎓", col1), ("College", "🎯", col2), ("Professional", "💼", col3)]
    for cat, icon, col in choices:
        with col:
            st.markdown(f"### {icon} {cat}")
            if st.button(f"Choose {cat}", use_container_width=True, key=f"choose_{cat}"):
                db.update_user_category(user["id"], cat)
                st.session_state.user["category"] = cat
                st.rerun()


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------
def build_profile_summary(user, context):
    """Summarize what we know about the user so the AI mentor can personalize replies."""
    lines = [f"Category: {context.replace('_', ' ')}"]
    if context == "high_school":
        hist = db.get_user_history(user["id"], "quiz_results")
        if hist:
            lines.append(f"Latest quiz interests: {hist[0]['interests']}")
            lines.append(f"Recommended careers: {hist[0]['recommended_careers']}")
    elif context == "college":
        resume = db.get_user_history(user["id"], "resume_scores")
        skills = db.get_user_history(user["id"], "skill_assessments")
        if resume:
            lines.append(f"Latest resume score: {resume[0]['score']}/100, missing: {resume[0]['missing_skills']}")
        if skills:
            lines.append(f"Skill gap for {skills[0]['role_target']}: missing {skills[0]['missing_skills']}")
    elif context == "professional":
        skills = db.get_user_history(user["id"], "skill_assessments")
        if skills:
            lines.append(f"Target role: {skills[0]['role_target']}, readiness: {skills[0]['readiness_score']}%")
    return "\n".join(lines)


def simple_ai_mentor_chat(context, user):
    chat_key = f"chat_history_{context}"
    if chat_key not in st.session_state:
        st.session_state[chat_key] = []

    if llm_client.has_llm_key():
        st.caption("🟢 Connected to a live AI model")
    else:
        st.caption("⚪ Using offline guidance — add an API key in the sidebar for a real AI mentor")

    for role, msg in st.session_state[chat_key]:
        with st.chat_message(role):
            st.write(msg)
    prompt = st.chat_input("Ask your AI mentor a question...")
    if prompt:
        st.session_state[chat_key].append(("user", prompt))
        profile_summary = build_profile_summary(user, context)
        reply = llm_client.chat(prompt, user, context, st.session_state[chat_key][:-1], profile_summary)
        st.session_state[chat_key].append(("assistant", reply))
        st.rerun()


def close_tool_button():
    if st.button("← Back to dashboard"):
        st.session_state.active_tool = None
        st.rerun()


# ---------------------------------------------------------------------------
# High School Student
# ---------------------------------------------------------------------------
def compute_hs_level(user_id):
    """Real XP/level system driven by actual activity, not a fixed label."""
    prog = db.get_progress(user_id)
    done_count = len([p for p in prog if p["status"] == "Done"])
    has_quiz = bool(db.get_user_history(user_id, "quiz_results"))
    xp = done_count * 10 + (20 if has_quiz else 0)
    if xp >= 100:
        level = "Trailblazer"
    elif xp >= 40:
        level = "Achiever"
    else:
        level = "Explorer"
    dates = {p["updated_at"][:10] for p in prog}
    streak = min(len(dates), 30) or (1 if prog else 0)
    return xp, level, streak


def compute_hs_badges(progress, quiz_history, streak):
    coding_done = any(p["task_name"].startswith("Coding:") and p["status"] == "Done" for p in progress)
    stem_done = any(p["task_name"] == "STEM Practice" and p["status"] == "Done" for p in progress)
    comm_done = any(p["task_name"].startswith("Communication:") and p["status"] == "Done" for p in progress)
    roadmap_done = any(p["task_name"].startswith("Roadmap:") and p["status"] == "Done" for p in progress)
    return [
        ("🎯", "First Quiz", bool(quiz_history)),
        ("💻", "Code Runner", coding_done),
        ("🧪", "STEM Star", stem_done),
        ("🗣️", "Communicator", comm_done),
        ("🗺️", "Roadmap Starter", roadmap_done),
        ("🔥", "3-Day Streak", streak >= 3),
    ]


def high_school_dashboard(user):
    quiz_history = db.get_user_history(user["id"], "quiz_results")
    latest = quiz_history[0] if quiz_history else None
    career_match = latest["recommended_careers"].split(",")[0] if latest else "Not yet assessed"
    quiz_score = "74/100" if latest else "Take the quiz →"
    progress = db.get_progress(user["id"])
    xp, level, streak = compute_hs_level(user["id"])

    banner("High School Career Dashboard", f"Discover the right career path early, {user['name']}.")

    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Career Match", career_match, "Based on quiz and interests")
    with c2: metric_card("Quiz Score", quiz_score, "Interest and aptitude assessment")
    with c3: metric_card("Daily Streak", f"{streak} day{'s' if streak != 1 else ''}", "Distinct days you've been active")
    with c4: metric_card("Level", level, f"{xp} XP earned")

    level_floor, level_ceiling = (0, 40) if level == "Explorer" else (40, 100) if level == "Achiever" else (100, 150)
    xp_pct = min(100, int(100 * (xp - level_floor) / (level_ceiling - level_floor))) if level != "Trailblazer" else 100
    next_level = {"Explorer": "Achiever", "Achiever": "Trailblazer", "Trailblazer": None}[level]
    st.markdown(f'<div class="quiz-step-label">{xp} XP' + (f' — {level_ceiling - xp} XP to {next_level}' if next_level else ' — max level reached!') + '</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{xp_pct}%;"></div></div>', unsafe_allow_html=True)

    badges = compute_hs_badges(progress, quiz_history, streak)
    badge_html = '<div class="badge-row">' + "".join(
        f'<div class="badge {"badge-earned" if earned else "badge-locked"}"><span class="icon">{icon}</span>{label}</div>'
        for icon, label, earned in badges
    ) + '</div>'
    st.markdown(badge_html, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Career Explorer</div>', unsafe_allow_html=True)
    tools = [
        ("Student Profile", "Edit your school, class, and interest details.", "hs_profile"),
        ("AI Career Quiz", "Find careers using interests, personality, and subjects.", "hs_quiz"),
        ("Aptitude Test", "Graded logic, numerical, and verbal reasoning test.", "hs_aptitude"),
        ("Personality Analysis", "Discover your dominant working style/trait.", "hs_personality"),
        ("Future Skills Roadmap", "Track real progress toward your recommended skills.", "hs_roadmap"),
        ("Coding for Beginners", "Write and run real Python, get instant feedback.", "hs_coding"),
        ("STEM Learning", "Graded math, logic, and science practice questions.", "hs_stem"),
        ("Skill Tracker", "See how your skills are growing over time.", "hs_skilltracker"),
        ("Goal Tracker", "Set and track your own weekly learning goals.", "hs_goals"),
        ("Course Recommendations", "Courses matched to your top interests.", "hs_courses"),
        ("Communication Skills", "Practice exercises with AI or structural feedback.", "hs_comm"),
        ("Scholarships & Olympiads", "Explore national scholarship and olympiad programs.", "hs_scholar"),
        ("Progress Dashboard", "One view of everything you've completed so far.", "hs_progressdash"),
        ("AI Mentor Chatbot", "Ask questions about careers and skills.", "hs_chat"),
        ("Full Report", "Download a complete PDF report of your progress.", "hs_report"),
    ]
    cols = st.columns(4)
    for i, (title, desc, key) in enumerate(tools):
        with cols[i % 4]:
            toolkit_button(title, desc, key)

    active = st.session_state.active_tool
    if active in [t[2] for t in tools]:
        st.divider()
        close_tool_button()

        # --- AI Career Quiz (interactive step-by-step flow) ----------------
        if active == "hs_quiz":
            st.subheader("AI Career Quiz")
            questions, qv = get_quiz_questions("hs_quiz_qs", llm_client.generate_hs_quiz, ai_engine.HS_QUIZ_QUESTIONS)
            step_answers, is_complete = stepped_quiz("hsq", questions, qv)

            if is_complete:
                answers = {}
                for i, q in enumerate(questions):
                    chosen_label = step_answers.get(i)
                    tag = next((t for text, t in q["options"] if text == chosen_label), None)
                    if tag:
                        answers[q.get("id", i)] = tag
                tag_scores = ai_engine.score_hs_quiz(answers)
                careers, skills = ai_engine.recommend_careers_weighted(tag_scores)
                db.save_quiz_result(user["id"], list(answers.values()), careers, skills)
                st.balloons()
                st.success("🎉 Recommended careers: " + ", ".join(careers))
                st.write("Skills to start learning: " + ", ".join(skills))
                top_tags = sorted(tag_scores.items(), key=lambda x: -x[1])[:3]
                st.caption("Your strongest interest areas: " + ", ".join(t for t, _ in top_tags))
                if llm_client.has_llm_key():
                    with st.spinner("Getting a personalized explanation..."):
                        explanation = llm_client.chat(
                            f"Based on these top interests: {[t for t,_ in top_tags]} and recommended "
                            f"careers: {careers}, write 2-3 encouraging sentences explaining why these "
                            "careers could be a good fit for a high school student, in simple language.",
                            user, "high_school", [],
                            build_profile_summary(user, "high_school"),
                        )
                    st.info(explanation)
                if st.button("🔁 Retake Quiz"):
                    reset_stepped_quiz("hsq", qv)
                    st.rerun()

        # --- Student Profile -------------------------------------------
        elif active == "hs_profile":
            st.subheader("Student Profile")
            existing = db.get_profile(user["id"]).get("data", {})
            with st.form("hs_profile_form"):
                col1, col2 = st.columns(2)
                with col1:
                    school_name = st.text_input("School Name", value=existing.get("school_name", ""))
                    class_level = st.selectbox("Class", ["9", "10", "11", "12"],
                                                index=["9", "10", "11", "12"].index(existing.get("class_level", "10"))
                                                if existing.get("class_level", "10") in ["9", "10", "11", "12"] else 1)
                    age = st.number_input("Age", min_value=13, max_value=19, value=int(existing.get("age", 15)))
                with col2:
                    favorite_subjects = st.text_input("Favorite Subjects (comma-separated)",
                                                        value=existing.get("favorite_subjects", ""))
                    hobbies = st.text_input("Hobbies (comma-separated)", value=existing.get("hobbies", ""))
                if st.form_submit_button("💾 Save Profile", type="primary"):
                    db.save_profile(user["id"], "High School", {
                        "school_name": school_name, "class_level": class_level, "age": age,
                        "favorite_subjects": favorite_subjects, "hobbies": hobbies,
                    })
                    st.success("Profile saved!")
                    st.rerun()

        # --- Aptitude Test (graded, step-by-step) -----------------------
        elif active == "hs_aptitude":
            st.subheader("Aptitude Test")
            st.caption("Logical, numerical, verbal, and spatial reasoning — graded instantly.")
            questions = ai_engine.APTITUDE_QUESTIONS
            step_key, results_key, checked_key = "hs_apt_step", "hs_apt_results", "hs_apt_checked"
            if step_key not in st.session_state:
                st.session_state[step_key] = 0
                st.session_state[results_key] = {}
                st.session_state[checked_key] = False

            step = st.session_state[step_key]
            total = len(questions)
            pct_done = int(100 * step / total) if total else 0
            st.markdown(f'<div class="quiz-step-label">QUESTION {min(step + 1, total)} OF {total}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{pct_done}%;"></div></div>', unsafe_allow_html=True)

            if step < total:
                q = questions[step]
                choice = st.radio(f"[{q['category']}] {q['question']}", q["options"], key=f"hs_apt_radio_{step}", index=None)
                if not st.session_state[checked_key]:
                    if st.button("Check Answer", type="primary", key=f"hs_apt_check_{step}"):
                        if choice is None:
                            st.warning("Pick an answer first.")
                        else:
                            st.session_state[results_key][q["id"]] = choice
                            st.session_state[checked_key] = True
                            st.rerun()
                else:
                    chosen = st.session_state[results_key][q["id"]]
                    if chosen == q["answer"]:
                        st.success(f"✅ Correct!")
                    else:
                        st.error(f"❌ Not quite — the correct answer is **{q['answer']}**.")
                    if st.button("Next Question →", type="primary", key=f"hs_apt_next_{step}"):
                        st.session_state[step_key] += 1
                        st.session_state[checked_key] = False
                        st.rerun()
            else:
                overall_pct, category_scores = ai_engine.score_aptitude_quiz(st.session_state[results_key])
                db.save_aptitude_result(user["id"], category_scores, overall_pct)
                st.metric("Overall Aptitude Score", f"{overall_pct}%")
                for cat, score in category_scores.items():
                    st.write(f"**{cat}:** {score}%")
                if overall_pct >= 70:
                    st.balloons()
                if st.button("🔁 Retake Test"):
                    st.session_state[step_key] = 0
                    st.session_state[results_key] = {}
                    st.session_state[checked_key] = False
                    st.rerun()

        # --- Personality Analysis ---------------------------------------
        elif active == "hs_personality":
            st.subheader("Personality Analysis")
            st.caption("A quick trait quiz to understand how you naturally approach problems and teams.")
            questions = [{"id": q["id"], "question": q["question"], "options": [opt[0] for opt in q["options"]],
                          "_tagmap": {opt[0]: opt[1] for opt in q["options"]}} for q in ai_engine.PERSONALITY_QUESTIONS]
            step_key, answers_key = "hs_pers_step", "hs_pers_answers"
            if step_key not in st.session_state:
                st.session_state[step_key] = 0
                st.session_state[answers_key] = {}

            step = st.session_state[step_key]
            total = len(questions)
            pct_done = int(100 * step / total) if total else 0
            st.markdown(f'<div class="quiz-step-label">QUESTION {min(step + 1, total)} OF {total}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{pct_done}%;"></div></div>', unsafe_allow_html=True)

            if step < total:
                q = questions[step]
                choice = st.radio(q["question"], q["options"], key=f"hs_pers_radio_{step}", index=None)
                if st.button("Next →", type="primary", key=f"hs_pers_next_{step}"):
                    if choice is None:
                        st.warning("Pick an answer to continue.")
                    else:
                        st.session_state[answers_key][q["id"]] = q["_tagmap"][choice]
                        st.session_state[step_key] += 1
                        st.rerun()
            else:
                trait_scores, top_trait = ai_engine.score_personality_quiz(st.session_state[answers_key])
                db.save_personality_result(user["id"], trait_scores, top_trait)
                st.success(f"🌟 Your dominant trait: **{top_trait}**")
                for trait, pct in trait_scores.items():
                    st.write(f"**{trait}:** {pct}%")
                st.info(ai_engine.PERSONALITY_CAREER_HINTS.get(top_trait, ""))
                if st.button("🔁 Retake"):
                    st.session_state[step_key] = 0
                    st.session_state[answers_key] = {}
                    st.rerun()

        # --- Future Skills Roadmap (now persists real progress) ----------
        elif active == "hs_roadmap":
            st.subheader("Future Skills Roadmap")
            if latest:
                skills = latest["recommended_skills"].split(",")
                courses = db.get_courses()
                done_steps = 0
                for i, s in enumerate(skills, 1):
                    task_name = f"Roadmap: {s}"
                    cur_status = next((p["status"] for p in progress if p["task_name"] == task_name), "Pending")
                    checked = st.checkbox(f"Step {i}: Learn {s}", value=(cur_status == "Done"), key=f"road_{s}")
                    if checked and cur_status != "Done":
                        db.add_or_update_task(user["id"], task_name, "Done")
                        st.rerun()
                    elif not checked and cur_status == "Done":
                        db.add_or_update_task(user["id"], task_name, "Pending")
                        st.rerun()
                    if checked:
                        done_steps += 1
                    match = next((c for c in courses if c["skill_tag"].lower() == s.strip().lower()), None)
                    if match:
                        st.caption(f"   ↳ Suggested resource: [{match['title']}]({match['link']})")
                st.progress(done_steps / len(skills) if skills else 0)
                st.caption(f"{done_steps}/{len(skills)} steps complete")
            else:
                st.info("Take the AI Career Quiz first to generate your personalized roadmap.")

        # --- Coding for Beginners: real, runnable, checked exercises -----
        elif active == "hs_coding":
            st.subheader("Coding for Beginners")
            st.caption("Edit the code, run it, and see real output — right here in the browser.")
            for lesson in ai_engine.HS_CODING_LESSONS:
                task_name = f"Coding: {lesson['title']}"
                cur_status = next((p["status"] for p in progress if p["task_name"] == task_name), "Pending")
                done_mark = " ✅" if cur_status == "Done" else ""
                with st.expander(f"{lesson['title']}{done_mark}"):
                    st.write(lesson["explanation"])
                    code = st.text_area("Your code", value=lesson["snippet"], key=f"code_{lesson['id']}", height=120)
                    if st.button("▶ Run Code", key=f"run_{lesson['id']}"):
                        output, error = ai_engine.run_beginner_code(code)
                        if error:
                            st.error(f"Error: {error}")
                            if output:
                                st.code(output, language="text")
                        else:
                            st.code(output or "(no output — try adding a print statement)", language="text")
                            if output.strip():
                                db.add_or_update_task(user["id"], task_name, "Done")
                                st.success("Nice work! Marked as complete.")

        # --- STEM Learning: step-by-step with instant feedback -------------
        elif active == "hs_stem":
            st.subheader("STEM Learning")
            st.caption("Quick graded practice across Math, Logic, and Science — instant feedback per question.")
            sq = ai_engine.STEM_QUESTIONS
            if "stem_step" not in st.session_state:
                st.session_state.stem_step = 0
            if "stem_results" not in st.session_state:
                st.session_state.stem_results = {}
            if "stem_checked" not in st.session_state:
                st.session_state.stem_checked = False

            step = st.session_state.stem_step
            total = len(sq)
            pct_done = int(100 * step / total)
            st.markdown(f'<div class="quiz-step-label">QUESTION {min(step + 1, total)} OF {total}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{pct_done}%;"></div></div>', unsafe_allow_html=True)

            if step < total:
                q = sq[step]
                choice = st.radio(f"[{q['subject']}] {q['question']}", q["options"], key=f"stem_radio_{step}", index=None)

                if not st.session_state.stem_checked:
                    if st.button("Check Answer", type="primary"):
                        if choice is None:
                            st.warning("Pick an answer first.")
                        else:
                            correct = choice == q["answer"]
                            st.session_state.stem_results[q["id"]] = (choice, correct)
                            st.session_state.stem_checked = True
                            st.rerun()
                else:
                    chosen, correct = st.session_state.stem_results[q["id"]]
                    if correct:
                        st.success(f"✅ Correct! {q['answer']} is right.")
                    else:
                        st.error(f"❌ Not quite. The correct answer is **{q['answer']}**.")
                    if st.button("Next Question →", type="primary"):
                        st.session_state.stem_step += 1
                        st.session_state.stem_checked = False
                        st.rerun()
            else:
                answers = {qid: val[0] for qid, val in st.session_state.stem_results.items()}
                score_pct, breakdown = ai_engine.score_stem_quiz(answers)
                db.add_or_update_task(user["id"], "STEM Practice", "Done" if score_pct >= 60 else "In Progress")
                st.metric("Your Score", f"{score_pct}%")
                for subject, pct in breakdown.items():
                    st.write(f"**{subject}:** {pct}%")
                if score_pct >= 80:
                    st.balloons()
                if st.button("🔁 Try Again"):
                    st.session_state.stem_step = 0
                    st.session_state.stem_results = {}
                    st.session_state.stem_checked = False
                    st.rerun()

        # --- Goal Tracker: custom goals, not a fixed list -----------------
        elif active == "hs_goals":
            st.subheader("Goal Tracker")
            with st.form("add_goal_form", clear_on_submit=True):
                new_goal = st.text_input("Add a new learning goal")
                add_clicked = st.form_submit_button("+ Add Goal")
            if add_clicked and new_goal.strip():
                db.add_or_update_task(user["id"], new_goal.strip(), "Pending")
                st.rerun()

            goal_rows = [p for p in progress if not p["task_name"].startswith(("Roadmap:", "Coding:", "STEM ", "Communication:"))]
            if not goal_rows:
                st.info("No goals yet — add your first one above.")
            else:
                done_n = len([g for g in goal_rows if g["status"] == "Done"])
                st.progress(done_n / len(goal_rows))
                st.caption(f"{done_n}/{len(goal_rows)} goals complete")
                for g in goal_rows:
                    status = st.selectbox(
                        g["task_name"], ["Pending", "In Progress", "Done"],
                        index=["Pending", "In Progress", "Done"].index(g["status"]),
                        key=f"hs_goal_{g['id']}",
                    )
                    if status != g["status"]:
                        db.add_or_update_task(user["id"], g["task_name"], status)
                        st.rerun()

        # --- Communication Skills: real exercises + feedback --------------
        elif active == "hs_comm":
            st.subheader("Communication Skills")
            ex = st.selectbox("Choose an exercise", ai_engine.COMM_EXERCISES, format_func=lambda e: e["title"])
            st.write(ex["prompt"])
            answer = st.text_area("Write your response here", key=f"comm_{ex['id']}", height=140)
            if st.button("Get Feedback"):
                if not answer.strip():
                    st.warning("Write a response first.")
                elif llm_client.has_llm_key():
                    with st.spinner("Getting AI feedback..."):
                        feedback = llm_client.chat(
                            f"A high school student practiced this communication exercise: '{ex['prompt']}'. "
                            f"Their response: '{answer}'. Give warm, specific, encouraging feedback in 2-3 "
                            "sentences, plus one concrete tip to improve.",
                            user, "high_school", [], build_profile_summary(user, "high_school"),
                        )
                    st.info(feedback)
                    db.add_or_update_task(user["id"], f"Communication: {ex['title']}", "Done")
                else:
                    words = len(answer.split())
                    if words < 15:
                        st.warning(f"That's {words} words — try expanding with a specific example or detail.")
                    else:
                        st.success(f"Good length ({words} words)! Read it aloud once to check it flows naturally.")
                    db.add_or_update_task(user["id"], f"Communication: {ex['title']}", "Done")

        # --- Scholarships & Olympiads --------------------------------------
        elif active == "hs_scholar":
            st.subheader("Scholarships & Olympiads")
            st.caption("A starting list to research — details and deadlines vary by year, always check the official source.")
            for s in ai_engine.SCHOLARSHIP_LIST:
                st.markdown(f"**{s['name']}**")
                st.caption(s["desc"])

        # --- AI Mentor Chatbot ----------------------------------------------
        elif active == "hs_chat":
            st.subheader("AI Mentor Chatbot")
            simple_ai_mentor_chat("high_school", user)

        # --- Skill Tracker ---------------------------------------------
        elif active == "hs_skilltracker":
            st.subheader("Skill Tracker")
            st.caption("A live snapshot of your skills, built from your actual activity across the platform.")
            coding_done = len([p for p in progress if p["task_name"].startswith("Coding:") and p["status"] == "Done"])
            stem_row = next((p for p in progress if p["task_name"] == "STEM Practice"), None)
            stem_score_val = 70 if (stem_row and stem_row["status"] == "Done") else 40
            comm_done = len([p for p in progress if p["task_name"].startswith("Communication:") and p["status"] == "Done"])
            tag_scores_st = ai_engine.score_hs_quiz({i: t for i, t in enumerate(latest["interests"].split(","))}) if latest else {}
            snapshot = ai_engine.compute_hs_skill_snapshot(coding_done, stem_score_val, comm_done, tag_scores_st)
            df_st = pd.DataFrame({"Skill": list(snapshot.keys()), "Level": list(snapshot.values())})
            fig_st = px.bar(df_st, x="Skill", y="Level", color_discrete_sequence=["#2ca8a0"])
            fig_st.update_layout(showlegend=False, margin=dict(l=0, r=0, t=10, b=0), height=320)
            st.plotly_chart(fig_st, use_container_width=True)
            st.markdown("**Activity feeding this snapshot:**")
            st.write(f"- Coding lessons completed: {coding_done}/{len(ai_engine.HS_CODING_LESSONS)}")
            st.write(f"- STEM practice: {'Done' if stem_row and stem_row['status']=='Done' else 'Not yet completed'}")
            st.write(f"- Communication exercises completed: {comm_done}/{len(ai_engine.COMM_EXERCISES)}")

        # --- Course Recommendations --------------------------------------
        elif active == "hs_courses":
            st.subheader("Course Recommendations")
            st.caption("Courses matched to your strongest interest areas from the Career Quiz.")
            if latest:
                tag_scores_c = ai_engine.score_hs_quiz({i: t for i, t in enumerate(latest["interests"].split(","))})
            else:
                tag_scores_c = {}
            courses = db.get_courses()
            recs = ai_engine.recommend_courses_for_tags(tag_scores_c, courses)
            if not latest:
                st.info("Take the AI Career Quiz first for recommendations personalized to your interests — showing a general starter set for now.")
            for c in recs:
                st.markdown(f"**[{c['title']}]({c['link']})**")
                st.caption(f"{c['skill_tag']} · {c['level']}")

        # --- Progress Dashboard -------------------------------------------
        elif active == "hs_progressdash":
            st.subheader("Progress Dashboard")
            st.caption("Everything you've completed on TalentSphere Elevate, in one place.")
            xp_pd, level_pd, streak_pd = compute_hs_level(user["id"])
            c1, c2, c3 = st.columns(3)
            with c1: metric_card("Level", level_pd, f"{xp_pd} XP earned")
            with c2: metric_card("Streak", f"{streak_pd} day{'s' if streak_pd != 1 else ''}", "Distinct active days")
            with c3: metric_card("Tasks Done", f"{len([p for p in progress if p['status']=='Done'])}/{len(progress)}", "Across all tools")
            st.markdown("**All Activity**")
            if progress:
                pf1, pf2 = st.columns([2, 1])
                with pf1:
                    act_search = st.text_input("🔎 Search activity", key="hs_progress_search")
                with pf2:
                    status_opts = sorted({p["status"] for p in progress})
                    status_filter = st.multiselect("Status", status_opts, default=status_opts, key="hs_progress_status_f")
                filtered_progress = [
                    p for p in progress
                    if p["status"] in status_filter and act_search.strip().lower() in p["task_name"].lower()
                ]
                st.caption(f"Showing {len(filtered_progress)} of {len(progress)} activities")
                st.dataframe(pd.DataFrame(filtered_progress)[["task_name", "status", "updated_at"]],
                             use_container_width=True, hide_index=True)
            else:
                st.info("No activity yet — try the Career Quiz or Coding for Beginners to get started.")
            apt_hist_pd = db.get_user_history(user["id"], "aptitude_results")
            pers_hist_pd = db.get_user_history(user["id"], "personality_results")
            st.markdown("**Assessment History**")
            st.write(f"- Career quizzes taken: {len(quiz_history)}")
            st.write(f"- Aptitude tests taken: {len(apt_hist_pd)}")
            st.write(f"- Personality analyses taken: {len(pers_hist_pd)}")

        # --- Full Report (PDF download) ------------------------------------
        elif active == "hs_report":
            st.subheader("📄 Full Report")
            st.caption("A complete, downloadable summary of your profile, assessments, and progress.")
            profile_data_r = db.get_profile(user["id"]).get("data", {})
            apt_hist_r = db.get_user_history(user["id"], "aptitude_results")
            pers_hist_r = db.get_user_history(user["id"], "personality_results")
            goal_rows_r = [p for p in progress if not p["task_name"].startswith(("Roadmap:", "Coding:", "STEM ", "Communication:"))]
            coding_done_r = len([p for p in progress if p["task_name"].startswith("Coding:") and p["status"] == "Done"])
            stem_row_r = next((p for p in progress if p["task_name"] == "STEM Practice"), None)
            comm_done_r = len([p for p in progress if p["task_name"].startswith("Communication:") and p["status"] == "Done"])
            tag_scores_r = ai_engine.score_hs_quiz({i: t for i, t in enumerate(latest["interests"].split(","))}) if latest else {}
            snapshot_r = ai_engine.compute_hs_skill_snapshot(coding_done_r, 70 if (stem_row_r and stem_row_r["status"]=="Done") else 40, comm_done_r, tag_scores_r)
            top_careers_r = latest["recommended_careers"].split(",") if latest else []
            roadmap_r = {}
            if latest:
                courses_r = db.get_courses()
                for s in latest["recommended_skills"].split(","):
                    s = s.strip()
                    match_r = next((c for c in courses_r if c["skill_tag"].lower() == s.lower()), None)
                    roadmap_r[s] = [match_r["title"] if match_r else "Self-study recommended"]

            pdf_bytes = report.build_high_school_report(
                user, profile_data_r, latest, apt_hist_r, pers_hist_r, progress,
                goal_rows_r, badges, snapshot_r, top_careers_r, roadmap_r,
            )
            st.download_button("⬇️ Download Full Report (PDF)", data=pdf_bytes,
                                file_name=f"{user['name'].replace(' ', '_')}_TalentSphere_Report.pdf",
                                mime="application/pdf", type="primary")
            st.info("The report includes your profile, career quiz results, aptitude & personality scores, skill snapshot, roadmap, goals, and badges.")

    st.divider()
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">Skill Snapshot</div>', unsafe_allow_html=True)
        coding_done = len([p for p in progress if p["task_name"].startswith("Coding:") and p["status"] == "Done"])
        stem_row = next((p for p in progress if p["task_name"] == "STEM Practice"), None)
        stem_score_val = 70 if (stem_row and stem_row["status"] == "Done") else 40
        comm_done = len([p for p in progress if p["task_name"].startswith("Communication:") and p["status"] == "Done"])
        tag_scores = ai_engine.score_hs_quiz({i: t for i, t in enumerate(latest["interests"].split(","))}) if latest else {}
        snapshot = ai_engine.compute_hs_skill_snapshot(coding_done, stem_score_val, comm_done, tag_scores)
        df = pd.DataFrame({"Skill": list(snapshot.keys()), "Level": list(snapshot.values())})
        fig = px.bar(df, x="Skill", y="Level", color_discrete_sequence=["#2ca8a0"])
        fig.update_layout(showlegend=False, margin=dict(l=0, r=0, t=10, b=0), height=280)
        st.plotly_chart(fig, use_container_width=True)
    with col_b:
        st.markdown('<div class="section-title">AI Suggestions</div>', unsafe_allow_html=True)
        careers_txt = latest["recommended_careers"] if latest else "AI Engineer, Data Scientist, Software Developer"
        if llm_client.has_llm_key():
            with st.spinner("Personalizing your suggestions..."):
                ai_text = llm_client.chat(
                    "Write 2-3 short, encouraging sentences of career/study advice for a high school "
                    f"student whose recommended careers are: {careers_txt}. Keep it simple and specific.",
                    user, "high_school", [], build_profile_summary(user, "high_school"),
                )
            st.markdown(f'<div class="ai-box">{ai_text}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class="ai-box">
                Keep building on your strongest interest areas — consistency across a few weeks
                matters more than doing everything at once.<br><br>
                <b>Recommended careers:</b> {careers_txt}<br>
                <b>Tip:</b> Add an API key in the sidebar for suggestions personalized to your exact progress.
            </div>""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# College Student
# ---------------------------------------------------------------------------
def compute_college_badges(resume_hist, skill_hist, linkedin_analyzed=False):
    high_scorer = (resume_hist and resume_hist[0]["score"] >= 80) or (skill_hist and skill_hist[0]["readiness_score"] >= 80)
    chat_used = bool(st.session_state.get("chat_history_college"))
    return [
        ("📄", "Resume Scored", bool(resume_hist)),
        ("🧠", "Skill Assessed", bool(skill_hist)),
        ("🏆", "80%+ Scorer", bool(high_scorer)),
        ("🔗", "LinkedIn Analyzed", linkedin_analyzed),
        ("💬", "Study Buddy Chat", chat_used),
    ]


def college_dashboard(user):
    resume_hist = db.get_user_history(user["id"], "resume_scores")
    skill_hist = db.get_user_history(user["id"], "skill_assessments")
    progress = db.get_progress(user["id"])
    resume_score = resume_hist[0]["score"] if resume_hist else None
    readiness = skill_hist[0]["readiness_score"] if skill_hist else 70

    challenges_done = len([p for p in progress if p["task_name"].startswith("Coding Challenge:") and p["status"] == "Done"])
    total_challenges = len(ai_engine.CODING_CHALLENGES)
    coding_score = int(100 * challenges_done / total_challenges) if total_challenges else 0

    linkedin_latest = db.get_latest_linkedin_analysis(user["id"])
    badges = compute_college_badges(resume_hist, skill_hist, linkedin_analyzed=bool(linkedin_latest))
    badges_earned = len([b for b in badges if b[2]])

    banner("Placement Readiness Dashboard", f"Track your journey to a great placement, {user['name']}.")

    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Placement Readiness", f"{readiness}%", "Weighted by coding, resume, interview")
    with c2: metric_card("Resume Score", f"{resume_score}/100" if resume_score is not None else "Not yet scored", "ATS improvement target: 85+")
    with c3: metric_card("Coding Score", f"{coding_score}/100", f"{challenges_done}/{total_challenges} challenges passed")
    with c4: metric_card("Badges Earned", f"{badges_earned}/{len(badges)}", "From real activity below")

    st.markdown(f'<div class="quiz-step-label">PLACEMENT READINESS — {readiness}%</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{readiness}%;"></div></div>', unsafe_allow_html=True)

    badge_html = '<div class="badge-row">' + "".join(
        f'<div class="badge {"badge-earned" if earned else "badge-locked"}"><span class="icon">{icon}</span>{label}</div>'
        for icon, label, earned in badges
    ) + '</div>'
    st.markdown(badge_html, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Placement Toolkit</div>', unsafe_allow_html=True)
    tools = [
        ("Student Profile", "Edit your college, degree, and skill details.", "cg_profile"),
        ("Resume Upload", "Upload a PDF/DOCX resume for instant AI parsing.", "cg_resume_upload"),
        ("Coding Practice", "DSA, SQL, APIs, and debugging sets.", "cg_coding"),
        ("Resume Builder", "Create a clean ATS-friendly resume.", "cg_resume_build"),
        ("ATS Resume Checker", "Score keywords, formatting, and impact.", "cg_ats"),
        ("Mock Interview", "Multi-question practice with AI feedback per answer.", "cg_mock"),
        ("Technical Skill Quiz", "Graded quiz that auto-detects your skill gaps.", "cg_quiz"),
        ("Skill Gap Analysis", "Find missing skills for your target role.", "cg_gap"),
        ("LinkedIn Profile Analyzer", "Upload your LinkedIn PDF export for an instant profile audit.", "cg_linkedin"),
        ("Networking Tracker", "Log recruiter/alumni outreach and track responses.", "cg_network"),
        ("AI Project Ideas", "Generate portfolio-ready project briefs.", "cg_projects"),
        ("AI Study Buddy", "Chat with your AI mentor about placements.", "cg_chat"),
        ("Full Report", "Download a complete PDF placement report.", "cg_report"),
    ]
    cols = st.columns(4)
    for i, (title, desc, key) in enumerate(tools):
        with cols[i % 4]:
            toolkit_button(title, desc, key)

    active = st.session_state.active_tool
    if active in [t[2] for t in tools]:
        st.divider()
        close_tool_button()

        # --- Student Profile ---------------------------------------------
        if active == "cg_profile":
            st.subheader("Student Profile")
            existing = db.get_profile(user["id"]).get("data", {})
            with st.form("cg_profile_form"):
                col1, col2 = st.columns(2)
                with col1:
                    college_name = st.text_input("College Name", value=existing.get("college_name", ""))
                    degree = st.text_input("Degree", value=existing.get("degree", "B.Tech"))
                    department = st.text_input("Department", value=existing.get("department", "Computer Science"))
                    cgpa = st.number_input("CGPA", min_value=0.0, max_value=10.0, step=0.1,
                                            value=float(existing.get("cgpa", 7.5)))
                with col2:
                    skills_known = st.text_input("Skills Known (comma-separated)",
                                                  value=existing.get("skills_known", ""))
                    interested_role = st.selectbox("Interested Job Role",
                                                    list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()),
                                                    index=list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()).index(existing.get("interested_role"))
                                                    if existing.get("interested_role") in ai_engine.ROLE_SKILL_REQUIREMENTS else 0)
                if st.form_submit_button("💾 Save Profile", type="primary"):
                    db.save_profile(user["id"], "College", {
                        "college_name": college_name, "degree": degree, "department": department,
                        "cgpa": cgpa, "skills_known": skills_known, "interested_role": interested_role,
                    })
                    st.success("Profile saved!")
                    st.rerun()

        # --- Resume Upload (PDF/DOCX) --------------------------------------
        elif active == "cg_resume_upload":
            st.subheader("Resume Upload")
            st.caption("Upload a PDF or DOCX resume — TalentSphere parses it and scores it against your target role instantly.")
            target_role_u = st.selectbox("Target Role", list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()), key="cg_upload_role")
            uploaded = st.file_uploader("Upload resume", type=["pdf", "docx"])
            if uploaded is not None:
                if uploaded.size > 5 * 1024 * 1024:
                    st.error("File exceeds 5MB limit.")
                else:
                    with st.spinner("Parsing your resume..."):
                        text = ai_engine.extract_resume_text(uploaded.name, uploaded.read())
                    if not text.strip():
                        st.error("Couldn't extract text from this file — try a text-based PDF or DOCX.")
                    else:
                        db.save_resume_upload(user["id"], uploaded.name, text)
                        score, missing = ai_engine.analyze_resume_text(text, target_role_u)
                        db.save_resume_score(user["id"], score, missing)
                        st.success("Resume uploaded and analyzed!")
                        st.metric("Resume Score", f"{score}/100")
                        st.progress(score / 100)
                        st.write("Missing skills: " + (", ".join(missing) if missing else "None!"))
                        st.markdown("**Resume Improvement Suggestions**")
                        for s in ai_engine.resume_improvement_suggestions(text, missing):
                            st.markdown(f"- {s}")
                        if score >= 80:
                            st.balloons()
                        with st.expander("View extracted text"):
                            st.text(text[:3000])

        # --- ATS Resume Checker (paste text) + Improvement Suggestions ---
        elif active == "cg_ats":
            st.subheader("ATS Resume Checker")
            st.caption("Prefer to upload a file instead? Use the Resume Upload tool above.")
            target_role = st.selectbox("Target Role", list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()))
            resume_text = st.text_area("Paste your resume text", height=180)
            if st.button("Analyze Resume"):
                if resume_text.strip():
                    score, missing = ai_engine.analyze_resume_text(resume_text, target_role)
                    db.save_resume_score(user["id"], score, missing)
                    st.metric("Resume Score", f"{score}/100")
                    st.progress(score / 100)
                    st.write("Missing skills: " + (", ".join(missing) if missing else "None!"))
                    st.markdown("**Resume Improvement Suggestions**")
                    for s in ai_engine.resume_improvement_suggestions(resume_text, missing):
                        st.markdown(f"- {s}")
                    if score >= 80:
                        st.balloons()
                else:
                    st.warning("Paste your resume text first.")
        elif active == "cg_quiz":

            st.subheader("Technical Skill Quiz")
            target_role_q = st.selectbox("Quiz focus role", list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()), key="cg_quiz_role")
            questions, qv = get_quiz_questions(
                "cg_quiz_qs", llm_client.generate_tech_quiz, ai_engine.TECH_QUIZ_QUESTIONS,
                gen_args=(target_role_q,),
            )
            step_key, results_key, checked_key = "cg_quiz_step", "cg_quiz_results", "cg_quiz_checked"
            if step_key not in st.session_state or st.session_state.get("cg_quiz_qv") != qv:
                st.session_state[step_key] = 0
                st.session_state[results_key] = {}
                st.session_state[checked_key] = False
                st.session_state["cg_quiz_qv"] = qv

            step = st.session_state[step_key]
            total = len(questions)
            pct_done = int(100 * step / total) if total else 0
            st.markdown(f'<div class="quiz-step-label">QUESTION {min(step + 1, total)} OF {total}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{pct_done}%;"></div></div>', unsafe_allow_html=True)

            if step < total:
                q = questions[step]
                choice = st.radio(q["question"], q["options"], key=f"cgq_radio_{qv}_{step}", index=None)
                if not st.session_state[checked_key]:
                    if st.button("Check Answer", type="primary", key=f"cgq_check_{qv}_{step}"):
                        if choice is None:
                            st.warning("Pick an answer first.")
                        else:
                            correct = choice == q["answer"]
                            st.session_state[results_key][q["id"]] = (choice, correct, q["skill"])
                            st.session_state[checked_key] = True
                            st.rerun()
                else:
                    chosen, correct, skill = st.session_state[results_key][q["id"]]
                    if correct:
                        st.success(f"✅ Correct! Solid grasp of {skill}.")
                    else:
                        st.error(f"❌ Not quite — the correct answer is **{q['answer']}** ({skill}).")
                    if st.button("Next Question →", type="primary", key=f"cgq_next_{qv}_{step}"):
                        st.session_state[step_key] += 1
                        st.session_state[checked_key] = False
                        st.rerun()
            else:
                answers = {qid: val[0] for qid, val in st.session_state[results_key].items()}
                known, missing, score_pct = ai_engine.score_tech_quiz(answers, questions)
                db.save_skill_assessment(user["id"], target_role_q, known, missing, score_pct)
                st.metric("Quiz Score", f"{score_pct}%")
                if score_pct >= 80:
                    st.balloons()
                st.write("Skills you've demonstrated: " + (", ".join(known) or "None yet"))
                st.write("Skills to brush up on: " + (", ".join(missing) or "None - great job!"))
                if missing:
                    st.markdown("**Suggested Roadmap**")
                    for rmap in ai_engine.generate_learning_roadmap(missing, db.get_courses()):
                        st.markdown(f"""<div class="roadmap-item">Week {rmap['week']}: {rmap['skill']} → {rmap['course_title']}</div>""", unsafe_allow_html=True)
                if st.button("🔁 Try Again"):
                    st.session_state[step_key] = 0
                    st.session_state[results_key] = {}
                    st.session_state[checked_key] = False
                    st.rerun()
        elif active == "cg_gap":
            st.subheader("Skill Gap Analysis")
            target_role = st.selectbox("Target Role", list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()), key="cg_gap_role")
            known = st.multiselect("Skills you know", sorted({s for v in ai_engine.ROLE_SKILL_REQUIREMENTS.values() for s in v}))
            if st.button("Analyze"):
                matched, missing, r = ai_engine.analyze_skill_gap(target_role, known)
                db.save_skill_assessment(user["id"], target_role, known, missing, r)
                st.metric("Placement Readiness", f"{r}%")
                st.write("Matched: " + (", ".join(matched) or "None yet"))
                st.write("Missing: " + (", ".join(missing) or "None - ready!"))
                if missing:
                    st.markdown("**Four-Week Learning Plan**")
                    for rmap in ai_engine.generate_learning_roadmap(missing, db.get_courses()):
                        st.markdown(f"""<div class="roadmap-item">Week {rmap['week']}: {rmap['skill']} → {rmap['course_title']}</div>""", unsafe_allow_html=True)
        elif active == "cg_resume_build":
            st.subheader("Resume Builder")
            st.caption("Fill this in and I'll assemble a clean, ATS-friendly draft you can copy and score.")
            rb_name = st.text_input("Full Name", value=user["name"])
            rb_role = st.selectbox("Target Role", list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()), key="rb_role")
            rb_education = st.text_input("Education (e.g. B.Tech Computer Science, XYZ University, 2026)")
            rb_skills = st.multiselect("Skills", sorted({s for v in ai_engine.ROLE_SKILL_REQUIREMENTS.values() for s in v}))
            st.write("**Projects / Experience** (one per line, start each with an action verb)")
            rb_bullets = st.text_area(
                "e.g. Built a REST API in Flask that served 500+ daily requests",
                height=120,
            )
            if st.button("Generate Draft", type="primary"):
                bullet_lines = [f"- {line.strip()}" for line in rb_bullets.split("\n") if line.strip()]
                draft = (
                    f"{rb_name}\n"
                    f"Target Role: {rb_role}\n\n"
                    f"EDUCATION\n{rb_education or '[add your education]'}\n\n"
                    f"SKILLS\n{', '.join(rb_skills) if rb_skills else '[add your skills]'}\n\n"
                    f"PROJECTS / EXPERIENCE\n" + ("\n".join(bullet_lines) if bullet_lines else "[add at least one bullet]")
                )
                st.session_state["cg_resume_draft"] = draft
            if st.session_state.get("cg_resume_draft"):
                st.text_area("Your draft (copy this)", value=st.session_state["cg_resume_draft"], height=260)
                if st.button("Score This Draft with the ATS Checker"):
                    score, missing = ai_engine.analyze_resume_text(st.session_state["cg_resume_draft"], rb_role)
                    db.save_resume_score(user["id"], score, missing)
                    st.metric("Resume Score", f"{score}/100")
                    st.progress(score / 100)
                    st.write("Missing skills: " + (", ".join(missing) if missing else "None!"))
                    if score >= 80:
                        st.balloons()
        elif active == "cg_coding":
            st.subheader("Coding Practice")
            st.caption("Real DSA warm-ups — your code runs against actual test cases.")
            titles = [c["title"] for c in ai_engine.CODING_CHALLENGES]
            chosen_title = st.selectbox("Challenge", titles, key="cg_challenge_select")
            challenge = next(c for c in ai_engine.CODING_CHALLENGES if c["title"] == chosen_title)
            st.info(challenge["prompt"])
            code = st.text_area("Your solution", value=challenge["starter"], height=160, key=f"cg_code_{challenge['id']}")
            if st.button("Run Tests", type="primary"):
                results, error = ai_engine.run_coding_challenge(code, challenge)
                if error:
                    st.error(error)
                else:
                    passed = sum(1 for r in results if r[3])
                    total = len(results)
                    db.add_or_update_task(user["id"], f"Coding Challenge: {challenge['title']}",
                                           "Done" if passed == total else "In Progress")
                    for args, expected, actual, ok in results:
                        icon = "✅" if ok else "❌"
                        st.write(f"{icon} `solve{args}` → expected `{expected}`, got `{actual}`")
                    if passed == total:
                        st.success(f"All {total} tests passed! 🎉")
                        st.balloons()
                    else:
                        st.warning(f"{passed}/{total} tests passed — keep iterating.")
        elif active == "cg_mock":
            st.subheader("Mock Interview")
            st.caption("A multi-question interview practice session — get AI feedback after each answer, plus an overall summary at the end.")
            role_for_interview = st.selectbox("Target Role", list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()), key="cg_mock_role")
            questions_mi = ai_engine.get_mock_interview_questions(role_for_interview)

            step_key, log_key = "cg_mi_step", "cg_mi_log"
            if step_key not in st.session_state or st.session_state.get("cg_mi_role") != role_for_interview:
                st.session_state[step_key] = 0
                st.session_state[log_key] = []
                st.session_state["cg_mi_role"] = role_for_interview

            step = st.session_state[step_key]
            total = len(questions_mi)
            pct_done = int(100 * step / total) if total else 0
            st.markdown(f'<div class="quiz-step-label">QUESTION {min(step + 1, total)} OF {total}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{pct_done}%;"></div></div>', unsafe_allow_html=True)

            if step < total:
                q_mi = questions_mi[step]
                st.write(f"**{q_mi}**")
                ans_mi = st.text_area("Your answer", key=f"cg_mi_ans_{step}", height=120)
                if st.button("Submit Answer →", type="primary", key=f"cg_mi_submit_{step}"):
                    if not ans_mi.strip():
                        st.warning("Write an answer first.")
                    else:
                        if llm_client.has_llm_key():
                            with st.spinner("Getting AI feedback..."):
                                feedback_mi = llm_client.chat(
                                    f"Interview question: '{q_mi}'. Candidate's answer: '{ans_mi}'. Give brief, "
                                    "constructive feedback (2-3 sentences) on accuracy and clarity, plus one "
                                    "concrete tip. End with a line 'SCORE: N' where N is 0-100.",
                                    user, "college", [], build_profile_summary(user, "college"),
                                )
                            score_match = re.search(r"SCORE:\s*(\d+)", feedback_mi)
                            score_mi = int(score_match.group(1)) if score_match else 70
                            feedback_clean = re.sub(r"SCORE:\s*\d+", "", feedback_mi).strip()
                        else:
                            feedback_clean, score_mi = ai_engine.offline_interview_feedback(q_mi, ans_mi)
                        st.session_state[log_key].append({"question": q_mi, "answer": ans_mi,
                                                            "feedback": feedback_clean, "score": score_mi})
                        st.session_state[step_key] += 1
                        st.rerun()
            else:
                log = st.session_state[log_key]
                overall_score_mi = ai_engine.summarize_interview_session(log)
                st.metric("Overall Interview Score", f"{overall_score_mi}%")
                if overall_score_mi >= 75:
                    st.balloons()
                for i, entry in enumerate(log, 1):
                    with st.expander(f"Q{i}: {entry['question']}"):
                        st.write(f"**Your answer:** {entry['answer']}")
                        st.info(f"**AI Feedback:** {entry['feedback']} (Score: {entry['score']}%)")

                if llm_client.has_llm_key():
                    with st.spinner("Preparing overall summary..."):
                        overall_feedback_mi = llm_client.chat(
                            f"A candidate for '{role_for_interview}' completed a {total}-question mock "
                            f"interview with an average score of {overall_score_mi}%. Write 2-3 sentences "
                            "of overall, encouraging feedback on their interview readiness.",
                            user, "college", [], build_profile_summary(user, "college"),
                        )
                else:
                    overall_feedback_mi = (
                        f"Completed a {total}-question mock interview for {role_for_interview} with an "
                        f"average score of {overall_score_mi}%. Keep practicing with concrete examples in every answer."
                    )
                st.success(overall_feedback_mi)
                db.save_interview_session(user["id"], role_for_interview, log, overall_feedback_mi, overall_score_mi)
                db.add_or_update_task(user["id"], "Mock Interviews", "Done" if overall_score_mi >= 60 else "In Progress")
                if st.button("🔁 Start New Session"):
                    st.session_state[step_key] = 0
                    st.session_state[log_key] = []
                    st.rerun()

        elif active == "cg_projects":
            st.subheader("AI Project Ideas")
            st.write("- Build a resume-parser web app\n- Create a placement-readiness dashboard (like this one!)\n- Automate LinkedIn profile scoring")
        elif active == "cg_chat":
            st.subheader("AI Study Buddy")
            simple_ai_mentor_chat("college", user)

        # --- LinkedIn Profile Analyzer ---------------------------------------
        elif active == "cg_linkedin":
            st.subheader("LinkedIn Profile Analyzer")
            st.caption(
                "On your LinkedIn profile: click **More → Save to PDF**, then upload that file here. "
                "TalentSphere checks it for completeness and scores it against your target role — nothing is posted or shared."
            )
            target_role_li = st.selectbox("Target Role", list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()), key="cg_li_role")
            uploaded_li = st.file_uploader("Upload LinkedIn PDF export", type=["pdf"], key="cg_li_upload")

            if uploaded_li is not None:
                if uploaded_li.size > 5 * 1024 * 1024:
                    st.error("File exceeds 5MB limit.")
                else:
                    with st.spinner("Reading your LinkedIn export..."):
                        li_text = ai_engine.extract_resume_text(uploaded_li.name, uploaded_li.read())
                    if not li_text.strip():
                        st.error("Couldn't extract text from this file — make sure it's the text-based PDF LinkedIn generates via 'Save to PDF' (not a screenshot).")
                    else:
                        result_li = ai_engine.analyze_linkedin_profile(li_text, target_role_li)
                        db.save_linkedin_analysis(user["id"], uploaded_li.name, target_role_li, result_li)
                        db.add_or_update_task(user["id"], "LinkedIn Profile Analyzed", "Done")
                        st.success("Profile analyzed!")

                        lc1, lc2, lc3 = st.columns(3)
                        with lc1: st.metric("Overall Score", f"{result_li['overall_score']}/100")
                        with lc2: st.metric("Completeness", f"{result_li['completeness_score']}%")
                        with lc3: st.metric("Keyword Match", f"{result_li['keyword_score']}/100")
                        st.progress(result_li["overall_score"] / 100)

                        st.markdown("**Section Checklist**")
                        for key, label, _ in ai_engine.LINKEDIN_SECTION_CHECKLIST:
                            present = result_li["sections"].get(key)
                            st.markdown(f"{'✅' if present else '❌'} {label}")

                        st.markdown("**Missing keywords for your target role**")
                        st.write(", ".join(result_li["missing_skills"]) if result_li["missing_skills"] else "None — great keyword coverage!")

                        st.markdown("**Suggestions to strengthen your profile**")
                        for s in result_li["suggestions"]:
                            st.markdown(f"- {s}")

                        if result_li["overall_score"] >= 80:
                            st.balloons()
                        with st.expander("View extracted text"):
                            st.text(li_text[:3000])
            else:
                latest_li = db.get_latest_linkedin_analysis(user["id"])
                if latest_li:
                    st.markdown(f"**Last analyzed:** {latest_li['filename']} for *{latest_li['target_role']}* — score **{latest_li['overall_score']}/100**")
                    st.caption("Upload a new export any time to re-score after updating your profile.")

        # --- Networking Tracker -----------------------------------------------
        elif active == "cg_network":
            st.subheader("Networking Tracker")
            st.caption("Log recruiters, alumni, or referrals you've reached out to, and track where each conversation stands.")

            with st.form("cg_network_add_form", clear_on_submit=True):
                nc1, nc2 = st.columns(2)
                with nc1:
                    contact_name = st.text_input("Name")
                    contact_company = st.text_input("Company")
                with nc2:
                    contact_role = st.text_input("Their Role (e.g. 'SDE Recruiter')")
                    contact_status = st.selectbox("Status", ["Not Contacted", "Messaged", "Responded", "Interview Scheduled", "Offer"])
                contact_notes = st.text_area("Notes", height=70, placeholder="How you connected, what you asked, follow-up plan...")
                if st.form_submit_button("➕ Add Contact", type="primary"):
                    if contact_name.strip():
                        db.add_network_contact(user["id"], contact_name.strip(), contact_company.strip(),
                                                contact_role.strip(), contact_status, contact_notes.strip())
                        db.add_or_update_task(user["id"], "Networking Outreach", "In Progress")
                        st.success(f"Added {contact_name}.")
                        st.rerun()
                    else:
                        st.warning("Enter at least a name.")

            contacts = db.get_network_contacts(user["id"])
            if contacts:
                responded = len([c for c in contacts if c["status"] in ("Responded", "Interview Scheduled", "Offer")])
                response_rate = int(100 * responded / len(contacts))
                st.markdown(f'<div class="quiz-step-label">RESPONSE RATE — {responded}/{len(contacts)} ({response_rate}%)</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{response_rate}%;"></div></div>', unsafe_allow_html=True)
                st.divider()

                status_options = ["Not Contacted", "Messaged", "Responded", "Interview Scheduled", "Offer"]
                for c in contacts:
                    cc1, cc2, cc3 = st.columns([3, 2, 1])
                    with cc1:
                        st.markdown(f"**{c['name']}**" + (f" — {c['role_title']}" if c["role_title"] else ""))
                        st.caption(c["company"] or "No company noted")
                        if c["notes"]:
                            st.caption(c["notes"])
                    with cc2:
                        new_status = st.selectbox("Status", status_options, index=status_options.index(c["status"]),
                                                   key=f"cg_net_status_{c['id']}", label_visibility="collapsed")
                        if new_status != c["status"]:
                            db.update_network_contact_status(c["id"], new_status)
                            st.rerun()
                    with cc3:
                        if st.button("🗑️ Remove", key=f"cg_net_del_{c['id']}"):
                            db.delete_network_contact(c["id"])
                            st.rerun()
                    st.divider()
                if responded and responded / len(contacts) >= 0.8:
                    st.balloons()
            else:
                st.info("No contacts logged yet — add your first outreach above.")

        # --- Full Report (PDF download) --------------------------------------
        elif active == "cg_report":
            st.subheader("📄 Full Report")
            st.caption("A complete, downloadable summary of your profile, scores, and recommendations.")
            profile_data_r = db.get_profile(user["id"]).get("data", {})
            interview_hist_r = db.get_user_history(user["id"], "interview_sessions")
            linkedin_r = db.get_latest_linkedin_analysis(user["id"])
            network_contacts_r = db.get_network_contacts(user["id"])
            coding_progress_r = [p for p in progress if p["task_name"].startswith("Coding Challenge:")]

            pdf_bytes = report.build_college_report(
                user, profile_data_r, resume_hist, skill_hist, coding_progress_r,
                interview_hist_r, linkedin_r, network_contacts_r, readiness,
            )
            st.download_button("⬇️ Download Full Report (PDF)", data=pdf_bytes,
                                file_name=f"{user['name'].replace(' ', '_')}_TalentSphere_Report.pdf",
                                mime="application/pdf", type="primary")
            st.info("The report includes your profile, resume/ATS score, skill gap analysis, coding progress, mock interview feedback, LinkedIn profile score, and networking outreach summary.")

    st.divider()
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-title">Skill Gap Analysis</div>', unsafe_allow_html=True)
        missing = skill_hist[0]["missing_skills"].split(",") if skill_hist else ["SQL", "Git", "APIs", "OOP"]
        df = pd.DataFrame({"Skill": missing[:4], "Gap": [80, 65, 55, 40][:len(missing[:4])]})
        fig = px.bar(df, x="Skill", y="Gap", color_discrete_sequence=["#2ca8a0"])
        fig.update_layout(showlegend=False, margin=dict(l=0, r=0, t=10, b=0), height=280)
        st.plotly_chart(fig, use_container_width=True)
    with col_b:
        st.markdown('<div class="section-title">Four-Week AI Learning Plan</div>', unsafe_allow_html=True)
        for i, s in enumerate(missing[:4], 1):
            st.markdown(f'<div class="roadmap-item">Week {i}: {s}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Working Professional
# ---------------------------------------------------------------------------
def professional_dashboard(user):
    profile = db.get_profile(user["id"]).get("data", {})
    skill_hist = db.get_user_history(user["id"], "skill_assessments")
    progress = db.get_progress(user["id"])
    pro_skill_latest = db.get_latest_pro_skill_assessment(user["id"])
    promotion_latest = db.get_latest_promotion_readiness(user["id"])
    leadership_latest = db.get_latest_leadership_evaluation(user["id"])

    readiness = promotion_latest["overall_score"] if promotion_latest else (skill_hist[0]["readiness_score"] if skill_hist else 70)
    current_track = profile.get("current_role") or (skill_hist[0]["role_target"] if skill_hist else "Not yet assessed")

    banner("Professional Growth Dashboard", f"Plan your next career move, {user['name']}.")

    c1, c2, c3 = st.columns(3)
    with c1: metric_card("Promotion Readiness", f"{readiness}%", "Based on leadership and role fit")
    with c2: metric_card("Current Track", current_track, "From your profile / latest assessment")
    with c3: metric_card("Experience", f"{profile.get('experience_years', 0) or 0} yrs", "From your Professional Profile")

    st.markdown('<div class="section-title">Professional Toolkit</div>', unsafe_allow_html=True)
    tools = [
        ("Professional Profile", "Your role, experience, skills, and career goal.", "pr_profile"),
        ("AI Skill Assessment", "Rate yourself across 5 core skill areas.", "pr_skill"),
        ("Career Suggestions", "Ranked next roles based on your skill profile.", "pr_career"),
        ("Promotion Readiness", "Technical, leadership, communication, and team fit.", "pr_promotion"),
        ("Salary Insights", "Compare your salary to the market and estimate growth.", "pr_salary"),
        ("Industry Trends", "Track cloud, AI, architecture, and automation.", "pr_trends"),
        ("Certification Suggestions", "Prioritize credentials with career value.", "pr_certs"),
        ("Leadership Evaluation", "Rate your coordination, mentoring, and ownership.", "pr_leadership"),
        ("Advanced Job Matching", "Roles matched to skills, experience, and certifications.", "pr_jobmatch"),
        ("AI Growth Report", "Current role, next role, readiness, and salary growth.", "pr_growth"),
        ("90-Day Action Plan", "A 3-month roadmap built from your skill gaps.", "pr_plan"),
        ("Leadership Scenario Quiz", "Judgment-based quiz on real work scenarios.", "pr_scenario"),
        ("Career Switching", "Plan a switch with risk and skill gaps.", "pr_switch"),
        ("Full Report", "Download a complete PDF growth report.", "pr_report"),
    ]
    cols = st.columns(4)
    for i, (title, desc, key) in enumerate(tools):
        with cols[i % 4]:
            toolkit_button(title, desc, key)

    active = st.session_state.active_tool
    if active in [t[2] for t in tools]:
        st.divider()
        close_tool_button()

        # --- Professional Profile ------------------------------------------
        if active == "pr_profile":
            st.subheader("Professional Profile")
            with st.form("pr_profile_form"):
                col1, col2 = st.columns(2)
                with col1:
                    current_role_p = st.text_input("Current Role", value=profile.get("current_role", ""))
                    experience_years_p = st.number_input("Years of Experience", min_value=0.0, max_value=40.0,
                                                           step=0.5, value=float(profile.get("experience_years", 2) or 2))
                    career_goal_p = st.text_input("Career Goal", value=profile.get("career_goal", ""))
                with col2:
                    skills_known_p = st.text_input("Skills (comma-separated)", value=profile.get("skills_known", ""))
                    certifications_p = st.text_input("Certifications (comma-separated)", value=profile.get("certifications", ""))
                if st.form_submit_button("💾 Save Profile", type="primary"):
                    db.save_profile(user["id"], "Professional", {
                        "current_role": current_role_p, "experience_years": experience_years_p,
                        "career_goal": career_goal_p, "skills_known": skills_known_p,
                        "certifications": certifications_p,
                    })
                    st.success("Profile saved!")
                    st.rerun()

        # --- AI Skill Assessment ---------------------------------------------
        elif active == "pr_skill":
            st.subheader("AI Skill Assessment")
            st.caption("Rate your current proficiency (0-100) in each core area — this drives your Career Suggestions, Current Track, and Growth Report.")
            prior_scores = pro_skill_latest["category_scores"] if pro_skill_latest else {}
            cat_scores = {}
            sc1, sc2 = st.columns(2)
            for i, cat in enumerate(ai_engine.PRO_SKILL_CATEGORIES):
                col = sc1 if i % 2 == 0 else sc2
                with col:
                    cat_scores[cat] = st.slider(cat, 0, 100, value=int(prior_scores.get(cat, 50)), key=f"pr_skill_{cat}")
            if st.button("Run Assessment", type="primary"):
                overall = ai_engine.score_pro_skill_assessment(cat_scores)
                db.save_pro_skill_assessment(user["id"], cat_scores, overall)
                known = ai_engine.known_skills_from_categories(cat_scores)
                role = ai_engine.best_fit_role(cat_scores)
                matched, missing, r = ai_engine.analyze_skill_gap(role, known)
                db.save_skill_assessment(user["id"], role, known, missing, r)
                st.success("Assessment saved — your dashboard metrics are now updated.")
                st.metric("Overall Skill Score", f"{overall}/100")
                st.write(f"Best-fit next role: **{role}** (~{r}% ready)")
                st.write("Skills to build: " + (", ".join(missing) or "None — strong fit!"))
                if overall >= 80:
                    st.balloons()

        # --- Career Suggestions -----------------------------------------------
        elif active == "pr_career":
            st.subheader("Career Suggestions")
            if not pro_skill_latest:
                st.info("Run the AI Skill Assessment first for personalized suggestions — showing a general ranking for now.")
            cat_scores_c = pro_skill_latest["category_scores"] if pro_skill_latest else {c: 50 for c in ai_engine.PRO_SKILL_CATEGORIES}
            ranked = ai_engine.suggest_career_paths(cat_scores_c)
            for role, fit in ranked:
                st.markdown(f"**{role}** — {fit}% fit")
                st.progress(min(max(fit, 0), 100) / 100)
                st.caption("Key skills: " + ", ".join(ai_engine.ROLE_SKILL_REQUIREMENTS.get(role, [])))
                st.divider()

        # --- Promotion Readiness -----------------------------------------------
        elif active == "pr_promotion":
            st.subheader("Promotion Readiness")
            st.caption("Rate yourself 0-100 across the four factors that most influence promotion decisions.")
            pp = promotion_latest or {}
            technical_p = st.slider("Technical Skills", 0, 100, value=int(pp.get("technical", 70)), key="pr_promo_tech")
            leadership_p = st.slider("Leadership", 0, 100, value=int(pp.get("leadership", 60)), key="pr_promo_lead")
            communication_p = st.slider("Communication", 0, 100, value=int(pp.get("communication", 65)), key="pr_promo_comm")
            team_p = st.slider("Team Contribution", 0, 100, value=int(pp.get("team_contribution", 65)), key="pr_promo_team")
            if st.button("Calculate Promotion Readiness", type="primary"):
                overall_p = ai_engine.score_promotion_readiness(technical_p, leadership_p, communication_p, team_p)
                db.save_promotion_readiness(user["id"], technical_p, leadership_p, communication_p, team_p, overall_p)
                st.metric("Promotion Readiness", f"{overall_p}%")
                st.progress(overall_p / 100)
                st.caption("This now drives the Promotion Readiness metric at the top of your dashboard.")
                if overall_p >= 80:
                    st.balloons()

        # --- Salary Insights -----------------------------------------------
        elif active == "pr_salary":
            st.subheader("Salary Insights")
            target_role_sal = st.selectbox("Target Role", list(ai_engine.SALARY_BENCHMARKS.keys()), key="pr_salary_role")
            current_salary_sal = st.number_input("Current Salary (LPA, INR)", min_value=0.0, step=0.5, value=10.0, key="pr_salary_current")
            if st.button("Get Salary Insight", type="primary"):
                readiness_for_calc = promotion_latest["overall_score"] if promotion_latest else readiness
                result_sal = ai_engine.salary_insight(current_salary_sal, target_role_sal, readiness_for_calc)
                db.save_salary_insight(user["id"], current_salary_sal, target_role_sal, result_sal["market_average"],
                                        result_sal["expected_salary"], result_sal["growth_pct"])
                sc1, sc2, sc3 = st.columns(3)
                with sc1: st.metric("Current Salary", f"₹{current_salary_sal} LPA")
                with sc2: st.metric("Market Average", f"₹{result_sal['market_average']} LPA")
                with sc3: st.metric("Expected Growth", f"{result_sal['growth_pct']}%")
                st.caption(f"Market range for {target_role_sal}: ₹{result_sal['market_range'][0]}–{result_sal['market_range'][1]} LPA. "
                           f"Realistically achievable salary: ₹{result_sal['expected_salary']} LPA.")

        # --- Industry Trends -----------------------------------------------
        elif active == "pr_trends":
            st.subheader("Industry Trend Dashboard")
            trend_data = pd.DataFrame({
                "Skill": ["AWS", "Docker", "Kubernetes", "Microservices", "System Design"],
                "Demand Index": [92, 87, 85, 81, 90],
            })
            tf1, tf2 = st.columns([2, 1])
            with tf1:
                skill_focus = st.multiselect(
                    "Focus on skills", list(trend_data["Skill"]),
                    default=list(trend_data["Skill"]), key="pr_trend_skill_f",
                )
            with tf2:
                min_demand = st.slider("Minimum demand index", 0, 100, 0, key="pr_trend_min_demand")
            view_trend = trend_data[trend_data["Skill"].isin(skill_focus) & (trend_data["Demand Index"] >= min_demand)]
            if view_trend.empty:
                st.info("No skills match this filter — widen the demand threshold or add skills back.")
            else:
                fig = px.bar(view_trend.sort_values("Demand Index"), x="Demand Index", y="Skill",
                              orientation="h", color="Demand Index",
                              color_continuous_scale=["#c8ece8", "#2ca8a0"])
                fig.update_layout(coloraxis_showscale=False, margin=dict(l=0, r=0, t=10, b=0), height=280)
                st.plotly_chart(fig, use_container_width=True)

        # --- Certification Suggestions ---------------------------------------
        elif active == "pr_certs":
            st.subheader("Certification Suggestions")
            target_role = st.selectbox("Target Role", list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys()), key="pr_cert_role")
            for c_ in ai_engine.recommend_certifications(target_role):
                st.markdown(f"- {c_}")

        # --- Leadership Evaluation ---------------------------------------------
        elif active == "pr_leadership":
            st.subheader("Leadership Evaluation")
            st.caption("Self-rate 0-100 on each leadership dimension.")
            lp = leadership_latest or {}
            key_map = {"Team Coordination": "team_coordination", "Mentoring": "mentoring",
                       "Decision Making": "decision_making", "Project Ownership": "project_ownership"}
            ratings = {}
            for dim in ai_engine.LEADERSHIP_EVAL_DIMENSIONS:
                ratings[dim] = st.slider(dim, 0, 100, value=int(lp.get(key_map[dim], 60)), key=f"pr_lead_{dim}")
            if st.button("Evaluate Leadership", type="primary"):
                overall_l = ai_engine.score_leadership_evaluation(ratings)
                db.save_leadership_evaluation(
                    user["id"], ratings["Team Coordination"], ratings["Mentoring"],
                    ratings["Decision Making"], ratings["Project Ownership"], overall_l,
                )
                st.metric("Leadership Score", f"{overall_l}/100")
                st.progress(overall_l / 100)
                if overall_l >= 80:
                    st.balloons()

        # --- Advanced Job Matching ---------------------------------------------
        elif active == "pr_jobmatch":
            st.subheader("Advanced Job Matching")
            st.caption("Matches weigh skill overlap, certifications, and years of experience — not just keywords.")
            known_skills_pj = [s.strip() for s in profile.get("skills_known", "").split(",") if s.strip()]
            if pro_skill_latest:
                known_skills_pj += ai_engine.known_skills_from_categories(pro_skill_latest["category_scores"])
            certifications_pj = [s.strip() for s in profile.get("certifications", "").split(",") if s.strip()]
            experience_pj = float(profile.get("experience_years", 0) or 0)
            if not known_skills_pj:
                st.info("Add your skills in Professional Profile, or run the AI Skill Assessment, for personalized matches — showing general listings for now.")
            listings_pj = db.get_job_listings(target_category="Professional", listing_type="Job")
            matches_pj = ai_engine.match_job_listings_advanced(known_skills_pj, certifications_pj, experience_pj, listings_pj)

            fj1, fj2 = st.columns([2, 1])
            with fj1:
                search_pj = st.text_input("🔎 Search title or company", key="pr_job_search")
            with fj2:
                min_match_pj = st.slider("Minimum match %", 0, 100, 0, key="pr_job_min_match")
            matches_pj = [
                (l, s) for l, s in matches_pj
                if s >= min_match_pj and (search_pj.strip().lower() in l["title"].lower() or search_pj.strip().lower() in l["company"].lower())
            ]
            st.caption(f"{len(matches_pj)} role{'s' if len(matches_pj) != 1 else ''} match your filters")
            for listing, score in matches_pj:
                st.markdown(f"**{listing['title']}** — {listing['company']} ({listing['location']}) — {score}% match")
                st.progress(score / 100)
                st.caption(listing["description"])
                st.markdown(f"[Apply / Learn more]({listing['link']})")
                st.divider()
            if not matches_pj:
                st.info("No roles match your current filters — try widening the range.")

        # --- AI Growth Report ---------------------------------------------
        elif active == "pr_growth":
            st.subheader("AI Growth Report")
            cat_scores_g = pro_skill_latest["category_scores"] if pro_skill_latest else {c: 50 for c in ai_engine.PRO_SKILL_CATEGORIES}
            career_sugg_g = ai_engine.suggest_career_paths(cat_scores_g)
            salary_g = db.get_latest_salary_insight(user["id"])
            missing_g = skill_hist[0]["missing_skills"].split(",") if skill_hist and skill_hist[0]["missing_skills"] else []
            growth_g = ai_engine.build_growth_report(
                current_track, readiness, salary_g["growth_pct"] if salary_g else 0, missing_g, career_sugg_g,
            )
            gc1, gc2, gc3, gc4 = st.columns(4)
            with gc1: st.metric("Current Role", growth_g["current_role"])
            with gc2: st.metric("Next Best Role", growth_g["next_best_role"])
            with gc3: st.metric("Promotion Ready", f"{growth_g['promotion_ready_pct']}%")
            with gc4: st.metric("Salary Growth", f"{growth_g['salary_growth_pct']}%")
            st.markdown("**Improvement Areas**")
            for area in growth_g["improvement_areas"]:
                st.markdown(f"- {area}")
            if llm_client.has_llm_key():
                with st.spinner("Getting a growth narrative..."):
                    narrative = llm_client.chat(
                        f"A working professional currently in '{growth_g['current_role']}' is targeting "
                        f"'{growth_g['next_best_role']}'. Promotion readiness is {growth_g['promotion_ready_pct']}%, "
                        f"expected salary growth is {growth_g['salary_growth_pct']}%, and improvement areas are "
                        f"{growth_g['improvement_areas']}. Write 2-3 encouraging, specific sentences on how to close the gap.",
                        user, "professional", [], build_profile_summary(user, "professional"),
                    )
                st.info(narrative)

        # --- 90-Day Action Plan ---------------------------------------------
        elif active == "pr_plan":
            st.subheader("90-Day Action Plan")
            missing_p2 = skill_hist[0]["missing_skills"].split(",") if skill_hist and skill_hist[0]["missing_skills"] else []
            plan_p2 = ai_engine.generate_90_day_plan([m for m in missing_p2 if m.strip()])
            done_count, total_count = 0, 0
            for month in (1, 2, 3):
                st.markdown(f"**Month {month}**")
                for skill in plan_p2[month]:
                    task_name = f"90-Day Plan: Month {month} - {skill}"
                    existing_status = next((p["status"] for p in progress if p["task_name"] == task_name), "Pending")
                    total_count += 1
                    checked = st.checkbox(skill, value=(existing_status == "Done"), key=f"pr_plan_{month}_{skill}")
                    new_status = "Done" if checked else "Pending"
                    if checked:
                        done_count += 1
                    if new_status != existing_status:
                        db.add_or_update_task(user["id"], task_name, new_status)
            if total_count:
                pct_p2 = int(100 * done_count / total_count)
                st.progress(pct_p2 / 100)
                st.caption(f"{done_count}/{total_count} action items completed ({pct_p2}%)")
                if pct_p2 >= 80:
                    st.balloons()

        # --- Leadership Scenario Quiz ------------------------------------------
        elif active == "pr_scenario":
            st.subheader("Leadership Scenario Quiz")
            questions, qv = get_quiz_questions("pr_quiz_qs", llm_client.generate_scenario_quiz, ai_engine.SCENARIO_QUIZ_QUESTIONS)
            step_key, results_key, checked_key = "pr_quiz_step", "pr_quiz_results", "pr_quiz_checked"
            if step_key not in st.session_state or st.session_state.get("pr_quiz_qv") != qv:
                st.session_state[step_key] = 0
                st.session_state[results_key] = {}
                st.session_state[checked_key] = False
                st.session_state["pr_quiz_qv"] = qv

            step = st.session_state[step_key]
            total = len(questions)
            pct_done = int(100 * step / total) if total else 0
            st.markdown(f'<div class="quiz-step-label">SCENARIO {min(step + 1, total)} OF {total}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="quiz-progress-track"><div class="quiz-progress-fill" style="width:{pct_done}%;"></div></div>', unsafe_allow_html=True)

            if step < total:
                q = questions[step]
                labels = [opt[0] for opt in q["options"]]
                choice = st.radio(q["question"], labels, key=f"prq_radio_{qv}_{step}", index=None)
                if not st.session_state[checked_key]:
                    if st.button("Lock In Answer", type="primary", key=f"prq_check_{qv}_{step}"):
                        if choice is None:
                            st.warning("Pick a response first.")
                        else:
                            pts = next(s for text, s in q["options"] if text == choice)
                            st.session_state[results_key][q["id"]] = (choice, pts, q["dimension"])
                            st.session_state[checked_key] = True
                            st.rerun()
                else:
                    chosen, pts, dim = st.session_state[results_key][q["id"]]
                    reflections = {
                        4: f"💪 Strong {dim.lower()} instinct — that's the kind of call a senior engineer makes.",
                        3: f"👍 Solid {dim.lower()} judgment, with room to be a bit more decisive.",
                        2: f"🤔 Workable, but there's a stronger {dim.lower()} move available here.",
                        1: f"💡 Worth reflecting on — this one costs you on {dim.lower()}.",
                    }
                    st.info(reflections.get(pts, "Noted."))
                    if st.button("Next Scenario →", type="primary", key=f"prq_next_{qv}_{step}"):
                        st.session_state[step_key] += 1
                        st.session_state[checked_key] = False
                        st.rerun()
            else:
                answers = {qid: val[0] for qid, val in st.session_state[results_key].items()}
                readiness_pct, dim_avgs = ai_engine.score_scenario_quiz(answers, questions)
                current_role = skill_hist[0]["role_target"] if skill_hist else "Cloud / DevOps Engineer"
                db.save_skill_assessment(user["id"], current_role, [], [], readiness_pct)
                st.metric("Scenario-Based Readiness", f"{readiness_pct}%")
                if readiness_pct >= 80:
                    st.balloons()
                for dim, avg in dim_avgs.items():
                    st.write(f"**{dim}:** {avg}/4.0")
                if llm_client.has_llm_key():
                    with st.spinner("Getting personalized coaching..."):
                        coaching = llm_client.chat(
                            f"A working professional scored {readiness_pct}% on a leadership/technical "
                            f"scenario quiz with these dimension averages (out of 4): {dim_avgs}. Give "
                            "3 short, specific, encouraging tips to improve the weakest dimension.",
                            user, "professional", [], build_profile_summary(user, "professional"),
                        )
                    st.info(coaching)
                if st.button("🔁 Try Again"):
                    st.session_state[step_key] = 0
                    st.session_state[results_key] = {}
                    st.session_state[checked_key] = False
                    st.rerun()

        # --- Career Switching -----------------------------------------------
        elif active == "pr_switch":
            st.subheader("Career Switching Guide")
            st.caption("Compare two roles to see what transfers and what you'd need to build.")
            role_options = list(ai_engine.ROLE_SKILL_REQUIREMENTS.keys())
            col_cur, col_tgt = st.columns(2)
            with col_cur:
                current_role = st.selectbox("Your current-ish role", role_options, key="switch_current")
            with col_tgt:
                target_role = st.selectbox("Target role", role_options, index=min(1, len(role_options) - 1), key="switch_target")

            if current_role == target_role:
                st.info("Pick two different roles to compare.")
            else:
                current_skills = set(ai_engine.ROLE_SKILL_REQUIREMENTS[current_role])
                target_skills = set(ai_engine.ROLE_SKILL_REQUIREMENTS[target_role])
                transferable = sorted(current_skills & target_skills)
                to_build = sorted(target_skills - current_skills)
                transfer_pct = int(100 * len(transferable) / len(target_skills)) if target_skills else 0

                st.metric("Skills That Transfer", f"{transfer_pct}%")
                st.progress(transfer_pct / 100)
                st.write("✅ **Transferable skills:** " + (", ".join(transferable) or "None — this is a big jump."))
                st.write("🧩 **Skills to build:** " + (", ".join(to_build) or "None — you're already there!"))

                if to_build:
                    st.markdown("**Suggested Roadmap**")
                    for rmap in ai_engine.generate_learning_roadmap(to_build, db.get_courses()):
                        st.markdown(f"""<div class="roadmap-item">Week {rmap['week']}: {rmap['skill']} → {rmap['course_title']}</div>""", unsafe_allow_html=True)

                if llm_client.has_llm_key():
                    with st.spinner("Getting a switch strategy..."):
                        strategy = llm_client.chat(
                            f"A working professional wants to switch from '{current_role}' to "
                            f"'{target_role}'. They already have: {transferable}. They need to build: "
                            f"{to_build}. Give 2-3 concrete, encouraging sentences on how to approach "
                            "this switch realistically.",
                            user, "professional", [], build_profile_summary(user, "professional"),
                        )
                    st.info(strategy)

        # --- Full Report (PDF download) --------------------------------------
        elif active == "pr_report":
            st.subheader("📄 Full Report")
            st.caption("A complete, downloadable AI Growth Report summarizing your profile and every assessment.")
            salary_latest_r = db.get_latest_salary_insight(user["id"])
            cat_scores_r = pro_skill_latest["category_scores"] if pro_skill_latest else {}
            career_sugg_r = ai_engine.suggest_career_paths(cat_scores_r) if cat_scores_r else []
            missing_r = skill_hist[0]["missing_skills"].split(",") if skill_hist and skill_hist[0]["missing_skills"] else []
            growth_r = ai_engine.build_growth_report(
                current_track, readiness, salary_latest_r["growth_pct"] if salary_latest_r else 0, missing_r, career_sugg_r,
            )
            plan_r = ai_engine.generate_90_day_plan([m for m in missing_r if m.strip()])
            ninety_day_progress_r = [p for p in progress if p["task_name"].startswith("90-Day Plan:")]
            cert_target_r = career_sugg_r[0][0] if career_sugg_r else "Cloud / DevOps Engineer"
            cert_list_r = ai_engine.recommend_certifications(cert_target_r)

            known_skills_r = [s.strip() for s in profile.get("skills_known", "").split(",") if s.strip()]
            if cat_scores_r:
                known_skills_r += ai_engine.known_skills_from_categories(cat_scores_r)
            certifications_r = [s.strip() for s in profile.get("certifications", "").split(",") if s.strip()]
            experience_r = float(profile.get("experience_years", 0) or 0)
            job_listings_r = db.get_job_listings(target_category="Professional", listing_type="Job")
            job_matches_r = ai_engine.match_job_listings_advanced(known_skills_r, certifications_r, experience_r, job_listings_r)

            pdf_bytes = report.build_professional_report(
                user, profile, pro_skill_latest, promotion_latest, salary_latest_r, leadership_latest,
                career_sugg_r, job_matches_r, growth_r, plan_r, ninety_day_progress_r, cert_list_r,
            )
            st.download_button("⬇️ Download Full Report (PDF)", data=pdf_bytes,
                                file_name=f"{user['name'].replace(' ', '_')}_TalentSphere_Growth_Report.pdf",
                                mime="application/pdf", type="primary")
            st.info("The report includes your profile, skill assessment, promotion readiness, salary insights, "
                     "leadership evaluation, career suggestions, job matches, growth report, and 90-day plan.")

    st.divider()
    st.markdown('<div class="section-title">90-Day Action Plan Preview</div>', unsafe_allow_html=True)
    missing_bottom = skill_hist[0]["missing_skills"].split(",") if skill_hist and skill_hist[0]["missing_skills"] else []
    plan_bottom = ai_engine.generate_90_day_plan([m for m in missing_bottom if m.strip()])
    st.markdown("""<div class="ai-box">
        Your core development skills are strong. Cloud, system design, and leadership depth will
        improve promotion and role-switch readiness the fastest.
    </div>""", unsafe_allow_html=True)
    for month, skills in plan_bottom.items():
        st.markdown(f'<div class="roadmap-item">Month {month}: {", ".join(skills)}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------
def admin_dashboard(user):
    banner("Admin Panel", "Manage users, content, and platform analytics.")

    all_users = db.get_all_users()
    career_paths = db.get_career_paths()
    courses = db.get_courses()
    by_category = {}
    for u in all_users:
        cat = u.get("category") or "Unassigned"
        by_category[cat] = by_category.get(cat, 0) + 1

    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Total Users", str(len(all_users)), "Across all roles")
    with c2: metric_card("Career Paths", str(len(career_paths)), "Available to High School users")
    with c3: metric_card("Courses", str(len(courses)), "In the learning catalog")
    with c4: metric_card("Most Active Segment", max(by_category, key=by_category.get) if by_category else "—", "By registered users")

    st.markdown("<br>", unsafe_allow_html=True)
    tabs = st.tabs(["Users", "Career Paths", "Courses", "Notifications", "Analytics"])

    # --- Users --------------------------------------------------------
    with tabs[0]:
        fc1, fc2, fc3, fc4 = st.columns([2, 1, 1, 1])
        with fc1:
            u_search = st.text_input("🔎 Search by name or email", key="admin_user_search", placeholder="Type to filter live...")
        with fc2:
            role_opts = sorted({u["role"] for u in all_users})
            role_filter = st.multiselect("Role", role_opts, default=role_opts, key="admin_user_role_f")
        with fc3:
            cat_opts = sorted({u.get("category") or "Unassigned" for u in all_users})
            cat_filter = st.multiselect("Category", cat_opts, default=cat_opts, key="admin_user_cat_f")
        with fc4:
            sort_by = st.selectbox("Sort", ["Newest first", "Oldest first", "Name A-Z"], key="admin_user_sort")

        filtered_users = [
            u for u in all_users
            if u["role"] in role_filter
            and (u.get("category") or "Unassigned") in cat_filter
            and (u_search.strip().lower() in u["name"].lower() or u_search.strip().lower() in u["email"].lower())
        ]
        if sort_by == "Oldest first":
            filtered_users = sorted(filtered_users, key=lambda u: u["created_at"])
        elif sort_by == "Name A-Z":
            filtered_users = sorted(filtered_users, key=lambda u: u["name"].lower())

        st.caption(f"Showing {len(filtered_users)} of {len(all_users)} users")
        st.dataframe(pd.DataFrame(filtered_users), use_container_width=True, hide_index=True)

        removable = [u for u in filtered_users if u["role"] != "admin"]
        if removable:
            with st.expander("🗑️ Remove a user"):
                target = st.selectbox(
                    "Select user", removable,
                    format_func=lambda u: f"{u['name']} — {u['email']}",
                    key="admin_user_del_sel",
                )
                confirm = st.checkbox(f"Yes, permanently remove {target['name']} and their activity data.", key="admin_user_del_confirm")
                if st.button("Remove user", key="admin_user_del_btn", disabled=not confirm, type="primary"):
                    db.delete_user(target["id"])
                    st.success(f"Removed {target['name']}.")
                    st.rerun()

    # --- Career Paths ---------------------------------------------------
    with tabs[1]:
        cp_search = st.text_input("🔎 Search career paths (title or skills)", key="admin_cp_search")
        filtered_paths = [
            p for p in career_paths
            if cp_search.strip().lower() in (p["title"] or "").lower()
            or cp_search.strip().lower() in (p["required_skills"] or "").lower()
        ]
        st.caption(f"Showing {len(filtered_paths)} of {len(career_paths)} career paths")
        st.dataframe(pd.DataFrame(filtered_paths), use_container_width=True, hide_index=True)

        col_add, col_del = st.columns(2)
        with col_add:
            with st.form("add_career_path"):
                st.markdown("**Add a career path**")
                title = st.text_input("Title")
                desc = st.text_input("Description")
                skills = st.text_input("Required skills (comma separated)")
                if st.form_submit_button("Add Career Path") and title:
                    db.add_career_path(title, desc, skills)
                    st.success("Added.")
                    st.rerun()
        with col_del:
            if career_paths:
                st.markdown("**Remove a career path**")
                cp_target = st.selectbox("Select", career_paths, format_func=lambda p: p["title"], key="admin_cp_del_sel")
                if st.button("Remove career path", key="admin_cp_del_btn"):
                    db.delete_career_path(cp_target["id"])
                    st.success(f"Removed {cp_target['title']}.")
                    st.rerun()

    # --- Courses ----------------------------------------------------------
    with tabs[2]:
        fc1, fc2 = st.columns([2, 1])
        with fc1:
            course_search = st.text_input("🔎 Search courses (title or skill tag)", key="admin_course_search")
        with fc2:
            level_opts = sorted({c.get("level") or "—" for c in courses})
            level_filter = st.multiselect("Level", level_opts, default=level_opts, key="admin_course_level_f")
        filtered_courses = [
            c for c in courses
            if (c.get("level") or "—") in level_filter
            and (course_search.strip().lower() in (c["title"] or "").lower()
                 or course_search.strip().lower() in (c.get("skill_tag") or "").lower())
        ]
        st.caption(f"Showing {len(filtered_courses)} of {len(courses)} courses")
        st.dataframe(pd.DataFrame(filtered_courses), use_container_width=True, hide_index=True)

        col_add, col_del = st.columns(2)
        with col_add:
            with st.form("add_course"):
                st.markdown("**Add a course**")
                title = st.text_input("Course Title")
                skill_tag = st.text_input("Skill Tag")
                level = st.selectbox("Level", ["Beginner", "Intermediate", "Advanced"])
                link = st.text_input("Link")
                if st.form_submit_button("Add Course") and title:
                    db.add_course(title, skill_tag, level, link)
                    st.success("Added.")
                    st.rerun()
        with col_del:
            if courses:
                st.markdown("**Remove a course**")
                course_target = st.selectbox("Select", courses, format_func=lambda c: c["title"], key="admin_course_del_sel")
                if st.button("Remove course", key="admin_course_del_btn"):
                    db.delete_course(course_target["id"])
                    st.success(f"Removed {course_target['title']}.")
                    st.rerun()

    # --- Notifications ------------------------------------------------------
    with tabs[3]:
        with st.form("send_notification", clear_on_submit=True):
            msg = st.text_input("Notification message")
            if st.form_submit_button("Send") and msg:
                db.add_notification(msg)
                st.success("Sent.")
                st.rerun()

        all_notes = db.get_notifications(limit=200)
        note_search = st.text_input("🔎 Search notifications", key="admin_note_search")
        filtered_notes = [n for n in all_notes if note_search.strip().lower() in n["message"].lower()]
        st.caption(f"Showing {len(filtered_notes)} of {len(all_notes)} notifications")
        for n in filtered_notes:
            nc1, nc2 = st.columns([6, 1])
            with nc1:
                st.write(f"- {n['created_at'][:16]}: {n['message']}")
            with nc2:
                if st.button("Delete", key=f"admin_note_del_{n['id']}"):
                    db.delete_notification(n["id"])
                    st.rerun()

    # --- Analytics ----------------------------------------------------------
    with tabs[4]:
        df = pd.DataFrame(all_users)
        if df.empty:
            st.info("No user data yet.")
        else:
            df["category"] = df["category"].fillna("Not selected")
            df["created_date"] = pd.to_datetime(df["created_at"]).dt.date

            fa1, fa2 = st.columns([1, 2])
            with fa1:
                role_analytics_f = st.multiselect(
                    "Filter by role", sorted(df["role"].unique()),
                    default=sorted(df["role"].unique()), key="admin_analytics_role_f",
                )
            min_d, max_d = df["created_date"].min(), df["created_date"].max()
            with fa2:
                if min_d == max_d:
                    st.caption(f"All signups on {min_d}")
                    date_range = (min_d, max_d)
                else:
                    date_range = st.slider(
                        "Signup date range", min_value=min_d, max_value=max_d,
                        value=(min_d, max_d), key="admin_analytics_date_f",
                    )

            adf = df[
                df["role"].isin(role_analytics_f)
                & (df["created_date"] >= date_range[0])
                & (df["created_date"] <= date_range[1])
            ]
            st.metric("Users in selection", len(adf))

            ac1, ac2 = st.columns(2)
            with ac1:
                st.markdown("**By category**")
                cat_counts = adf["category"].value_counts().reset_index()
                cat_counts.columns = ["Category", "Count"]
                fig = px.bar(cat_counts, x="Category", y="Count", color_discrete_sequence=["#2ca8a0"])
                st.plotly_chart(fig, use_container_width=True)
            with ac2:
                st.markdown("**By role**")
                role_counts = adf["role"].value_counts().reset_index()
                role_counts.columns = ["Role", "Count"]
                fig_role = px.pie(role_counts, names="Role", values="Count", hole=0.5,
                                   color_discrete_sequence=px.colors.sequential.Teal)
                fig_role.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=280)
                st.plotly_chart(fig_role, use_container_width=True)

            st.markdown("**Signups over time**")
            growth = adf.groupby("created_date").size().reset_index(name="New Users")
            growth["Cumulative Users"] = growth["New Users"].cumsum()
            fig_growth = px.line(growth, x="created_date", y="Cumulative Users", markers=True,
                                  color_discrete_sequence=["#2ca8a0"])
            fig_growth.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=280)
            st.plotly_chart(fig_growth, use_container_width=True)


# ---------------------------------------------------------------------------
# Main router
# ---------------------------------------------------------------------------
def main():
    if st.session_state.user is None:
        login_signup_screen()
        return

    user = st.session_state.user

    with st.sidebar:
        st.markdown("### TalentSphere Elevate")
        st.caption(f"Signed in as: **{user['name']}**")
        if user.get("category"):
            st.caption(user["category"])
        st.markdown("---")
        st.markdown("**Notifications**")
        notes = db.get_notifications(limit=1)
        if notes:
            st.info(notes[0]["message"])
        st.markdown("---")
        with st.expander("🤖 Connect a real AI mentor"):
            st.caption(
                "Add your Anthropic API key to power the AI Mentor / Career Coach "
                "chat and quiz explanations with a real model. Get one at "
                "console.anthropic.com. Kept only for this session, never saved to disk."
            )
            st.session_state.llm_api_key = st.text_input(
                "Anthropic API Key", type="password",
                value=st.session_state.get("llm_api_key", ""),
                key="llm_key_input",
            )
            if llm_client.has_llm_key():
                st.success("Live AI mentor active.")
            else:
                st.caption("Without a key, tools still work using built-in offline logic.")
        st.markdown("---")
        if user["role"] != "admin" and user.get("category"):
            if st.button("Switch Category", use_container_width=True):
                db.update_user_category(user["id"], None)
                st.session_state.user["category"] = None
                st.session_state.active_tool = None
                st.rerun()
        if st.button("Log out", use_container_width=True):
            st.session_state.user = None
            st.session_state.active_tool = None
            st.rerun()

    if user["role"] == "admin":
        admin_dashboard(user)
        return

    if not user.get("category"):
        category_selection_screen(user)
        return

    if user["category"] == "High School":
        high_school_dashboard(user)
    elif user["category"] == "College":
        college_dashboard(user)
    elif user["category"] == "Professional":
        professional_dashboard(user)


if __name__ == "__main__":
    main()
