# app.py
"""
Family AI Harmony System — Main app launcher
Developer: Soumya
Single-file bootstrap that loads pages from /pages.
"""
import os, json, re, time
from pathlib import Path
import streamlit as st

# Ensure data files exist
Path("family_data.json").touch(exist_ok=True)
Path("users.json").touch(exist_ok=True)
Path("usage.json").touch(exist_ok=True)

# ---------------------------
# Config
# ---------------------------
st.set_page_config(page_title="Family AI Harmony System", layout="wide", initial_sidebar_state="expanded")
APP_NAME = "Family AI Harmony System"

# Optional OpenAI
try:
    import openai
except Exception:
    openai = None

OPENAI_KEY = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY", None))
USE_OPENAI = False
if OPENAI_KEY and openai is not None:
    openai.api_key = OPENAI_KEY
    USE_OPENAI = True

# Optional TTS
try:
    from gtts import gTTS
    import base64
    TTS_AVAILABLE = True
except Exception:
    TTS_AVAILABLE = False

# ---------------------------
# Auth module (demo)
# ---------------------------
import hashlib
def read_json_safe(p):
    try:
        with open(p, "r", encoding="utf-8") as f:
            txt = f.read().strip()
            return json.loads(txt) if txt else {}
    except Exception:
        return {}
def write_json_safe(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)

USERS_FILE = "users.json"
USAGE_FILE = "usage.json"

def hash_password(password: str, salt=None):
    if salt is None:
        salt = hashlib.sha256(str(time.time()).encode()).hexdigest()[:16]
    h = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${h}"

def verify_password(stored, password):
    try:
        salt, h = stored.split("$")
        return hashlib.sha256((salt + password).encode()).hexdigest() == h
    except Exception:
        return False

def register_user(username, password):
    users = read_json_safe(USERS_FILE)
    if username in users:
        return False
    users[username] = hash_password(password)
    write_json_safe(USERS_FILE, users)
    return True

def authenticate(username, password):
    users = read_json_safe(USERS_FILE)
    if username not in users:
        return False
    return verify_password(users[username], password)

def login_user(username):
    usage = read_json_safe(USAGE_FILE)
    logged = usage.get("logged_in", {})
    logged[username] = int(time.time())
    usage["logged_in"] = logged
    events = usage.get("events", [])
    events.append({"user": username, "event": "login", "ts": int(time.time())})
    usage["events"] = events
    write_json_safe(USAGE_FILE, usage)

def logout_user(username):
    usage = read_json_safe(USAGE_FILE)
    logged = usage.get("logged_in", {})
    if username in logged:
        logged.pop(username)
    usage["logged_in"] = logged
    events = usage.get("events", [])
    events.append({"user": username, "event": "logout", "ts": int(time.time())})
    usage["events"] = events
    write_json_safe(USAGE_FILE, usage)

def currently_active_users(timeout_seconds=3600):
    usage = read_json_safe(USAGE_FILE)
    logged = usage.get("logged_in", {})
    now = int(time.time())
    active = [u for u, ts in logged.items() if now - int(ts) <= timeout_seconds]
    return active

# ---------------------------
# Theme & style selector (A-E + Dual)
# ---------------------------
def apply_style(style_choice, theme_choice):
    # minimal CSS per style — adjust colors as needed
    css = "<style>"
    if style_choice.startswith("A"):
        css += "body{font-family:Inter, sans-serif;}"
    if style_choice.startswith("B"):
        css += ".stApp{background:linear-gradient(180deg,#fff7ed,#fffaf0);}"
    if style_choice.startswith("C"):
        css += ".stApp{background:linear-gradient(180deg,#e0f7fa,#f1f8e9);}"
    if style_choice.startswith("D"):
        css += ".stApp{background:#0b1226;color:#e6eef6;}"
    if style_choice.startswith("E") and theme_choice=="dark":
        css += ".stApp{background:#071026;color:#e6eef6;}"
    css += "</style>"
    st.markdown(css, unsafe_allow_html=True)

