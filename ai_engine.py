"""
TalentSphere Elevate - AI Engine
Rule-based + similarity-based "AI" logic for:
- Career recommendation from interests (High School)
- Skill-gap analysis (College / Professional)
- ATS-style resume scoring
- Learning roadmap generation
No external API key required, so the app runs out of the box.
"""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Interest -> Career mapping knowledge base
INTEREST_CAREER_MAP = {
    "Mathematics": ["AI Engineer", "Data Scientist", "Business Analyst"],
    "Computers": ["Software Developer", "AI Engineer", "Cybersecurity Analyst"],
    "Science": ["Data Scientist", "AI Engineer", "Research Scientist"],
    "Art & Design": ["UI/UX Designer", "Web Developer", "Product Designer"],
    "Business": ["Business Analyst", "Product Manager", "Entrepreneur"],
    "Communication": ["Business Analyst", "HR Specialist", "Product Manager"],
    "Problem Solving": ["Software Developer", "Cybersecurity Analyst", "AI Engineer"],
    "Gaming": ["Game Developer", "Software Developer", "UI/UX Designer"],
}

CAREER_SKILLS_MAP = {
    "AI Engineer": ["Python", "Machine Learning", "Mathematics", "Logical Thinking", "Data Structures"],
    "Data Scientist": ["Python", "Statistics", "SQL", "Machine Learning", "Data Visualization"],
    "Software Developer": ["Python", "Java", "Data Structures", "Object-Oriented Programming", "Git"],
    "Cybersecurity Analyst": ["Networking", "Linux", "Security Fundamentals", "Python", "Cryptography"],
    "Business Analyst": ["Excel", "SQL", "Communication Skills", "Data Analysis", "Problem Solving"],
    "UI/UX Designer": ["Figma", "User Research", "Wireframing", "Communication Skills", "Prototyping"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React", "Backend Development"],
    "Product Manager": ["Communication Skills", "Roadmapping", "Data Analysis", "Business", "Agile"],
    "HR Specialist": ["Communication Skills", "Recruitment", "Conflict Resolution", "Excel"],
    "Entrepreneur": ["Business", "Communication Skills", "Problem Solving", "Finance Basics"],
    "Game Developer": ["Python", "C#", "Unity", "Mathematics", "Problem Solving"],
    "Research Scientist": ["Mathematics", "Python", "Statistics", "Scientific Writing"],
}

# Baseline required skill sets for common target job roles (College / Professional)
ROLE_SKILL_REQUIREMENTS = {
    "Software Developer (Entry Level)": ["Python", "Data Structures", "Object-Oriented Programming", "Git", "SQL", "APIs"],
    "Data Analyst": ["SQL", "Excel", "Python", "Data Visualization", "Statistics"],
    "Full Stack Developer": ["HTML", "CSS", "JavaScript", "React", "Backend Development", "Git", "APIs"],
    "Cloud / DevOps Engineer": ["Docker", "Kubernetes", "AWS", "Linux", "System Design"],
    "AI/ML Engineer": ["Python", "Machine Learning", "Mathematics", "Data Structures", "Generative AI"],
    # Senior / Professional-track roles
    "Senior Backend Engineer": ["Python", "System Design", "Docker", "AWS", "SQL"],
    "Backend Architect": ["System Design", "Microservices", "AWS", "Docker", "Kubernetes"],
    "Cloud Engineer": ["AWS", "Docker", "Kubernetes", "Linux", "System Design"],
    "Engineering Lead": ["System Design", "Leadership", "Communication Skills", "Roadmapping", "Mentoring"],
}


def recommend_careers_from_interests(interests: list[str], top_n: int = 3):
    """Score careers by how many selected interests map to them."""
    scores = {}
    for interest in interests:
        for career in INTEREST_CAREER_MAP.get(interest, []):
            scores[career] = scores.get(career, 0) + 1
    ranked = sorted(scores.items(), key=lambda x: -x[1])
    top_careers = [c for c, _ in ranked[:top_n]] or ["Software Developer"]

    skill_set = set()
    for career in top_careers:
        skill_set.update(CAREER_SKILLS_MAP.get(career, []))
    return top_careers, sorted(skill_set)


def recommend_careers_weighted(tag_scores: dict, top_n: int = 3):
    """Like recommend_careers_from_interests but takes weighted tag scores
    (e.g. from a multi-question quiz) instead of a flat list of interests."""
    scores = {}
    for tag, weight in tag_scores.items():
        for career in INTEREST_CAREER_MAP.get(tag, []):
            scores[career] = scores.get(career, 0) + weight
    ranked = sorted(scores.items(), key=lambda x: -x[1])
    top_careers = [c for c, _ in ranked[:top_n]] or ["Software Developer"]

    skill_set = set()
    for career in top_careers:
        skill_set.update(CAREER_SKILLS_MAP.get(career, []))
    return top_careers, sorted(skill_set)


# ---------------------------------------------------------------------------
# High School: multi-question interest quiz (RIASEC-lite)
# ---------------------------------------------------------------------------
HS_QUIZ_QUESTIONS = [
    {"id": "q1", "question": "Which activity sounds most fun to you?", "options": [
        ("Solving a tricky math or logic puzzle", "Mathematics"),
        ("Building or coding something on a computer", "Computers"),
        ("Running a science experiment", "Science"),
        ("Designing a poster, game, or artwork", "Art & Design"),
    ]},
    {"id": "q2", "question": "In a group project, you naturally end up...", "options": [
        ("Planning the budget and timeline", "Business"),
        ("Explaining ideas and presenting to others", "Communication"),
        ("Figuring out the trickiest technical problem", "Problem Solving"),
        ("Designing how it looks and feels", "Art & Design"),
    ]},
    {"id": "q3", "question": "Which school subject do you enjoy most?", "options": [
        ("Mathematics", "Mathematics"),
        ("Computer Science", "Computers"),
        ("Physics/Chemistry/Biology", "Science"),
        ("Art or Design", "Art & Design"),
    ]},
    {"id": "q4", "question": "Your ideal weekend project would be...", "options": [
        ("Building a small app or website", "Computers"),
        ("Starting a mini business or selling something", "Business"),
        ("Playing or designing a video game", "Gaming"),
        ("Writing, debating, or making a video", "Communication"),
    ]},
    {"id": "q5", "question": "When something breaks, you usually...", "options": [
        ("Try to logically figure out why", "Problem Solving"),
        ("Look it up and tinker until it works", "Computers"),
        ("Ask someone who might know", "Communication"),
        ("Get curious about how it works internally", "Science"),
    ]},
    {"id": "q6", "question": "Which achievement would make you proudest?", "options": [
        ("Winning a math or coding competition", "Mathematics"),
        ("Launching a successful club or fundraiser", "Business"),
        ("Creating something people find beautiful", "Art & Design"),
        ("Winning a gaming tournament you helped design", "Gaming"),
    ]},
]


def score_hs_quiz(answers: dict) -> dict:
    """answers: {question_id: chosen_tag}. Returns tag -> score dict."""
    tag_scores = {}
    for tag in answers.values():
        tag_scores[tag] = tag_scores.get(tag, 0) + 1
    return tag_scores


# ---------------------------------------------------------------------------
# College: graded technical quiz -> auto-detects known / missing skills
# ---------------------------------------------------------------------------
TECH_QUIZ_QUESTIONS = [
    {"id": "t1", "question": "Which SQL clause filters groups after a GROUP BY?",
     "options": ["WHERE", "HAVING", "ORDER BY", "LIMIT"], "answer": "HAVING", "skill": "SQL"},
    {"id": "t2", "question": "Which command creates a new Git branch?",
     "options": ["git branch <name>", "git commit -b <name>", "git new <name>", "git checkout --create <name>"],
     "answer": "git branch <name>", "skill": "Git"},
    {"id": "t3", "question": "Which HTTP method typically updates an existing resource in a REST API?",
     "options": ["GET", "POST", "PUT", "OPTIONS"], "answer": "PUT", "skill": "APIs"},
    {"id": "t4", "question": "Which OOP concept lets a subclass override a parent method?",
     "options": ["Encapsulation", "Polymorphism", "Abstraction", "Composition"],
     "answer": "Polymorphism", "skill": "Object-Oriented Programming"},
    {"id": "t5", "question": "What is the time complexity of binary search on a sorted array?",
     "options": ["O(n)", "O(n log n)", "O(log n)", "O(1)"], "answer": "O(log n)", "skill": "Data Structures"},
    {"id": "t6", "question": "In Python, which keyword defines a function?",
     "options": ["func", "def", "lambda only", "function"], "answer": "def", "skill": "Python"},
]


def score_tech_quiz(answers: dict, questions=None):
    """answers: {question_id: selected_option}. questions defaults to the
    built-in bank but can be a live-generated set with the same shape.
    Returns (known_skills, missing_skills, score_pct)."""
    questions = questions if questions is not None else TECH_QUIZ_QUESTIONS
    correct_skills, incorrect_skills = [], []
    for q in questions:
        chosen = answers.get(q["id"])
        if chosen == q["answer"]:
            correct_skills.append(q["skill"])
        elif chosen is not None:
            incorrect_skills.append(q["skill"])
    total_answered = len([a for a in answers.values() if a is not None])
    score_pct = int(100 * len(correct_skills) / total_answered) if total_answered else 0
    return sorted(set(correct_skills)), sorted(set(incorrect_skills)), score_pct


# ---------------------------------------------------------------------------
# Professional: scenario-based maturity quiz -> promotion readiness signal
# ---------------------------------------------------------------------------
SCENARIO_QUIZ_QUESTIONS = [
    {"id": "s1", "question": "A junior teammate's code has a subtle bug in production. You:",
     "options": [
         ("Fix it yourself quietly to save time", 1),
         ("Fix it and explain the root cause to them afterward", 3),
         ("Pair with them to debug it together and document the fix", 4),
         ("Assign it back to them without context", 1),
     ], "dimension": "Leadership"},
    {"id": "s2", "question": "Your team needs to choose infrastructure for a new service. You:",
     "options": [
         ("Pick whatever you used last time", 1),
         ("Research trade-offs (cost, scale, ops) before deciding", 3),
         ("Prototype 2 options and measure against real requirements", 4),
         ("Wait for someone else to decide", 1),
     ], "dimension": "Technical Depth"},
    {"id": "s3", "question": "A major requirement changes a week before deadline. You:",
     "options": [
         ("Panic and work overtime without re-planning", 1),
         ("Re-scope with stakeholders and communicate trade-offs", 4),
         ("Ignore it and hope it goes away", 1),
         ("Quietly do your best and hope for the best", 2),
     ], "dimension": "Adaptability"},
    {"id": "s4", "question": "You're asked to mentor a new hire. You:",
     "options": [
         ("Send them documentation links and move on", 2),
         ("Set up regular check-ins and a ramp-up plan", 4),
         ("Avoid it, it's not your job", 1),
         ("Help only when they ask", 2),
     ], "dimension": "Leadership"},
]


def score_scenario_quiz(answers: dict, questions=None):
    """answers: {question_id: selected_option_text}. questions defaults to the
    built-in bank but can be a live-generated set with the same shape.
    Returns (readiness_pct, dimension_scores)."""
    questions = questions if questions is not None else SCENARIO_QUIZ_QUESTIONS
    dim_totals, dim_counts = {}, {}
    total, max_total = 0, 0
    for q in questions:
        chosen_text = answers.get(q["id"])
        option_scores = {text: score for text, score in q["options"]}
        if chosen_text in option_scores:
            pts = option_scores[chosen_text]
            total += pts
            max_total += 4
            dim = q["dimension"]
            dim_totals[dim] = dim_totals.get(dim, 0) + pts
            dim_counts[dim] = dim_counts.get(dim, 0) + 1
    readiness_pct = int(100 * total / max_total) if max_total else 0
    dim_avgs = {d: round(dim_totals[d] / dim_counts[d], 1) for d in dim_totals}
    return readiness_pct, dim_avgs


def analyze_skill_gap(target_role: str, known_skills: list[str]):
    """Compare known skills against a target role's required skills."""
    required = ROLE_SKILL_REQUIREMENTS.get(target_role, [])
    known_normalized = {s.strip().lower() for s in known_skills}
    missing = [s for s in required if s.lower() not in known_normalized]
    matched = [s for s in required if s.lower() in known_normalized]
    readiness = int(100 * len(matched) / len(required)) if required else 0
    return matched, missing, readiness


def analyze_resume_text(resume_text: str, target_role: str = "Software Developer (Entry Level)"):
    """
    ATS-style resume scoring using TF-IDF similarity between the resume text
    and the required skill/keyword profile of the target role, plus
    keyword coverage for missing-skill detection.
    """
    required_skills = ROLE_SKILL_REQUIREMENTS.get(target_role, [])
    role_profile = " ".join(required_skills * 2)  # weight the keyword profile

    documents = [resume_text.lower(), role_profile.lower()]
    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform(documents)
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    except ValueError:
        similarity = 0.0

    resume_lower = resume_text.lower()
    missing_skills = [s for s in required_skills if s.lower() not in resume_lower]
    coverage = (len(required_skills) - len(missing_skills)) / len(required_skills) if required_skills else 0

    # Blend semantic similarity (40%) with keyword coverage (60%) into a 0-100 score
    score = int(round((0.4 * similarity + 0.6 * coverage) * 100))
    score = max(5, min(score, 100))  # keep within a believable range

    return score, missing_skills


def generate_learning_roadmap(missing_skills: list[str], courses: list[dict]):
    """Match missing skills to available courses to build a weekly roadmap."""
    roadmap = []
    for i, skill in enumerate(missing_skills, start=1):
        matches = [c for c in courses if c["skill_tag"].lower() == skill.lower()]
        course = matches[0] if matches else None
        roadmap.append({
            "week": i,
            "skill": skill,
            "course_title": course["title"] if course else f"Self-study: {skill}",
            "link": course["link"] if course else None,
        })
    return roadmap


def recommend_certifications(target_role: str):
    """Static but role-aware certification suggestions."""
    cert_map = {
        "Cloud / DevOps Engineer": ["AWS Certified Solutions Architect", "Docker Certified Associate", "Certified Kubernetes Administrator (CKA)"],
        "AI/ML Engineer": ["Google Professional ML Engineer", "DeepLearning.AI TensorFlow Developer", "AWS Certified Machine Learning – Specialty"],
        "Data Analyst": ["Google Data Analytics Certificate", "Microsoft Certified: Data Analyst Associate"],
        "Full Stack Developer": ["Meta Front-End Developer Certificate", "Meta Back-End Developer Certificate"],
        "Software Developer (Entry Level)": ["Oracle Certified Java Programmer", "Python Institute PCEP/PCAP"],
        "Senior Backend Engineer": ["AWS Certified Solutions Architect", "Docker Certified Associate"],
        "Backend Architect": ["AWS Certified Solutions Architect", "Certified Kubernetes Administrator (CKA)"],
        "Cloud Engineer": ["AWS Certified Solutions Architect", "Docker Certified Associate", "Certified Kubernetes Administrator (CKA)"],
        "Engineering Lead": ["PMI Project Management Professional (PMP)", "Certified Scrum Master (CSM)"],
    }
    return cert_map.get(target_role, ["Coursera Professional Certificate (role-specific)"])


# ---------------------------------------------------------------------------
# High School: real curriculum content (coding lessons, STEM practice,
# communication exercises) — used to make the High School dashboard fully
# functional rather than placeholder text.
# ---------------------------------------------------------------------------
HS_CODING_LESSONS = [
    {"id": "var", "title": "Variables & Printing", "skill": "Python",
     "explanation": "Variables store a piece of data under a name so you can reuse it. "
                     "`print()` shows text or values on screen.",
     "snippet": "name = \"Alex\"\nage = 16\nprint(\"Hello,\", name, \"- age\", age)"},
    {"id": "cond", "title": "If / Else Logic", "skill": "Logical Thinking",
     "explanation": "Conditionals let your program make decisions based on data.",
     "snippet": "age = 16\nif age >= 16:\n    print(\"You can start learning to drive!\")\nelse:\n    print(\"Almost there!\")"},
    {"id": "loop", "title": "Loops", "skill": "Python",
     "explanation": "Loops repeat an action without copy-pasting code.",
     "snippet": "for i in range(5):\n    print(\"Practice round\", i + 1)"},
    {"id": "func", "title": "Functions", "skill": "Python",
     "explanation": "Functions package up reusable logic you can call by name.",
     "snippet": "def greet(name):\n    return f\"Hi {name}, welcome to coding!\"\n\nprint(greet(\"Coder\"))"},
    {"id": "list", "title": "Lists", "skill": "Data Structures",
     "explanation": "Lists hold multiple values together, like a to-do list for your code.",
     "snippet": "skills = [\"Python\", \"Logic\", \"Math\"]\nfor s in skills:\n    print(\"Learning:\", s)"},
]

STEM_QUESTIONS = [
    {"id": "m1", "subject": "Math", "question": "What is 15% of 200?",
     "options": ["20", "30", "15", "45"], "answer": "30"},
    {"id": "m2", "subject": "Math", "question": "Solve for x: 2x + 6 = 18",
     "options": ["4", "5", "6", "8"], "answer": "6"},
    {"id": "l1", "subject": "Logic", "question": "If all Bloops are Razzies and all Razzies are Lazzies, are all Bloops definitely Lazzies?",
     "options": ["Yes", "No", "Not enough info", "Only sometimes"], "answer": "Yes"},
    {"id": "l2", "subject": "Logic", "question": "What comes next in the sequence: 2, 4, 8, 16, ?",
     "options": ["20", "24", "32", "18"], "answer": "32"},
    {"id": "s1", "subject": "Science", "question": "What gas do plants absorb from the air for photosynthesis?",
     "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Hydrogen"], "answer": "Carbon Dioxide"},
]

