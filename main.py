import json

# -----------------------------
# LOAD CANDIDATES
# -----------------------------
def fetch_candidates():
    with open("candidates.json", "r") as f:
        return json.load(f)


# -----------------------------
# PARSE JOB DESCRIPTION
# -----------------------------
def parse_jd(jd_text):
    jd_text = jd_text.lower()

    skills = []
    skill_list = ["c++", "stl", "multithreading", "python", "java", "django", "spring"]

    for skill in skill_list:
        if skill in jd_text:
            skills.append(skill.upper() if skill != "c++" else "C++")

    experience = 0
    for i in range(1, 10):
        if str(i) in jd_text:
            experience = i
            break

    location = "Delhi" if "delhi" in jd_text else (
        "Bangalore" if "bangalore" in jd_text else "Unknown"
    )

    return {
        "skills": skills,
        "experience": experience,
        "location": location
    }


# -----------------------------
# MATCHING FUNCTIONS
# -----------------------------
def compute_skill_alignment(candidate_skills, jd_skills):
    candidate_set = set(s.lower() for s in candidate_skills)
    jd_set = set(s.lower() for s in jd_skills)

    overlap = candidate_set & jd_set

    if not jd_set:
        return 0.0, []

    score = len(overlap) / len(jd_set)

    if len(overlap) == 0:
        score *= 0.2

    return score, list(overlap)


def compute_experience_alignment(candidate_exp, required_exp):
    if required_exp == 0:
        return 1.0

    ratio = candidate_exp / required_exp

    if ratio >= 1:
        return 1.0
    elif ratio >= 0.7:
        return 0.7
    else:
        return 0.3


def compute_location_alignment(candidate_loc, jd_loc):
    return 1.0 if candidate_loc.lower() == jd_loc.lower() else 0.6


# -----------------------------
# EVALUATE CANDIDATE
# -----------------------------
def evaluate_candidate(candidate, jd):
    skill_score, matched_skills = compute_skill_alignment(
        candidate["skills"], jd["skills"]
    )

    exp_score = compute_experience_alignment(
        candidate["experience"], jd["experience"]
    )

    loc_score = compute_location_alignment(
        candidate["location"], jd["location"]
    )

    match_score = (0.5 * skill_score) + (0.25 * exp_score) + (0.15 * loc_score)

    if skill_score == 0:
        match_score *= 0.3

    explanation = {
        "matched_skills": matched_skills,
        "skill_score": round(skill_score, 2),
        "experience_score": round(exp_score, 2),
        "location_score": round(loc_score, 2)
    }

    return round(match_score, 2), explanation


# -----------------------------
# INTEREST
# -----------------------------
def simulate_candidate_interest(candidate, jd):
    overlap = len(set([s.lower() for s in candidate["skills"]]) &
                  set([s.lower() for s in jd["skills"]]))

    if overlap >= 2:
        return "Interested"
    elif overlap == 1:
        return "Open"
    else:
        return "Not Interested"


def score_interest(response):
    if response == "Interested":
        return 0.9
    elif response == "Open":
        return 0.5
    else:
        return 0.2


# -----------------------------
# FINAL SCORE
# -----------------------------
def compute_final_score(match_score, interest_score):
    return round((0.7 * match_score) + (0.3 * interest_score), 2)


# -----------------------------
# PIPELINE
# -----------------------------
def run_pipeline(jd_text):
    candidates = fetch_candidates()
    jd = parse_jd(jd_text)

    results = []

    for c in candidates:
        match_score, explanation = evaluate_candidate(c, jd)

        interest_text = simulate_candidate_interest(c, jd)
        interest_score = score_interest(interest_text)

        final_score = compute_final_score(match_score, interest_score)

        results.append({
            "name": c["name"],
            "skills": c["skills"],
            "final_score": final_score,
            "interest": interest_text,
            "explanation": explanation
        })

    return sorted(results, key=lambda x: x["final_score"], reverse=True)