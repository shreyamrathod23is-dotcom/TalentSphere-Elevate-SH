# TalentSphere Elevate

One AI-powered platform that supports a person's career journey from school,
through college, and into professional life — built for the Infosys project
submission.

## Quality pass — no more fake numbers, no more stub tools

Every metric on every dashboard is now either real or honestly says it
isn't measured yet — nothing is hardcoded just to look good in a demo:

- **College — Coding Score** is now real: solve actual DSA challenges
  (Two Sum, Reverse a String, FizzBuzz Count) that run against real test
  cases in a sandboxed executor, and your score reflects challenges
  actually passed.
- **College — Resume Score** shows "Not yet scored" instead of a fake 78
  until you've actually run the ATS Checker.
- **College — Badges Earned** replaces the old hardcoded "Certificates: 3"
  with a real earned/total count.
- **College — Resume Builder** is a real tool now (was a stub): fill in
  your details, get an assembled draft, and score it against the ATS
  Checker in one click — instead of "coming in a future version."
- **Professional — Current Track** shows your actual latest target role
  from a real skill assessment, not a hardcoded "Python Dev."
- **Professional — Learning Streak** counts real distinct active days,
  not a hardcoded "23."
- **Professional — Career Switching Guide** is a real tool now (was a
  stub): pick two roles and get an actual transferable-skills breakdown,
  a gap list, a roadmap, and (with an API key) an AI-written switch
  strategy — instead of a one-line placeholder.
- **Admin dashboard** now has real quick-stat cards (Total Users, Career
  Paths, Courses, Most Active Segment) matching the visual style of the
  other dashboards, instead of jumping straight into raw tables.

## Interactivity upgrades (now across all three dashboards)

- **Hover motion everywhere** — toolkit cards, role cards, and buttons lift
  and shadow on hover/press instead of sitting static.
- **Step-by-step quizzes, everywhere:**
  - High School AI Career Quiz & STEM Quiz
  - College Technical Skill Quiz — instant ✅/❌ feedback per question
  - Professional Leadership Scenario Quiz — instant one-line reflection
    on each answer ("Strong leadership instinct" / "There's a bolder move
    here") before moving to the next scenario
  - All show a live animated progress bar ("Question 3 of 6") instead of
    one long scrollable form.
- **Real achievement badges on every dashboard** — earned live from actual
  activity, greyed out until earned:
  - High School: First Quiz, Code Runner, STEM Star, Communicator,
    Roadmap Starter, 3-Day Streak
  - College: Resume Scored, Skill Assessed, 80%+ Scorer, Study Buddy Chat
  - Professional: Skill Assessed, 80%+ Readiness, Scenario Quiz Done,
    Career Coach Chat
- **Animated readiness/XP bars** on every dashboard (High School XP-to-
  next-level, College Placement Readiness, Professional Promotion
  Readiness) instead of a static number.
- **Celebrations tied to real milestones** — confetti (`st.balloons()`)
  fires on: finishing the HS Career Quiz, scoring 80%+ on STEM, scoring
  80%+ on the College quiz or ATS resume check, and 80%+ scenario
  readiness — never on a timer or randomly.

## High School dashboard — fully built out

Per request, the **High School dashboard is fully functional end-to-end**
(College and Professional remain as before). Every tool is real, not a
placeholder:

- **AI Career Quiz** — live-generated, scored, saved
- **Future Skills Roadmap** — checkboxes persist to the database, show
  completion %, and link to a matching course when one exists
- **Coding for Beginners** — 5 real lessons (variables, conditionals, loops,
  functions, lists) with an editable code box that actually **runs your
  Python** in a restricted sandbox and shows real output, marking the
  lesson complete when it runs successfully
- **STEM Learning** — a real graded quiz (Math/Logic/Science) with a score
  and per-subject breakdown
- **Goal Tracker** — add your own custom goals (not a fixed list), track
  status, see a completion progress bar
- **Communication Skills** — real practice prompts with AI feedback (or
  structural feedback offline)
- **Scholarships & Olympiads** — a curated reference list (NTSE, NMMS,
  KVPY/INSPIRE, Olympiads, state scholarships)
- **AI Mentor Chatbot** — as before
- **Metrics row is now real data**: Career Match / Quiz Score come from your
  actual quiz result; Daily Streak counts distinct active days; Level/XP is
  computed from completed activities (Explorer → Achiever → Trailblazer)
- **Skill Snapshot chart** reflects actual coding lessons completed, STEM
  quiz score, and communication exercises done — not fixed placeholder bars

## Smarter AI features

Every quiz is now generated **live from the Claude API** when you connect a
key — not a fixed set of questions you'll see every time:

- **High School — AI Career Quiz:** Claude writes 6 fresh interest-based
  questions per attempt (different scenarios, different phrasing each time),
  scored into a ranked career match.
- **College — Technical Skill Quiz:** Claude writes 6 fresh graded
  multiple-choice questions targeted at your chosen role (SQL, Git, APIs,
  OOP, Data Structures, Python, Cloud, System Design), auto-detecting known
  vs. missing skills.
- **Professional — Leadership Scenario Quiz:** Claude writes 4 fresh
  workplace scenarios scored across Leadership / Technical Depth /
  Adaptability / Communication.
- Click **"🔄 New Questions"** on any quiz to pull a completely different
  live set instead of repeating the same one.
- **Without an API key**, every quiz still works — it falls back to a
  built-in fixed question bank, so the app is never blocked.
- **Real AI chatbot:** every "AI Mentor" / "AI Study Buddy" / "AI Career
  Coach" chat can talk to an actual Claude model. Open **"🤖 Connect a real
  AI mentor"** in the sidebar and paste your own Anthropic API key (get one
  at console.anthropic.com). The key is kept only in that browser session —
  it's never written to disk.