# ---------------------------
# Sidebar: auth, theme, navigation
# ---------------------------
if "user" not in st.session_state:
    st.session_state["user"] = None

st.sidebar.title(APP_NAME)
st.sidebar.markdown("Developer: **Soumya**")
st.sidebar.markdown("---")

# Theme & style
st.sidebar.subheader("Appearance")
style_choice = st.sidebar.selectbox("Style (A–E)", ["A_Professional","B_Friendly","C_Vibrant","D_Dark","E_Dual"])
theme_choice = st.sidebar.selectbox("Theme", ["light","dark"])
apply_style(style_choice, theme_choice)

st.sidebar.markdown("---")
# Auth UI
st.sidebar.subheader("Account")
auth_mode = st.sidebar.radio("Mode", ["Login","Register","Guest"], index=0)
if auth_mode == "Register":
    r_user = st.sidebar.text_input("Username", key="reg_u")
    r_pass = st.sidebar.text_input("Password", type="password", key="reg_p")
    if st.sidebar.button("Create Account"):
        if r_user.strip() == "" or r_pass.strip()=="":
            st.sidebar.error("Enter username & password.")
        else:
            ok = register_user(r_user.strip(), r_pass.strip())
            if ok:
                st.sidebar.success("Account created. Please Login.")
            else:
                st.sidebar.error("Username exists.")
elif auth_mode == "Login":
    l_user = st.sidebar.text_input("Username", key="login_u")
    l_pass = st.sidebar.text_input("Password", type="password", key="login_p")
    if st.sidebar.button("Login"):
        if authenticate(l_user.strip(), l_pass.strip()):
            st.session_state["user"] = l_user.strip()
            login_user(l_user.strip())
            st.sidebar.success(f"Logged in as {l_user.strip()}")
        else:
            st.sidebar.error("Invalid credentials.")
else:
    if st.sidebar.button("Continue as Guest"):
        st.session_state["user"] = "Guest"
if st.session_state.get("user"):
    st.sidebar.markdown(f"**Active:** {st.session_state['user']}")
    if st.sidebar.button("Logout"):
        logout_user(st.session_state['user'])
        st.session_state["user"] = None
        st.sidebar.info("Logged out.")

st.sidebar.markdown("---")
st.sidebar.write("OpenAI:", "✅" if USE_OPENAI else "❌")

# ---------------------------
# Navigation (pages are in /pages)
# ---------------------------
pages = {
    "Dashboard": "pages/01_dashboard.py",
    "Emotional Detector": "pages/02_emotional_detector.py",
    "Conversation Helper": "pages/03_conversation_helper.py",
    "Conflict Analyzer": "pages/04_conflict_analyzer.py",
    "Story Maker": "pages/05_story_maker.py",
    "Family Time Tracker": "pages/06_family_time_tracker.py",
    "Kindness Counter": "pages/07_kindness_counter.py",
    "Goal Setting": "pages/08_goal_setting.py",
    "Feedback Analyzer": "pages/09_feedback_analyzer.py",
    "AI Magician": "pages/10_ai_magician.py",
    "Document Automation": "pages/11_document_automation.py",
    "Reconfiguration": "pages/12_reconfiguration.py",
    "Communication Coach": "pages/13_communication_coach.py",
    "Positive Reinforcement": "pages/14_positive_reinforcement.py",
    "Workshops & Resources": "pages/15_workshops_resources.py",
    "Privacy & Settings": "pages/16_privacy_settings.py"
}

page = st.sidebar.selectbox("Open page", list(pages.keys()))

# Dynamically run the page file
page_file = pages.get(page)
if page_file and os.path.exists(page_file):
    with open(page_file, "r", encoding="utf-8") as f:
        code = f.read()
    exec(compile(code, page_file, "exec"), globals())
else:
    st.write("Page not found. Make sure you created files in /pages folder.")

st.markdown("---")
st.caption(f"Built by Soumya • {APP_NAME} • Demo app (not a substitute for professional counseling).")