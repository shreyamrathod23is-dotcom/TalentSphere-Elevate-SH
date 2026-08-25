"""
TalentSphere Elevate - LLM Client
Powers the AI Mentor / AI Career Coach chat AND the quizzes with a real
model (Anthropic Claude) when the user supplies their own API key. Falls
back to rule-based replies / a fixed question bank when no key is present,
so the app always works either way.

The API key is entered in the sidebar at runtime and kept only in
st.session_state for that browser session - it is never written to disk.
"""
import json
import re
import streamlit as st

DEFAULT_MODEL = "claude-haiku-4-5-20251001"

INTEREST_TAGS = ["Mathematics", "Computers", "Science", "Art & Design",
                  "Business", "Communication", "Problem Solving", "Gaming"]
SKILL_TAGS = ["SQL", "Git", "APIs", "Object-Oriented Programming",
               "Data Structures", "Python", "Cloud/DevOps", "System Design"]
SCENARIO_DIMENSIONS = ["Leadership", "Technical Depth", "Adaptability", "Communication"]


def has_llm_key() -> bool:
    return bool(st.session_state.get("llm_api_key"))


def _get_client():
    key = st.session_state.get("llm_api_key")
    if not key:
        return None
    try:
        import anthropic
        return anthropic.Anthropic(api_key=key)
    except Exception:
        return None


def _build_system_prompt(user: dict, context_label: str, profile_summary: str) -> str:
    return (
        "You are the AI Mentor inside TalentSphere Elevate, a career-guidance "
        f"platform. You're talking with {user.get('name', 'the user')}, a "
        f"{context_label.replace('_', ' ')}. Be encouraging, specific, and concise "
        "(under ~150 words). Ground your advice in the data below when relevant, "
        "and point them to the right tab/tool in the app when appropriate.\n\n"
        f"User context:\n{profile_summary}"
    )


