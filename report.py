"""
TalentSphere Elevate - Report Generator
Builds a clean, printable PDF "Complete Report" summarizing all key
assessment results, scores, and recommendations for a student — used at
the end of both the High School and College dashboards.
"""
from datetime import datetime
from fpdf import FPDF


class TSReport(FPDF):
    def header(self):
        self.set_fill_color(20, 33, 61)
        self.rect(0, 0, 210, 22, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 15)
        self.set_xy(10, 6)
        self.cell(0, 10, "TalentSphere Elevate", ln=1)
        self.set_font("Helvetica", "", 9)
        self.set_xy(10, 14)
        subtitle = getattr(self, "subtitle", "Student Report")
        self.cell(0, 6, _safe(subtitle), ln=1)
        self.set_text_color(0, 0, 0)
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(140, 140, 140)
        self.cell(0, 10, _safe(f"Generated on {datetime.now().strftime('%d %b %Y')} - Page {self.page_no()}"), align="C")

    def section_title(self, text):
        self.ln(3)
        self.set_font("Helvetica", "B", 12.5)
        self.set_text_color(20, 33, 61)
        self.set_fill_color(234, 247, 238)
        self.cell(0, 9, _safe(f"  {text}"), ln=1, fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(1)

    def kv_row(self, label, value):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(70, 70, 70)
        self.cell(55, 7, _safe(label))
        self.set_font("Helvetica", "", 10)
        self.set_text_color(20, 20, 20)
        self.multi_cell(0, 7, _safe(value) if value not in (None, "") else "-")
        self.set_x(self.l_margin)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(20, 20, 20)
        self.set_x(self.l_margin + 4)
        self.multi_cell(0, 6.5, _safe(f"-  {text}"))
        self.set_x(self.l_margin)

    def body_text(self, text):
        self.set_x(self.l_margin)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(20, 20, 20)
        self.multi_cell(0, 6.5, _safe(text))
        self.set_x(self.l_margin)
        self.ln(1)


def _safe(txt):
    """FPDF's built-in Helvetica font is latin-1 only — strip characters
    (emoji, smart punctuation, em-dashes, etc.) it can't render."""
    if txt is None:
        return "-"
    text = str(txt)
    # Normalize common unicode punctuation to ASCII equivalents first
    replacements = {"\u2014": "-", "\u2013": "-", "\u2018": "'", "\u2019": "'",
                     "\u201c": '"', "\u201d": '"', "\u2026": "..."}
    for uni, ascii_eq in replacements.items():
        text = text.replace(uni, ascii_eq)
    return text.encode("latin-1", "replace").decode("latin-1")


def build_high_school_report(user, profile_data, latest_quiz, aptitude_hist, personality_hist,
                              progress, goal_rows, badges, skill_snapshot, top_careers, roadmap) -> bytes:
    pdf = TSReport()
    pdf.subtitle = f"High School Career Report — {user['name']}"
    pdf.add_page()

    pdf.section_title("Student Profile")
    pdf.kv_row("Name:", _safe(user["name"]))
    pdf.kv_row("Email:", _safe(user["email"]))
    for k, label in [("school_name", "School"), ("class_level", "Class"), ("age", "Age"),
                      ("favorite_subjects", "Favorite Subjects"), ("hobbies", "Hobbies")]:
        if profile_data.get(k):
            pdf.kv_row(f"{label}:", _safe(profile_data[k]))

    pdf.section_title("Career Interest Assessment")
    if latest_quiz:
        pdf.kv_row("Interests Explored:", _safe(latest_quiz.get("interests", "-")))
        pdf.kv_row("Recommended Careers:", _safe(latest_quiz.get("recommended_careers", "-")))
        pdf.kv_row("Recommended Skills:", _safe(latest_quiz.get("recommended_skills", "-")))
    else:
        pdf.body_text("Not yet completed.")

    pdf.section_title("Aptitude Test")
    if aptitude_hist:
        latest_apt = aptitude_hist[0]
        pdf.kv_row("Overall Score:", f"{latest_apt['overall_score']}%")
        import json
        for cat, score in json.loads(latest_apt["category_scores"]).items():
            pdf.bullet(f"{_safe(cat)}: {score}%")
    else:
        pdf.body_text("Not yet completed.")

    pdf.section_title("Personality Analysis")
    if personality_hist:
        latest_p = personality_hist[0]
        pdf.kv_row("Top Trait:", _safe(latest_p["top_trait"]))
        import json
        for trait, score in json.loads(latest_p["trait_scores"]).items():
            pdf.bullet(f"{_safe(trait)}: {score}%")
    else:
        pdf.body_text("Not yet completed.")

    pdf.section_title("Skill Snapshot")
    for skill, level in skill_snapshot.items():
        pdf.bullet(f"{_safe(skill)}: {level}%")

    pdf.section_title("Personalized Learning Roadmap")
    if roadmap:
        for stage, items in roadmap.items():
            pdf.kv_row(f"{stage}:", _safe(", ".join(items)))
    else:
        pdf.body_text("Complete the Career Quiz to generate a roadmap.")

    pdf.add_page()
    pdf.section_title("Goal Tracker")
    if goal_rows:
        for g in goal_rows:
            pdf.bullet(f"{_safe(g['task_name'])} — {_safe(g['status'])}")
    else:
        pdf.body_text("No goals set yet.")

    pdf.section_title("Badges Earned")
    earned = [b for b in badges if b[2]]
    if earned:
        for icon, label, _ in earned:
            pdf.bullet(_safe(label))
    else:
        pdf.body_text("No badges earned yet.")

    pdf.section_title("Progress Summary")
    done = len([p for p in progress if p["status"] == "Done"])
    pdf.kv_row("Tasks Completed:", f"{done} / {len(progress)}")

    return bytes(pdf.output())


def build_college_report(user, profile_data, resume_hist, skill_hist, coding_progress,
                          interview_hist, linkedin_analysis, network_contacts, readiness_score) -> bytes:
    pdf = TSReport()
    pdf.subtitle = f"College Placement Report — {user['name']}"
    pdf.add_page()

    pdf.section_title("Student Profile")
    pdf.kv_row("Name:", _safe(user["name"]))
    pdf.kv_row("Email:", _safe(user["email"]))
    for k, label in [("college_name", "College"), ("degree", "Degree"), ("department", "Department"),
                      ("cgpa", "CGPA"), ("interested_role", "Target Role")]:
        if profile_data.get(k):
            pdf.kv_row(f"{label}:", _safe(profile_data[k]))

    pdf.section_title("Placement Readiness")
    pdf.kv_row("Overall Readiness Score:", f"{readiness_score}%")

    pdf.section_title("Resume & ATS Score")
    if resume_hist:
        latest_r = resume_hist[0]
        pdf.kv_row("ATS Score:", f"{latest_r['score']}/100")
        pdf.kv_row("Missing Skills:", _safe(latest_r.get("missing_skills", "-")))
    else:
        pdf.body_text("No resume scored yet.")

    pdf.section_title("Skill Gap Analysis")
    if skill_hist:
        latest_s = skill_hist[0]
        pdf.kv_row("Target Role:", _safe(latest_s["role_target"]))
        pdf.kv_row("Known Skills:", _safe(latest_s["known_skills"]))
        pdf.kv_row("Missing Skills:", _safe(latest_s["missing_skills"]))
        pdf.kv_row("Readiness:", f"{latest_s['readiness_score']}%")
    else:
        pdf.body_text("Not yet assessed.")

    pdf.section_title("Coding Assessment Progress")
    if coding_progress:
        for p in coding_progress:
            pdf.bullet(f"{_safe(p['task_name'])} — {_safe(p['status'])}")
    else:
        pdf.body_text("No coding challenges attempted yet.")

    pdf.add_page()
    pdf.section_title("Mock Interview & AI Feedback")
    if interview_hist:
        latest_i = interview_hist[0]
        pdf.kv_row("Target Role:", _safe(latest_i["role_target"]))
        pdf.kv_row("Overall Score:", f"{latest_i['overall_score']}%")
        pdf.kv_row("Overall Feedback:", _safe(latest_i["overall_feedback"]))
    else:
        pdf.body_text("No mock interview completed yet.")

    pdf.section_title("LinkedIn Profile Analysis")
    if linkedin_analysis:
        pdf.kv_row("Overall Score:", f"{linkedin_analysis['overall_score']}/100")
        pdf.kv_row("Completeness:", f"{linkedin_analysis['completeness_score']}%")
        pdf.kv_row("Keyword Match:", f"{linkedin_analysis['keyword_score']}/100")
        pdf.kv_row("Target Role:", _safe(linkedin_analysis.get("target_role", "-")))
        if linkedin_analysis.get("missing_skills"):
            pdf.kv_row("Missing Keywords:", _safe(linkedin_analysis["missing_skills"]))
        for s in linkedin_analysis.get("suggestions", [])[:5]:
            pdf.bullet(s)
    else:
        pdf.body_text("No LinkedIn profile analyzed yet.")

    pdf.section_title("Networking Outreach")
    if network_contacts:
        responded = len([c for c in network_contacts if c["status"] in ("Responded", "Interview Scheduled", "Offer")])
        pdf.kv_row("Contacts Logged:", str(len(network_contacts)))
        pdf.kv_row("Responses:", f"{responded}/{len(network_contacts)}")
        for c in network_contacts[:8]:
            role_bit = f" ({_safe(c['role_title'])})" if c.get("role_title") else ""
            pdf.bullet(f"{_safe(c['name'])}{role_bit} at {_safe(c['company'] or '-')} — {_safe(c['status'])}")
    else:
        pdf.body_text("No networking contacts logged yet.")

    return bytes(pdf.output())


def build_professional_report(user, profile_data, pro_skill, promotion, salary, leadership,
                                career_suggestions, job_matches, growth_report, ninety_day_plan,
                                ninety_day_progress, cert_list) -> bytes:
    pdf = TSReport()
    pdf.subtitle = f"Professional Growth Report — {user['name']}"
    pdf.add_page()

    pdf.section_title("Professional Profile")
    pdf.kv_row("Name:", _safe(user["name"]))
    pdf.kv_row("Email:", _safe(user["email"]))
    for k, label in [("current_role", "Current Role"), ("experience_years", "Experience (yrs)"),
                      ("career_goal", "Career Goal"), ("skills_known", "Skills"), ("certifications", "Certifications")]:
        if profile_data.get(k) not in (None, ""):
            pdf.kv_row(f"{label}:", _safe(profile_data[k]))

    pdf.section_title("AI Skill Assessment")
    if pro_skill:
        pdf.kv_row("Overall Score:", f"{pro_skill['overall_score']}/100")
        for cat, score in pro_skill["category_scores"].items():
            pdf.bullet(f"{_safe(cat)}: {score}/100")
    else:
        pdf.body_text("Not yet assessed.")

    pdf.section_title("Career Suggestions")
    if career_suggestions:
        for role, fit in career_suggestions[:4]:
            pdf.bullet(f"{_safe(role)} — {fit}% fit")
    else:
        pdf.body_text("Run the AI Skill Assessment to generate suggestions.")

    pdf.section_title("Promotion Readiness")
    if promotion:
        pdf.kv_row("Overall:", f"{promotion['overall_score']}%")
        pdf.kv_row("Technical:", f"{promotion['technical']}%")
        pdf.kv_row("Leadership:", f"{promotion['leadership']}%")
        pdf.kv_row("Communication:", f"{promotion['communication']}%")
        pdf.kv_row("Team Contribution:", f"{promotion['team_contribution']}%")
    else:
        pdf.body_text("Not yet evaluated.")

    pdf.add_page()
    pdf.section_title("Salary Insights")
    if salary:
        pdf.kv_row("Current Salary:", f"₹{salary['current_salary']} LPA")
        pdf.kv_row("Target Role:", _safe(salary["target_role"]))
        pdf.kv_row("Market Average:", f"₹{salary['market_average']} LPA")
        pdf.kv_row("Expected Salary:", f"₹{salary['expected_salary']} LPA")
        pdf.kv_row("Growth Potential:", f"{salary['growth_pct']}%")
    else:
        pdf.body_text("Not yet calculated.")

    pdf.section_title("Leadership Evaluation")
    if leadership:
        pdf.kv_row("Overall:", f"{leadership['overall_score']}/100")
        pdf.kv_row("Team Coordination:", f"{leadership['team_coordination']}/100")
        pdf.kv_row("Mentoring:", f"{leadership['mentoring']}/100")
        pdf.kv_row("Decision Making:", f"{leadership['decision_making']}/100")
        pdf.kv_row("Project Ownership:", f"{leadership['project_ownership']}/100")
    else:
        pdf.body_text("Not yet evaluated.")

    pdf.section_title("Recommended Certifications")
    for c_ in cert_list:
        pdf.bullet(_safe(c_))

    pdf.add_page()
    pdf.section_title("Advanced Job Matching")
    if job_matches:
        for listing, score in job_matches[:5]:
            pdf.bullet(f"{_safe(listing['title'])} at {_safe(listing['company'])} — {score}% match")
    else:
        pdf.body_text("No job matches generated yet.")

    pdf.section_title("AI Growth Report")
    pdf.kv_row("Current Role:", _safe(growth_report["current_role"]))
    pdf.kv_row("Next Best Role:", _safe(growth_report["next_best_role"]))
    pdf.kv_row("Promotion Ready:", f"{growth_report['promotion_ready_pct']}%")
    pdf.kv_row("Salary Growth:", f"{growth_report['salary_growth_pct']}%")
    pdf.bullet("Improvement Areas: " + ", ".join(growth_report["improvement_areas"]))

    pdf.section_title("90-Day Action Plan")
    progress_by_task = {p["task_name"]: p["status"] for p in ninety_day_progress}
    for month in (1, 2, 3):
        for skill in ninety_day_plan.get(month, []):
            status = progress_by_task.get(f"90-Day Plan: Month {month} - {skill}", "Pending")
            pdf.bullet(f"Month {month}: {_safe(skill)} — {_safe(status)}")

    return bytes(pdf.output())