COMM_EXERCISES = [
    {"id": "c1", "title": "30-Second Introduction", "prompt": "Practice introducing yourself in 30 seconds: name, one interest, one goal."},
    {"id": "c2", "title": "Explain It Simply", "prompt": "Explain your favorite school subject to someone who has never heard of it."},
    {"id": "c3", "title": "Persuasive Pitch", "prompt": "Convince a friend to try a hobby you enjoy, in under a minute."},
    {"id": "c4", "title": "Storytelling", "prompt": "Describe the most interesting thing that happened to you this month."},
]


def score_stem_quiz(answers: dict):
    """answers: {question_id: selected_option}. Returns (score_pct, subject_breakdown)."""
    correct, total = 0, 0
    subject_correct, subject_total = {}, {}
    for q in STEM_QUESTIONS:
        chosen = answers.get(q["id"])
        if chosen is None:
            continue
        total += 1
        subject_total[q["subject"]] = subject_total.get(q["subject"], 0) + 1
        if chosen == q["answer"]:
            correct += 1
            subject_correct[q["subject"]] = subject_correct.get(q["subject"], 0) + 1
    score_pct = int(100 * correct / total) if total else 0
    breakdown = {
        s: int(100 * subject_correct.get(s, 0) / subject_total[s])
        for s in subject_total
    }
    return score_pct, breakdown