- **The chatbot actually answers questions even without a key.** Instead of
  deflecting to "check that tab," the offline mode uses a built-in
  knowledge base covering resumes, interviews, skill gaps, certifications,
  career switching, procrastination/burnout, coding, salary negotiation,
  internships, imposter syndrome, higher studies, and networking — with
  answers tailored to whether you're a High School, College, or
  Professional user. If nothing matches, it asks a clarifying question
  instead of giving a generic non-answer.
- Quiz results and mock-interview answers also get short AI-generated
  coaching explanations automatically once a key is connected.

## Design

This version's look and flow are matched to the team's own earlier demo:
dark navy sidebar, gradient banner dashboard headers, a 4-metric summary
row, a "toolkit" card grid per user type, and a two-column
chart + AI-suggestion section at the bottom of each dashboard.

**Demo accounts (same as the original demo):**
| Role | Email | Password |
|---|---|---|
| High School Student | school@demo.com | demo123 |
| College Student | college@demo.com | demo123 |
| Working Professional | pro@demo.com | demo123 |
| Administrator | admin@demo.com | demo123 |

Each demo account is pre-seeded with sample activity (quiz results, resume
score, skill assessment) so every dashboard looks populated the moment you
log in — no need to click through the tools first.

## What's included (MVP scope)

This is a working first version covering the core flow from the project
brief. Every feature is functional, not a mockup:

| Area | Implemented |
|---|---|
| Auth | Secure signup/login (SQLite, hashed passwords) |
| High School | Live AI Career Quiz, real Coding Lessons (sandboxed Python), graded STEM Quiz, persistent Skills Roadmap, custom Goal Tracker, Communication practice, Scholarships list, AI Mentor Chatbot |
| College | ATS-style Resume Checker (TF-IDF + keyword scoring), Skill Gap Analysis, Placement Readiness Score, Weekly Learning Roadmap, Mock Interview practice, Daily Coding Challenge preview |
| Professional | Skill Assessment, Promotion Readiness Score, Certification Suggestions, Industry Trend Dashboard, AI Career Coach |
| Common | Learning Dashboard, Progress Tracking (charts), Dark Mode, Notifications |
| Admin | Manage Users, Career Paths, Courses, Notifications, Analytics |

The "AI" is implemented with rule-based logic + `scikit-learn` (TF-IDF /
cosine similarity for resume scoring), plus optional real Claude-powered
chat/coaching when you add an API key (see "Smarter AI features" above).
Everything works with **zero API keys** by default.

## Project structure

