import streamlit as st
import pandas as pd
from main import (
    fetch_candidates,
    parse_jd,
    evaluate_candidate,
    simulate_candidate_interest,
    score_interest,
    compute_final_score
)

st.set_page_config(page_title="AI Talent Scout", layout="wide")

# ---------------- SESSION STATE ----------------
if "results" not in st.session_state:
    st.session_state.results = None

if "selected_candidate" not in st.session_state:
    st.session_state.selected_candidate = None

# ---------------- UI STYLING ----------------
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #0f172a, #1e293b);
    color: white;
}

.stButton button {
    background: linear-gradient(90deg, #22c55e, #4ade80);
    border-radius: 10px;
    color: black;
    font-weight: bold;
}

.block {
    padding: 15px;
    border-radius: 12px;
    background: #1e293b;
    margin-bottom: 15px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ----------------
st.title("🚀 AI Talent Scouting Agent")

# ---------------- JD INPUT ----------------
jd_text = st.text_area(
    "Enter Job Description",
    "Looking for a C++ developer with STL and multithreading, 2 years experience, based in Delhi"
)

# ---------------- ANALYZE ----------------
if st.button("Analyze Candidates"):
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
            "skills": ", ".join(c["skills"]),
            "experience": c["experience"],
            "location": c["location"],
            "matched_skills": ", ".join(explanation["matched_skills"]),
            "interest": interest_text,
            "final_score": final_score
        })

    df = pd.DataFrame(results).sort_values(by="final_score", ascending=False)
    st.session_state.results = df

# ---------------- SHOW RESULTS ----------------
if st.session_state.results is not None:

    df = st.session_state.results

    st.success("Analysis complete ✅")

    # -------- TOP 3 --------
    st.subheader("🏆 Top 3 Candidates")
    st.dataframe(df.head(3), use_container_width=True)

    # -------- ALL --------
    st.subheader("📋 All Candidates")
    st.dataframe(df, use_container_width=True)

    # -------- VIEW DETAILS --------
    st.markdown("<div id='details'></div>", unsafe_allow_html=True)
    st.subheader("🔍 View Details")

    selected_name = st.selectbox(
        "Select Candidate",
        df["name"],
        key="candidate_select"
    )

    st.session_state.selected_candidate = selected_name

    # -------- AUTO SCROLL FIX --------
    st.markdown("""
        <script>
            document.getElementById('details').scrollIntoView({behavior: 'smooth'});
        </script>
    """, unsafe_allow_html=True)

    # -------- DETAILS CARD --------
    selected = df[df["name"] == selected_name].iloc[0]

    st.markdown(f"""
    <div class="block">
        <h3>👤 {selected['name']}</h3>
        <p>⭐ <b>Final Score:</b> {selected['final_score']}</p>
        <p>💼 <b>Experience:</b> {selected['experience']} years</p>
        <p>📍 <b>Location:</b> {selected['location']}</p>
        <p>🛠 <b>Skills:</b> {selected['skills']}</p>
        <p>✅ <b>Matched Skills:</b> {selected['matched_skills']}</p>
        <p>💬 <b>Interest:</b> {selected['interest']}</p>
    </div>
    """, unsafe_allow_html=True)

    # -------- MESSAGE --------
    st.subheader("💬 Send Message")

    msg = st.text_input("Type your message")

    if st.button("Send Message"):
        if msg:
            st.success(f"Message sent to {selected_name}: {msg}")
        else:
            st.warning("Please type a message")