def compute_hs_skill_snapshot(coding_done: int, stem_score: int, comm_done: int, tag_scores: dict):
    """Build a real Skill Snapshot from actual student activity instead of
    placeholder numbers: coding lesson completion, latest STEM quiz score,
    communication exercises completed, and quiz interest weighting."""
    coding_pct = int(100 * coding_done / len(HS_CODING_LESSONS)) if HS_CODING_LESSONS else 0
    comm_pct = int(100 * comm_done / len(COMM_EXERCISES)) if COMM_EXERCISES else 0
    total_tags = sum(tag_scores.values()) if tag_scores else 0
    logic_pct = int(100 * tag_scores.get("Problem Solving", 0) / total_tags) if total_tags else 40
    math_pct = int(100 * tag_scores.get("Mathematics", 0) / total_tags) if total_tags else 40
    return {
        "Python / Coding": coding_pct,
        "STEM": stem_score,
        "Communication": comm_pct,
        "Logical Thinking": max(logic_pct, 20),
        "Mathematics": max(math_pct, 20),
    }


SCHOLARSHIP_LIST = [
    {"name": "NTSE (National Talent Search Examination)",
     "desc": "National-level scholarship exam for classes 10-12 recognizing academic talent across subjects."},
    {"name": "NMMS (National Means-cum-Merit Scholarship)",
     "desc": "Merit-cum-means scholarship supporting economically weaker students in classes 9-12."},
    {"name": "KVPY / INSPIRE Scholarship",
     "desc": "Support for students planning to pursue basic sciences after class 11/12."},
    {"name": "Science & Math Olympiads (NSEP/NSEC/NSEA/INMO)",
     "desc": "Olympiad pathways that build strong problem-solving portfolios for STEM careers."},
    {"name": "State Merit Scholarships",
     "desc": "Most state Departments of Pre-University/School Education run merit scholarships - check your state education portal."},
]


