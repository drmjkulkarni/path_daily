
import streamlit as st
import json
import os
from datetime import datetime, date
import hashlib

# ── Config ──────────────────────────────────────────────────────────────────
DATA_FILE = "lessons.json"
ADMIN_PASSWORD = "nephro2026"   # Change this before deploying!
CATEGORIES = ["Nephrology", "Pharmacology", "Electrolytes", "AKI", 
               "CKD", "Dialysis", "Transplant", "General Medicine", "General Pathology", "Systemic Pathology"]

# ── Helpers ─────────────────────────────────────────────────────────────────
def load_lessons():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_lessons(lessons):
    with open(DATA_FILE, "w") as f:
        json.dump(lessons, f, indent=2)

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

ADMIN_HASH = hash_password(ADMIN_PASSWORD)

# ── Page Setup ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Daily Dose – Pathology Lessons",
    page_icon="🩺",
    layout="wide"
)

# ── Sidebar Navigation ───────────────────────────────────────────────────────
st.sidebar.title("🩺 Daily Dose")
st.sidebar.markdown("*Pathology lessons for residents*")
page = st.sidebar.radio("Navigate", ["📖 Today's Lesson", "📚 Archive", "🔐 Admin Post"])

lessons = load_lessons()

# ════════════════════════════════════════════════════════════════════════════
# PAGE 1 — TODAY'S LESSON
# ════════════════════════════════════════════════════════════════════════════
if page == "📖 Today's Lesson":
    st.title("📖 Today's Lesson")
    today_str = date.today().isoformat()

    # Filter for today's lessons
    todays = [l for l in lessons if l["date"] == today_str]

    if not todays:
        st.info("No lesson posted yet for today. Check back soon! 📅")
    else:
        for lesson in reversed(todays):
            st.markdown(f"### {lesson['title']}")
            st.caption(f"📂 {lesson['category']}  |  🗓️ {lesson['date']}  |  ✍️ {lesson.get('author', 'Dr. Kulkarni')}")
            st.markdown("---")
            st.markdown(lesson["content"])

            # MCQ Section
            if lesson.get("mcq_question"):
                st.markdown("#### 🧠 Quick MCQ")
                q = lesson["mcq_question"]
                opts = lesson["mcq_options"]
                ans_key = f"mcq_{lesson['id']}"
                choice = st.radio(q, opts, index=None, key=ans_key)
                if choice:
                    if choice == lesson["mcq_answer"]:
                        st.success("✅ Correct! " + lesson.get("mcq_explanation", ""))
                    else:
                        st.error(f"❌ Incorrect. The correct answer is: **{lesson['mcq_answer']}**. " +
                                 lesson.get("mcq_explanation", ""))
            st.markdown("---")

# ════════════════════════════════════════════════════════════════════════════
# PAGE 2 — ARCHIVE
# ════════════════════════════════════════════════════════════════════════════
elif page == "📚 Archive":
    st.title("📚 Lesson Archive")

    # Filters
    col1, col2 = st.columns(2)
    with col1:
        selected_cat = st.selectbox("Filter by Category", ["All"] + CATEGORIES)
    with col2:
        search_term = st.text_input("🔍 Search lessons", placeholder="e.g., hyponatremia")

    filtered = lessons.copy()
    if selected_cat != "All":
        filtered = [l for l in filtered if l["category"] == selected_cat]
    if search_term:
        filtered = [l for l in filtered if
                    search_term.lower() in l["title"].lower() or
                    search_term.lower() in l["content"].lower()]

    filtered = sorted(filtered, key=lambda x: x["date"], reverse=True)

    if not filtered:
        st.warning("No lessons found.")
    else:
        st.markdown(f"**{len(filtered)} lesson(s) found**")
        for lesson in filtered:
            with st.expander(f"📌 {lesson['date']}  —  {lesson['title']}  [{lesson['category']}]"):
                st.markdown(lesson["content"])
                if lesson.get("mcq_question"):
                    st.markdown(f"**MCQ:** {lesson['mcq_question']}")
                    for opt in lesson["mcq_options"]:
                        marker = "✅" if opt == lesson["mcq_answer"] else "•"
                        st.markdown(f"{marker} {opt}")

# ════════════════════════════════════════════════════════════════════════════
# PAGE 3 — ADMIN POST
# ════════════════════════════════════════════════════════════════════════════
elif page == "🔐 Admin Post":
    st.title("🔐 Post a New Lesson")

    # Session-based login
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        pwd = st.text_input("Enter Admin Password", type="password")
        if st.button("Login"):
            if hash_password(pwd) == ADMIN_HASH:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Incorrect password.")
    else:
        st.success("✅ Logged in as Admin")
        if st.button("Logout"):
            st.session_state.authenticated = False
            st.rerun()

        st.markdown("---")
        with st.form("post_lesson_form", clear_on_submit=True):
            title    = st.text_input("Lesson Title *", placeholder="e.g., Understanding Hyperkalemia")
            category = st.selectbox("Category *", CATEGORIES)
            author   = st.text_input("Author", value="Dr. Kulkarni")
            post_date = st.date_input("Post Date", value=date.today())
            content  = st.text_area("Lesson Content (Markdown supported) *", height=300,
                                     placeholder="Write the lesson here. **Bold**, *italic*, bullet points supported.")

            st.markdown("#### 🧠 MCQ (Optional)")
            mcq_q    = st.text_input("Question")
            mcq_a    = st.text_input("Option A")
            mcq_b    = st.text_input("Option B")
            mcq_c    = st.text_input("Option C")
            mcq_d    = st.text_input("Option D")
            mcq_ans  = st.selectbox("Correct Answer", ["", "A", "B", "C", "D"])
            mcq_exp  = st.text_area("Explanation (optional)", height=80)

            submitted = st.form_submit_button("🚀 Publish Lesson Now")

        if submitted:
            if not title or not content:
                st.error("Title and Content are required.")
            else:
                option_map = {"A": mcq_a, "B": mcq_b, "C": mcq_c, "D": mcq_d}
                new_lesson = {
                    "id":        datetime.now().strftime("%Y%m%d%H%M%S"),
                    "title":     title,
                    "category":  category,
                    "author":    author,
                    "date":      post_date.isoformat(),
                    "content":   content,
                    "mcq_question":    mcq_q if mcq_q else None,
                    "mcq_options":     [mcq_a, mcq_b, mcq_c, mcq_d] if mcq_q else [],
                    "mcq_answer":      option_map.get(mcq_ans, "") if mcq_ans else None,
                    "mcq_explanation": mcq_exp if mcq_exp else ""
                }
                lessons.append(new_lesson)
                save_lessons(lessons)
                st.success(f"✅ Lesson **'{title}'** published successfully for {post_date}!")
                st.balloons()