# ---------------------------------------------------------------------------
# Offline knowledge base — used when no API key is connected. Each entry is
# real, substantive advice (not just "go check that tab"), so the mentor
# actually answers questions instead of deflecting to the UI.
# ---------------------------------------------------------------------------
_KB = [
    (["resume", "cv"], {
        "high_school": "You likely don't need a full resume yet — focus on building things worth listing later: a school project, a coding exercise, a club leadership role, or a small competition. Start a simple running list of what you do and learn now; it becomes your first resume in a couple of years.",
        "college": "Keep it to one page. Lead each bullet with an action verb and a number where possible ('Built a REST API that cut response time by 30%' beats 'Worked on backend'). Cut anything generic like 'hard-working team player.' Run it through the ATS Resume Checker tool above to catch missing keywords for your target role.",
        "professional": "At your stage, your resume should read like an impact log, not a job description — quantify outcomes (revenue, time saved, team size led) rather than listing duties. Trim anything older than ~10 years unless it's directly relevant. The Resume Update tool can help you refresh it against a new target role.",
    }),
    (["interview"], {
        "high_school": "For any interview (even a school one), the basics matter most: research who you're talking to, prepare 2-3 questions to ask them, and practice saying your answers out loud, not just thinking them. Use the AI Mentor here to rehearse — I can play interviewer if you want.",
        "college": "Structure technical answers with the STAR method (Situation, Task, Action, Result) even for coding questions — explain your reasoning out loud, not just the final code. For HR rounds, prepare a real story for 'tell me about a challenge you faced.' Practice with the Mock Interview tool above.",
        "professional": "At this stage, interviewers are testing judgment as much as skill — be ready to discuss a decision you'd make differently in hindsight, and to talk about impact in business terms, not just technical terms. The Leadership Scenario Quiz is good practice for this kind of judgment-based questioning.",
    }),
    (["skill gap", "missing skill", "what skill", "which skill"], {
        "_default": "The fastest way to find real gaps (not guessed ones) is to take a graded skill quiz rather than self-report — self-assessment is usually inaccurate in both directions. Try the Technical Skill Quiz or Skill Assessment tool above; it'll show exactly which skills you've demonstrated vs. which need work, plus a week-by-week plan to close the gap.",
    }),
    (["certification", "cert "], {
        "_default": "Certifications are most valuable when they're either (a) required to pass an ATS filter for a specific role, or (b) proof of a skill you can't easily demonstrate otherwise (like cloud infrastructure). They're less valuable as a substitute for real projects. Check the Certifications tool above — suggestions there are matched to a specific target role rather than generic.",
    }),
    (["career switch", "change career", "switch career", "switching career", "pivot to", "pivot my career"], {
        "professional": "A career switch is easier when you switch one axis at a time — same industry/new role, or same role/new industry — rather than both at once. Map your transferable skills honestly first (the Skill Assessment tool helps here), then target roles that value what you already have while you build the gap skills.",
        "_default": "Before switching, get real signal, not just a hunch: talk to 2-3 people already doing the target role, or try a small project in that space. It's cheaper to find out you don't like it before switching than after.",
    }),
    (["procrastinat", "motivat", "lazy", "can't focus", "cant focus", "stuck", "burnt out", "burnout"], {
        "_default": "This is common and usually a sign the task feels too big, not that you're lazy. Break whatever you're avoiding into a piece small enough to do in 10 minutes, and just do that piece — momentum usually follows. If it's ongoing burnout rather than one task, that's worth taking seriously; talk to someone you trust about workload, not just pushing through.",
    }),
    (["coding", "programming", "learn to code", "learn python"], {
        "high_school": "Start with small, visible projects instead of tutorials alone — a calculator, a guessing game, a simple quiz app. Tutorials teach syntax; projects teach you how to actually solve problems, which is the real skill. Try the Coding for Beginners tool above — it runs real Python right in the browser.",
        "_default": "Consistency beats intensity here — 30 focused minutes daily beats a single 5-hour weekend session for retention. Build something real rather than only completing exercises; it forces you to debug, which is where the actual learning happens.",
    }),
    (["salary", "pay", "compensation", "negotiat"], {
        "_default": "Always let the employer name a number first if you can. Research a realistic range beforehand (Levels.fyi, Glassdoor, or asking people in similar roles) so you're not anchoring to a guess. If negotiating, ask for the whole package (base, bonus, equity, start date) before settling any single number — it gives you more room to trade.",
    }),
    (["internship"], {
        "_default": "Apply broadly and early — internship cycles often close faster than people expect, sometimes 6+ months ahead. A smaller company or a less 'prestigious' internship where you do real, visible work usually teaches more and looks just as good as a big-name internship where you're stuck on a small siloed task.",
    }),
    (["imposter", "not good enough", "not smart enough", "everyone is better"], {
        "_default": "Almost everyone in a room feels this at some point, especially early in a field — it's a sign you're paying attention to how much there is to learn, not a sign you don't belong. Track concrete evidence of your own progress (a before/after skill quiz score, a project you finished) rather than comparing your inside experience to everyone else's outside performance.",
    }),
    (["higher studies", "masters", "further study", "grad school", "postgrad"], {
        "college": "Higher studies make the most sense when there's a specific gap a job can't fill for you (research access, a credential a target role requires, a subject you want to go deep on) — not as a default 'safe' next step. Try to talk to 2-3 people who did the program you're considering and ask what they'd do differently.",
    }),
    (["network", "linkedin", "connections"], {
        "_default": "The highest-value networking is usually the least 'networky' — reaching out to ask a specific, well-researched question about someone's actual work, not a generic 'let's connect.' People respond far more to specificity and genuine curiosity than to a cold pitch.",
    }),
]


def _match_kb(prompt: str, context_label: str):
    p = prompt.lower()
    for keywords, replies in _KB:
        if any(kw in p for kw in keywords):
            return replies.get(context_label) or replies.get("_default") or next(iter(replies.values()))
    return None


def fallback_reply(prompt: str, context_label: str = "_default") -> str:
    """Substantive offline reply used when no API key is configured. Tries
    to actually answer the question from a small built-in knowledge base
    before falling back to a general-purpose but still real answer."""
    matched = _match_kb(prompt, context_label)
    if matched:
        return matched

    p = prompt.lower()
    if "switch" in p and "career" in p:
        switch_match = _match_kb("career switch", context_label)
        if switch_match:
            return switch_match
    if "skill" in p:
        return "Take a graded skill quiz rather than guessing — the Technical Skill Quiz / Skill Assessment tool above shows exactly what you've demonstrated vs. what's missing, plus a plan to close the gap."
    if "career" in p or "job" in p or "role" in p:
        return "Start from evidence, not a hunch: take the Career Quiz / Skill Assessment above to see what your interests and current skills actually point toward, then narrow from a ranked list rather than a single guess."

    return (
        "That's a specific question, and I want to give you a real answer rather than a generic one — "
        "could you say a bit more about what you're trying to decide or figure out? In the meantime, "
        "the tools above (quiz, skill assessment, resume checker) can give you data-backed answers on "
        "the most common questions. Tip: adding an Anthropic API key in the sidebar lets me answer "
        "anything in real depth instead of matching from a fixed list."
    )