def run_beginner_code(code: str):
    """Execute simple beginner Python in a heavily restricted sandbox and
    capture printed output. Only safe builtins are exposed - no file, network,
    or import access. Intended for short educational snippets only."""
    import io
    import contextlib

    safe_builtins = {
        "print": print, "range": range, "len": len, "int": int, "str": str,
        "float": float, "bool": bool, "list": list, "dict": dict, "set": set,
        "sum": sum, "min": min, "max": max, "abs": abs, "round": round,
        "enumerate": enumerate, "sorted": sorted, "zip": zip,
    }
    output_buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(output_buffer):
            exec(code, {"__builtins__": safe_builtins}, {})
        return output_buffer.getvalue(), None
    except Exception as e:
        return output_buffer.getvalue(), f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------------------
# College: real test-driven coding challenges (DSA warm-ups)
# ---------------------------------------------------------------------------
CODING_CHALLENGES = [
    {
        "id": "two_sum", "title": "Two Sum",
        "prompt": "Write a function `solve(nums, target)` that returns the indices of the two "
                  "numbers in `nums` that add up to `target`, as a list `[i, j]`.",
        "starter": "def solve(nums, target):\n    # your code here\n    pass\n",
        "tests": [(([2, 7, 11, 15], 9), [0, 1]), (([3, 2, 4], 6), [1, 2]), (([1, 5, 3], 8), [1, 2])],
    },
    {
        "id": "reverse_string", "title": "Reverse a String",
        "prompt": "Write a function `solve(s)` that returns the string `s` reversed.",
        "starter": "def solve(s):\n    # your code here\n    pass\n",
        "tests": [(("hello",), "olleh"), (("TalentSphere",), "erehpStnelaT"), (("ab",), "ba")],
    },
    {
        "id": "fizzbuzz", "title": "FizzBuzz Count",
        "prompt": "Write a function `solve(n)` that returns how many numbers from 1 to n "
                  "(inclusive) are divisible by 3 or 5.",
        "starter": "def solve(n):\n    # your code here\n    pass\n",
        "tests": [((15,), 7), ((30,), 14), ((1,), 0)],
    },
]


def run_coding_challenge(code: str, challenge: dict):
    """Execute user code in the sandbox, then call solve(*args) against each
    test case. Returns (results, error) where results is a list of
    (args, expected, actual, passed) and error is a fatal exec error or None."""
    safe_builtins = {
        "print": print, "range": range, "len": len, "int": int, "str": str,
        "float": float, "bool": bool, "list": list, "dict": dict, "set": set,
        "sum": sum, "min": min, "max": max, "abs": abs, "round": round,
        "enumerate": enumerate, "sorted": sorted, "zip": zip, "reversed": reversed,
    }
    namespace = {}
    try:
        exec(code, {"__builtins__": safe_builtins}, namespace)
    except Exception as e:
        return [], f"{type(e).__name__}: {e}"

    solve = namespace.get("solve")
    if not callable(solve):
        return [], "No function named `solve` was found — check your function name."

    results = []
    for args, expected in challenge["tests"]:
        try:
            actual = solve(*args)
            results.append((args, expected, actual, actual == expected))
        except Exception as e:
            results.append((args, expected, f"{type(e).__name__}: {e}", False))
    return results, None