```
talentsphere/
├── app.py          # Streamlit UI + routing (all dashboards)
├── db.py           # SQLite models & queries
├── ai_engine.py     # Recommendation / scoring / quiz / skill-gap logic
├── llm_client.py    # Real AI chat via Anthropic API + offline fallback
├── requirements.txt
└── talentsphere.db  # created automatically on first run
```

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`.

**Demo admin login:** `admin@demo.com` / `demo123`
(created automatically on first run — see the Demo Accounts table above for
the other three roles)

## Suggested next steps for your team

1. **Report generation** — add `ReportLab` to export weekly progress /
   resume reports as PDF (library is already listed in the tech stack).
2. **Real mock interviews** — record answers and score with an LLM.
3. **Auth hardening** — move from SHA-256 to `bcrypt`/`passlib` before any
   real deployment.
4. **Deploy** — Streamlit Community Cloud, or containerize with Docker for
   an Infosys internal demo link.
5. **Future scope from the brief** — voice assistant, mobile app,
   gamification (badges/XP), forums, GitHub/job portal integration are all
   natural additions once the core flow is approved.

## Notes for your presentation

This MVP intentionally keeps every "AI" feature transparent and explainable
(interest-mapping tables, TF-IDF similarity, rule-based skill-gap %) rather
than opaque — this is usually easier to defend in a college/Infosys review
than a black-box call to an external API, and it means the demo works with
no internet dependency or API costs.

## Latest update — Full High School & College feature set + PDF Reports

**High School module — new tools added:**
- Student Profile (editable: school, class, age, subjects, hobbies)
- Aptitude Test (graded logic/numerical/verbal/spatial reasoning, step-by-step with instant feedback)
- Personality Analysis (Analytical / Creative / Social / Leadership trait quiz)
- Skill Tracker (live chart built from real coding/STEM/communication activity)
- Course Recommendations (courses matched to your top interest tags from the Career Quiz)
- Progress Dashboard (one view of XP, streak, all completed tasks, and assessment history)
- **Full Report** — downloadable PDF summarizing profile, career quiz results, aptitude & personality
  scores, skill snapshot, learning roadmap, goals, and badges

**College module — new tools added:**
- Student Profile (editable: college, degree, department, CGPA, skills, target role)
- Resume Upload (real PDF/DOCX upload with AI text extraction, ATS scoring, and improvement
  suggestions — not just paste-in text)
- Resume Improvement Suggestions (rule-based: length, contact info, quantified impact, action verbs,
  missing sections, missing keywords) — now shown on both the upload flow and the paste-in ATS Checker
- Mock Interview — upgraded to a multi-question, step-by-step flow per target role with AI (or offline)
  feedback and a score after every answer, plus a consolidated overall interview readiness summary
- Internship Recommendations — ranked by skill match against a seeded internship listings dataset
- LinkedIn Profile Analyzer — upload your LinkedIn "Save to PDF" export for a completeness + keyword score against your target role
- Networking Tracker — log recruiter/alumni outreach and track response status
- **Full Report** — downloadable PDF summarizing profile, resume/ATS score, skill gap analysis, coding
  progress, mock interview feedback, LinkedIn profile score, and networking outreach summary

Reports are generated with `report.py` (fpdf2) and downloaded directly from each dashboard's toolkit —
no page reload required.

## Professional module — fully built out (12-feature spec)

The Working Professional dashboard now implements every feature from the project brief, each backed
by real, persisted data (nothing hardcoded):

- **Professional Profile** — current role, experience, skills, certifications, career goal
- **AI Skill Assessment** — self-rated 0-100 across Backend Development, System Design, Cloud
  Computing, DevOps, and Leadership; drives Current Track and Career Suggestions
- **Career Suggestions** — Senior Backend Engineer / Backend Architect / Cloud Engineer / Engineering
  Lead ranked by fit % against your skill profile
- **Promotion Readiness** — weighted blend of Technical Skills, Leadership, Communication, and Team
  Contribution; drives the dashboard's top Promotion Readiness metric
- **Salary Insights** — current salary vs. market average band for your target role, with an
  achievable growth estimate weighted by promotion readiness
- **Industry Trend Recommendations** — AWS, Docker, Kubernetes, Microservices, System Design demand chart
- **Certification Suggestions** — role-aware, including AWS Solutions Architect, Docker Certified
  Associate, and Certified Kubernetes Administrator
- **Leadership Evaluation** — self-rated Team Coordination, Mentoring, Decision Making, Project Ownership
- **Advanced Job Matching** — ranks real seeded Professional job listings by skill overlap,
  certification match, and years of experience (not just keyword overlap)
- **AI Growth Report** — Current Role, Next Best Role, Promotion Ready %, Salary Growth %, and
  Improvement Areas, synthesized from the tools above (with an optional AI-written narrative)
- **90-Day Action Plan** — a real, persisted checklist bucketing your skill gaps into 3 months
- **Full Report** — one PDF pulling together the profile, every assessment, career suggestions, job
  matches, the growth report, and the 90-day plan