def chat(prompt: str, user: dict, context_label: str, history: list, profile_summary: str = "") -> str:
    """
    history: list of (role, content) tuples, oldest first, NOT including the new prompt.
    Returns the assistant's reply text.
    """
    client = _get_client()
    if client is None:
        return fallback_reply(prompt, context_label)

    try:
        messages = [{"role": role, "content": content} for role, content in history]
        messages.append({"role": "user", "content": prompt})
        response = client.messages.create(
            model=DEFAULT_MODEL,
            max_tokens=400,
            system=_build_system_prompt(user, context_label, profile_summary),
            messages=messages,
        )
        return "".join(block.text for block in response.content if hasattr(block, "text"))
    except Exception:
        return f"(Live AI request failed — showing offline guidance instead.)\n\n{fallback_reply(prompt, context_label)}"


def _extract_json(text: str):
    """Strip markdown code fences and parse the first JSON array/object found."""
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    match = re.search(r"(\[.*\]|\{.*\})", text, re.DOTALL)
    if match:
        text = match.group(1)
    return json.loads(text)


def _call_json(system: str, user_prompt: str, max_tokens: int = 1200):
    client = _get_client()
    if client is None:
        return None
    try:
        response = client.messages.create(
            model=DEFAULT_MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user_prompt}],
        )
        text = "".join(block.text for block in response.content if hasattr(block, "text"))
        return _extract_json(text)
    except Exception:
        return None


def generate_hs_quiz(n: int = 6):
    """Live-generate a fresh set of career-interest quiz questions.
    Returns a list shaped like ai_engine.HS_QUIZ_QUESTIONS, or None on failure."""
    system = (
        "You write short, fun career-interest quiz questions for high school students. "
        "Output ONLY a valid JSON array, no prose, no markdown fences."
    )
    prompt = (
        f"Generate {n} multiple-choice questions (4 options each) that reveal a student's "
        f"interests. Each option must map to exactly one of these tags: {INTEREST_TAGS}. "
        "Vary the questions each time - use different everyday scenarios, hobbies, and "
        "school situations. Return JSON as a list of objects:\n"
        '[{"id": "q1", "question": "...", "options": [["option text", "tag"], ...4 options]}, ...]'
    )
    data = _call_json(system, prompt)
    if not data:
        return None
    try:
        return [{"id": item["id"], "question": item["question"],
                  "options": [(opt[0], opt[1]) for opt in item["options"]]} for item in data]
    except (KeyError, IndexError, TypeError):
        return None


def generate_tech_quiz(target_role: str = "Software Developer (Entry Level)", n: int = 6):
    """Live-generate a fresh graded technical MCQ quiz for the given target role.
    Returns a list shaped like ai_engine.TECH_QUIZ_QUESTIONS, or None on failure."""
    system = (
        "You write short technical multiple-choice quiz questions for college students "
        "preparing for placements. Output ONLY a valid JSON array, no prose, no fences."
    )
    prompt = (
        f"Generate {n} multiple-choice questions (4 options each) testing practical knowledge "
        f"relevant to becoming a '{target_role}'. Cover a mix of: {SKILL_TAGS}. Vary difficulty "
        "and phrasing each time. Return JSON as a list of objects:\n"
        '[{"id": "t1", "question": "...", "options": ["opt1","opt2","opt3","opt4"], '
        '"answer": "the exact correct option text", "skill": "skill tag"}, ...]'
    )
    data = _call_json(system, prompt)
    if not data:
        return None
    try:
        return [{"id": item["id"], "question": item["question"], "options": item["options"],
                  "answer": item["answer"], "skill": item["skill"]} for item in data]
    except (KeyError, TypeError):
        return None


def generate_scenario_quiz(n: int = 4):
    """Live-generate a fresh workplace scenario quiz.
    Returns a list shaped like ai_engine.SCENARIO_QUIZ_QUESTIONS, or None on failure."""
    system = (
        "You write realistic workplace scenario questions to assess a working "
        "professional's leadership and technical judgment. Output ONLY a valid JSON "
        "array, no prose, no fences."
    )
    prompt = (
        f"Generate {n} workplace scenario questions, each with 4 response options. Each "
        f"option should get a maturity score from 1 (poor judgment) to 4 (excellent judgment). "
        f"Each question maps to one dimension from: {SCENARIO_DIMENSIONS}. Vary the scenarios "
        "each time (deadlines, conflict, mentoring, technical trade-offs, etc). Return JSON:\n"
        '[{"id": "s1", "question": "...", "dimension": "Leadership", '
        '"options": [["option text", 1], ["option text", 3], ["option text", 4], ["option text", 2]]}, ...]'
    )
    data = _call_json(system, prompt)
    if not data:
        return None
    try:
        return [{"id": item["id"], "question": item["question"], "dimension": item["dimension"],
                  "options": [(opt[0], int(opt[1])) for opt in item["options"]]} for item in data]
    except (KeyError, IndexError, TypeError, ValueError):
        return None