# ---------------------------------------------------------------------------
# High School: Aptitude Test (logic / math / verbal reasoning)
# ---------------------------------------------------------------------------
APTITUDE_QUESTIONS = [
    {"id": "a1", "category": "Logical Reasoning",
     "question": "If all Zips are Blops, and all Blops are Trons, are all Zips definitely Trons?",
     "options": ["Yes", "No", "Not enough info", "Only sometimes"], "answer": "Yes"},
    {"id": "a2", "category": "Logical Reasoning",
     "question": "What comes next: 3, 6, 12, 24, ?",
     "options": ["30", "36", "48", "27"], "answer": "48"},
    {"id": "a3", "category": "Numerical Ability",
     "question": "A train covers 180 km in 3 hours. What is its average speed?",
     "options": ["45 km/h", "60 km/h", "50 km/h", "40 km/h"], "answer": "60 km/h"},
    {"id": "a4", "category": "Numerical Ability",
     "question": "What is 25% of 320?",
     "options": ["60", "70", "80", "90"], "answer": "80"},
    {"id": "a5", "category": "Verbal Reasoning",
     "question": "Choose the word that is the odd one out: Happy, Joyful, Content, Gloomy",
     "options": ["Happy", "Joyful", "Content", "Gloomy"], "answer": "Gloomy"},
    {"id": "a6", "category": "Verbal Reasoning",
     "question": "Pick the correctly spelled word.",
     "options": ["Recieve", "Receive", "Receeve", "Receve"], "answer": "Receive"},
    {"id": "a7", "category": "Spatial / Pattern",
     "question": "Which shape logically completes the pattern: ▲ ■ ▲ ■ ?",
     "options": ["▲", "■", "●", "◆"], "answer": "▲"},
    {"id": "a8", "category": "Spatial / Pattern",
     "question": "A cube has how many faces?",
     "options": ["4", "6", "8", "12"], "answer": "6"},
]


def score_aptitude_quiz(answers: dict, questions=None):
    """answers: {question_id: selected_option}. Returns (overall_pct, category_scores)."""
    questions = questions if questions is not None else APTITUDE_QUESTIONS
    cat_correct, cat_total = {}, {}
    correct, total = 0, 0
    for q in questions:
        chosen = answers.get(q["id"])
        if chosen is None:
            continue
        total += 1
        cat = q["category"]
        cat_total[cat] = cat_total.get(cat, 0) + 1
        if chosen == q["answer"]:
            correct += 1
            cat_correct[cat] = cat_correct.get(cat, 0) + 1
    overall_pct = int(100 * correct / total) if total else 0
    category_scores = {c: int(100 * cat_correct.get(c, 0) / cat_total[c]) for c in cat_total}
    return overall_pct, category_scores


# ---------------------------------------------------------------------------
# High School: Personality Analysis (trait-based, lightweight Big-Five-ish)
# ---------------------------------------------------------------------------
PERSONALITY_QUESTIONS = [
    {"id": "p1", "question": "When faced with a new problem, you tend to...", "options": [
        ("Analyze it step by step before acting", "Analytical"),
        ("Brainstorm several creative solutions", "Creative"),
        ("Ask others for their opinions first", "Social"),
        ("Take charge and try something immediately", "Leadership"),
    ]},
    {"id": "p2", "question": "Your friends would describe you as...", "options": [
        ("Detail-oriented and organized", "Analytical"),
        ("Imaginative and original", "Creative"),
        ("Warm and easy to talk to", "Social"),
        ("Confident and decisive", "Leadership"),
    ]},
    {"id": "p3", "question": "In a team project, you prefer to...", "options": [
        ("Double-check facts and data", "Analytical"),
        ("Come up with the big idea", "Creative"),
        ("Keep everyone communicating well", "Social"),
        ("Direct who does what", "Leadership"),
    ]},
    {"id": "p4", "question": "Your ideal free-time activity is...", "options": [
        ("Solving puzzles or reading about how things work", "Analytical"),
        ("Drawing, writing, or making something new", "Creative"),
        ("Hanging out with a group of friends", "Social"),
        ("Organizing an event or leading a club", "Leadership"),
    ]},
    {"id": "p5", "question": "When you disagree with someone, you usually...", "options": [
        ("Lay out the logic behind your view", "Analytical"),
        ("Suggest an alternative approach", "Creative"),
        ("Try to understand their perspective first", "Social"),
        ("State your position clearly and push for a decision", "Leadership"),
    ]},
]

PERSONALITY_CAREER_HINTS = {
    "Analytical": "Careers like Data Scientist, AI Engineer, or Research Scientist reward this strength.",
    "Creative": "Careers like UI/UX Designer, Game Developer, or Product Designer suit this strength well.",
    "Social": "Careers like HR Specialist, Business Analyst, or Product Manager play to this strength.",
    "Leadership": "Careers like Entrepreneur, Product Manager, or Engineering Lead fit this strength.",
}


def score_personality_quiz(answers: dict):
    """answers: {question_id: chosen_tag}. Returns (trait_scores_dict, top_trait)."""
    trait_scores = {"Analytical": 0, "Creative": 0, "Social": 0, "Leadership": 0}
    for tag in answers.values():
        if tag in trait_scores:
            trait_scores[tag] += 1
    total = sum(trait_scores.values()) or 1
    trait_pct = {k: int(100 * v / total) for k, v in trait_scores.items()}
    top_trait = max(trait_pct, key=trait_pct.get)
    return trait_pct, top_trait


# ---------------------------------------------------------------------------
# High School: Course Recommendations (maps interest tags -> matching courses)
# ---------------------------------------------------------------------------
def recommend_courses_for_tags(tag_scores: dict, courses: list, top_n: int = 6):
    """Rank courses by relevance to the student's top interest tags, by
    routing tags through their mapped careers' required skills."""
    if not tag_scores:
        return courses[:top_n]
    top_tags = sorted(tag_scores, key=tag_scores.get, reverse=True)[:3]
    relevant_skills = set()
    for tag in top_tags:
        for career in INTEREST_CAREER_MAP.get(tag, []):
            relevant_skills.update(CAREER_SKILLS_MAP.get(career, []))
    ranked = [c for c in courses if c["skill_tag"] in relevant_skills]
    remaining = [c for c in courses if c not in ranked]
    return (ranked + remaining)[:top_n]


# ---------------------------------------------------------------------------
# College: Resume file parsing (PDF / DOCX) + improvement suggestions
# ---------------------------------------------------------------------------
def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    """Extract raw text from an uploaded PDF or DOCX resume."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    text = ""
    if ext == "pdf":
        try:
            import pdfplumber
            import io
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    text += (page.extract_text() or "") + "\n"
        except Exception:
            text = ""
        if not text.strip():
            try:
                import PyPDF2
                import io
                reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
                for page in reader.pages:
                    text += (page.extract_text() or "") + "\n"
            except Exception:
                pass
    elif ext == "docx":
        try:
            import docx
            import io
            document = docx.Document(io.BytesIO(file_bytes))
            text = "\n".join(p.text for p in document.paragraphs)
        except Exception:
            text = ""
    return text.strip()


def resume_improvement_suggestions(resume_text: str, missing_skills: list[str]) -> list[str]:
    """Rule-based, ATS-style improvement suggestions from the resume's raw text."""
    suggestions = []
    text = resume_text.strip()
    word_count = len(text.split())
    lower = text.lower()

    if word_count < 150:
        suggestions.append("Your resume looks quite short — add more detail on projects, internships, or coursework so recruiters and ATS systems have more to match against.")
    elif word_count > 900:
        suggestions.append("Your resume is on the longer side — tighten it to 1 page (2 max) by cutting anything not directly relevant to your target role.")

    if not re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text):
        suggestions.append("Add a professional email address near the top — some ATS systems flag resumes without clear contact info.")

    if not re.search(r"\d", text):
        suggestions.append("Add measurable outcomes (numbers, percentages, counts) to your bullet points — e.g. 'improved load time by 30%' is far stronger than 'improved performance'.")

    action_verbs = ["built", "developed", "designed", "led", "created", "implemented",
                     "improved", "optimized", "managed", "launched", "automated"]
    if not any(v in lower for v in action_verbs):
        suggestions.append("Start your project/experience bullets with strong action verbs (Built, Developed, Led, Automated) instead of passive phrasing.")

    if "project" not in lower:
        suggestions.append("Add a clear 'Projects' section — even academic or personal projects strengthen an entry-level resume significantly.")

    if "education" not in lower and "b.tech" not in lower and "degree" not in lower:
        suggestions.append("Make sure your Education section (degree, institution, year) is clearly labeled — ATS parsers look for this section heading.")

    if missing_skills:
        suggestions.append(
            f"Add these missing but relevant keywords if you genuinely have them: {', '.join(missing_skills[:5])}."
        )

    if not suggestions:
        suggestions.append("Solid resume overall — consider tailoring keywords slightly for each specific job description before applying.")

    return suggestions


# ---------------------------------------------------------------------------
# Professional module: AI Skill Assessment, Career Suggestions, Promotion
# Readiness, Salary Insights, Leadership Evaluation, Advanced Job Matching,
# AI Growth Report, 90-Day Action Plan.
# ---------------------------------------------------------------------------
PRO_SKILL_CATEGORIES = ["Backend Development", "System Design", "Cloud Computing", "DevOps", "Leadership"]

# Representative concrete skills used to translate a category rating into
# the same skill vocabulary as ROLE_SKILL_REQUIREMENTS / job_listings, so
# a self-rated category score of 60+ counts as "known" for that skill.
PRO_CATEGORY_SKILL_MAP = {
    "Backend Development": ["Python", "SQL", "APIs", "Object-Oriented Programming"],
    "System Design": ["System Design", "Microservices"],
    "Cloud Computing": ["AWS", "Cloud"],
    "DevOps": ["Docker", "Kubernetes", "Linux"],
    "Leadership": ["Leadership", "Communication Skills", "Roadmapping", "Mentoring"],
}

# Which categories matter most for each senior target role (used to rank
# Career Suggestions from a category-score profile).
PRO_ROLE_CATEGORY_WEIGHTS = {
    "Senior Backend Engineer": {"Backend Development": 0.5, "System Design": 0.3, "Cloud Computing": 0.1, "DevOps": 0.1, "Leadership": 0.0},
    "Backend Architect": {"Backend Development": 0.25, "System Design": 0.45, "Cloud Computing": 0.15, "DevOps": 0.15, "Leadership": 0.0},
    "Cloud Engineer": {"Backend Development": 0.1, "System Design": 0.15, "Cloud Computing": 0.45, "DevOps": 0.3, "Leadership": 0.0},
    "Engineering Lead": {"Backend Development": 0.1, "System Design": 0.2, "Cloud Computing": 0.05, "DevOps": 0.05, "Leadership": 0.6},
}


def score_pro_skill_assessment(category_scores: dict) -> int:
    """Simple average of the 5 category ratings (each 0-100) into one overall score."""
    vals = [category_scores.get(c, 0) for c in PRO_SKILL_CATEGORIES]
    return int(round(sum(vals) / len(vals))) if vals else 0


def known_skills_from_categories(category_scores: dict, threshold: int = 60) -> list[str]:
    """Any category rated at/above the threshold contributes its representative skills."""
    known = []
    for cat, skills in PRO_CATEGORY_SKILL_MAP.items():
        if category_scores.get(cat, 0) >= threshold:
            known.extend(skills)
    return known


def best_fit_role(category_scores: dict) -> str:
    """Pick the senior target role whose category-weight profile best matches the user's scores."""
    best_role, best_score = None, -1
    for role, weights in PRO_ROLE_CATEGORY_WEIGHTS.items():
        score = sum(category_scores.get(cat, 0) * w for cat, w in weights.items())
        if score > best_score:
            best_role, best_score = role, score
    return best_role or "Senior Backend Engineer"


def suggest_career_paths(category_scores: dict) -> list[tuple]:
    """Rank the 4 senior target roles by fit % against a category-score profile.
    Returns list of (role, fit_pct) sorted descending."""
    ranked = []
    for role, weights in PRO_ROLE_CATEGORY_WEIGHTS.items():
        fit = sum(category_scores.get(cat, 0) * w for cat, w in weights.items())
        ranked.append((role, int(round(fit))))
    ranked.sort(key=lambda x: -x[1])
    return ranked


def score_promotion_readiness(technical: int, leadership: int, communication: int, team_contribution: int) -> int:
    """Weighted promotion-readiness blend: technical work counts most, then leadership."""
    return int(round(0.35 * technical + 0.30 * leadership + 0.20 * communication + 0.15 * team_contribution))


# Rough India market salary bands (LPA) used for Salary Insights — illustrative
# benchmarks, not live market data.
SALARY_BENCHMARKS = {
    "Senior Backend Engineer": (14, 24),
    "Backend Architect": (24, 40),
    "Cloud Engineer": (12, 22),
    "Engineering Lead": (28, 45),
    "Software Developer (Entry Level)": (5, 9),
    "Data Analyst": (6, 12),
    "Full Stack Developer": (8, 16),
    "Cloud / DevOps Engineer": (10, 20),
    "AI/ML Engineer": (10, 22),
}


def salary_insight(current_salary: float, target_role: str, promotion_readiness: int = 70) -> dict:
    """Compares a self-reported current salary (LPA) to the market band for a
    target role, and estimates a growth range weighted by promotion readiness."""
    low, high = SALARY_BENCHMARKS.get(target_role, (8, 16))
    market_average = round((low + high) / 2, 1)
    # readiness scales how much of the market gap is realistically achievable soon
    achievable_gap = max(market_average - current_salary, 0) * (0.4 + 0.5 * (promotion_readiness / 100))
    expected_salary = round(current_salary + achievable_gap, 1)
    growth_pct = int(round(100 * achievable_gap / current_salary)) if current_salary > 0 else 0
    return {
        "current_salary": current_salary,
        "market_average": market_average,
        "market_range": (low, high),
        "expected_salary": expected_salary,
        "growth_pct": growth_pct,
    }


LEADERSHIP_EVAL_DIMENSIONS = ["Team Coordination", "Mentoring", "Decision Making", "Project Ownership"]


def score_leadership_evaluation(ratings: dict) -> int:
    vals = [ratings.get(d, 0) for d in LEADERSHIP_EVAL_DIMENSIONS]
    return int(round(sum(vals) / len(vals))) if vals else 0


def match_job_listings_advanced(known_skills: list[str], certifications: list[str], experience_years: float,
                                 listings: list[dict], top_n: int = 6):
    """Advanced match for experienced professionals: blends skill overlap (65%),
    certification overlap (20%), and an experience-fit bonus (15%) against each
    listing's required skills / description text."""
    known_l = {s.strip().lower() for s in known_skills if s.strip()}
    certs_l = " ".join(certifications).lower()
    scored = []
    for listing in listings:
        required = [s.strip() for s in (listing.get("required_skills") or "").split(",") if s.strip()]
        if required:
            skill_pct = 100 * sum(1 for r in required if r.lower() in known_l) / len(required)
        else:
            skill_pct = 0
        cert_hit = any(r.lower() in certs_l for r in required) or any(
            kw in certs_l for kw in ["aws", "docker", "kubernetes", "pmp", "scrum"]
        )
        cert_pct = 100 if cert_hit else 0
        exp_pct = 100 if experience_years >= 3 else max(0, experience_years / 3 * 100)
        match_pct = int(round(0.65 * skill_pct + 0.20 * cert_pct + 0.15 * exp_pct))
        scored.append((listing, min(match_pct, 100)))
    scored.sort(key=lambda x: -x[1])
    return scored[:top_n]


def build_growth_report(current_track: str, promotion_ready_pct: int, salary_growth_pct: int,
                         missing_skills: list[str], career_suggestions: list[tuple]) -> dict:
    """Synthesizes an AI Growth Report from already-computed pieces:
    current role, next best role, promotion-ready %, salary growth %,
    and top improvement areas."""
    next_best_role = career_suggestions[0][0] if career_suggestions else "Senior Backend Engineer"
    return {
        "current_role": current_track,
        "next_best_role": next_best_role,
        "promotion_ready_pct": promotion_ready_pct,
        "salary_growth_pct": salary_growth_pct,
        "improvement_areas": missing_skills[:5] if missing_skills else ["No major gaps detected — keep building depth."],
    }


def generate_90_day_plan(missing_skills: list[str]) -> dict:
    """Buckets missing skills into a 3-month plan (roughly 2 skills/month),
    falling back to a sensible default plan when there's nothing missing yet."""
    skills = missing_skills[:6] if missing_skills else ["AWS", "Docker & Kubernetes", "System Design & Microservices"]
    plan = {1: [], 2: [], 3: []}
    for i, skill in enumerate(skills):
        month = (i % 3) + 1
        plan[month].append(skill)
    for m in plan:
        if not plan[m]:
            plan[m] = ["Reinforce current strengths / mentor a teammate"]
    return plan


# ---------------------------------------------------------------------------
# College / Professional: LinkedIn Profile Analyzer
# Works on the text extracted from LinkedIn's own "Save to PDF" profile
# export, which always contains a predictable set of section headings
# (Summary, Experience, Education, Skills, etc.) — so completeness can be
# checked directly, and keyword strength scored the same way as a resume.
# ---------------------------------------------------------------------------
LINKEDIN_SECTION_CHECKLIST = [
    ("headline_about", "Headline / About summary", ["about", "summary"]),
    ("experience", "Experience", ["experience"]),
    ("education", "Education", ["education"]),
    ("skills", "Skills", ["top skills", "skills"]),
    ("certifications", "Certifications / Licenses", ["certification", "licenses"]),
    ("contact", "Contact info (email/phone/URL)", []),  # detected via regex, not heading
]


def analyze_linkedin_profile(text: str, target_role: str = "Software Developer (Entry Level)") -> dict:
    """
    Audits text extracted from a LinkedIn 'Save to PDF' profile export:
    - completeness_score: % of expected profile sections present
    - keyword_score: TF-IDF + keyword coverage of the target role's skills
      (same approach as analyze_resume_text, so scores are comparable)
    - overall_score: blended 0-100 score
    - sections: dict of section -> bool (present/missing) for a checklist UI
    - missing_skills / suggestions: actionable next steps
    """
    lower = text.lower()

    sections = {}
    for key, label, headings in LINKEDIN_SECTION_CHECKLIST:
        if key == "contact":
            sections[key] = bool(re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)) or "linkedin.com/in" in lower
        else:
            sections[key] = any(h in lower for h in headings)
    present_count = sum(1 for v in sections.values() if v)
    completeness_score = int(round(100 * present_count / len(sections))) if sections else 0

    # Reuse the resume TF-IDF/keyword approach so LinkedIn and resume scores
    # are directly comparable against the same target-role skill profile.
    keyword_score, missing_skills = analyze_resume_text(text, target_role)

    overall_score = int(round(0.5 * completeness_score + 0.5 * keyword_score))
    overall_score = max(5, min(overall_score, 100))

    suggestions = []
    if not sections["headline_about"]:
        suggestions.append("Add an 'About' summary to your LinkedIn — a strong 3-4 sentence pitch is one of the biggest factors recruiters weigh before opening your full profile.")
    if not sections["experience"]:
        suggestions.append("Add at least one Experience entry — internships, part-time work, or substantial projects all count and make your profile far more credible.")
    if not sections["education"]:
        suggestions.append("Add your Education entry (college, degree, years) — recruiters and LinkedIn's own search both weight this heavily.")
    if not sections["skills"]:
        suggestions.append("Add a Skills section and pin your top 5 — profiles with skills listed get significantly more recruiter searches.")
    if not sections["certifications"]:
        suggestions.append("List any certifications or online course completions — even free ones (Coursera, NPTEL) add credibility for an entry-level profile.")
    if not sections["contact"]:
        suggestions.append("Make sure your contact info (email or portfolio link) is visible on your profile so recruiters can reach you directly.")
    word_count = len(text.split())
    if word_count < 80:
        suggestions.append("Your exported profile looks quite sparse overall — LinkedIn profiles with more complete content rank higher in recruiter search.")
    if missing_skills:
        suggestions.append(f"Your profile doesn't mention these keywords relevant to '{target_role}': {', '.join(missing_skills[:5])}. Add them naturally into your About/Experience text if you genuinely have them.")
    headline_has_role_words = any(w.lower() in lower for w in target_role.replace("(Entry Level)", "").split())
    if not headline_has_role_words:
        suggestions.append(f"Consider mentioning your target role ('{target_role}') or closely related keywords in your headline — it's the single most search-weighted field on LinkedIn.")
    if not suggestions:
        suggestions.append("Strong, complete profile — keep it updated as you finish new projects, internships, or certifications.")

    return {
        "overall_score": overall_score,
        "completeness_score": completeness_score,
        "keyword_score": keyword_score,
        "sections": sections,
        "missing_skills": missing_skills,
        "suggestions": suggestions,
    }


# ---------------------------------------------------------------------------
# College / Professional: Internship & Job matching
# ---------------------------------------------------------------------------
def match_job_listings(known_skills: list[str], listings: list[dict], top_n: int = 6):
    """Rank job/internship listings by overlap between the user's known
    skills and each listing's required skills. Returns list of
    (listing, match_pct) sorted descending."""
    known_l = {s.strip().lower() for s in known_skills if s.strip()}
    scored = []
    for listing in listings:
        required = [s.strip() for s in (listing.get("required_skills") or "").split(",") if s.strip()]
        if not required:
            match_pct = 0
        else:
            matched = sum(1 for r in required if r.lower() in known_l)
            match_pct = int(100 * matched / len(required))
        scored.append((listing, match_pct))
    scored.sort(key=lambda x: -x[1])
    return scored[:top_n]


# ---------------------------------------------------------------------------
# College: Mock Interview question bank + feedback aggregation
# ---------------------------------------------------------------------------
MOCK_INTERVIEW_QUESTIONS = {
    "Software Developer (Entry Level)": [
        "Explain the difference between a list and a tuple in Python.",
        "What is the time complexity of binary search, and why?",
        "Describe how you would debug a program that crashes intermittently.",
        "Tell me about a project you're proud of and your specific contribution.",
    ],
    "Data Analyst": [
        "What is the difference between INNER JOIN and LEFT JOIN?",
        "How would you handle missing values in a dataset?",
        "Walk me through how you'd investigate a sudden drop in a key metric.",
        "Tell me about a time your analysis changed a decision.",
    ],
    "Full Stack Developer": [
        "What is the difference between a GET and a POST request?",
        "How does the browser rendering pipeline work, at a high level?",
        "Describe how you'd design the database for a simple to-do app.",
        "Tell me about a bug that took a long time to track down and how you found it.",
    ],
    "Cloud / DevOps Engineer": [
        "What is the difference between a container and a virtual machine?",
        "How would you design a CI/CD pipeline for a small team?",
        "Explain what 'infrastructure as code' means.",
        "Describe a time you diagnosed a production incident.",
    ],
    "AI/ML Engineer": [
        "What is overfitting, and how would you address it?",
        "Explain the difference between supervised and unsupervised learning.",
        "How would you evaluate a classification model beyond accuracy?",
        "Describe an ML project you've worked on and its biggest challenge.",
    ],
}


def get_mock_interview_questions(target_role: str):
    return MOCK_INTERVIEW_QUESTIONS.get(target_role, MOCK_INTERVIEW_QUESTIONS["Software Developer (Entry Level)"])


def offline_interview_feedback(question: str, answer: str):
    """Rule-based feedback used when no LLM key is connected."""
    words = len(answer.split())
    if words < 12:
        return f"Your answer is quite brief ({words} words) — try to add a concrete example or more reasoning.", 45
    if words > 150:
        return "Good depth, but try to be more concise — aim to answer in under a minute out loud.", 65
    has_example = any(w in answer.lower() for w in ["example", "instance", "project", "time when", "i built", "i worked"])
    if has_example:
        return "Good structure and length, with a concrete example — this is a strong interview answer.", 85
    return "Reasonable length and clarity — strengthen it further with a specific example from experience.", 70


def summarize_interview_session(qa_feedback: list):
    """qa_feedback: list of dicts with 'score'. Returns overall_score (int)."""
    if not qa_feedback:
        return 0
    return int(sum(item["score"] for item in qa_feedback) / len(qa_feedback))
