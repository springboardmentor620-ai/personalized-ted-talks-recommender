"""
auth.py - simple login / sign-up for TED Discover (Streamlit)

- Passwords are salted + hashed (PBKDF2-SHA256). Never stored in plain text.
- Accounts live in a local SQLite file: data/users.db
- Existing users from user_interactions.csv get accounts automatically:
      username: user_<id>   password: ted@123
- New sign-ups have user_id = None (cold start) and get content-based
  recommendations from the talks they like.
"""

import hashlib
import hmac
import os
import sqlite3
from pathlib import Path

import streamlit as st

DB_PATH = Path(__file__).resolve().parent / "data" / "users.db"
ITERATIONS = 200_000
DEFAULT_PASSWORD = "ted@123"


# ============================================================
# DATABASE
# ============================================================

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                user_id INTEGER
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS likes (
                username TEXT NOT NULL,
                talk_id TEXT NOT NULL,
                PRIMARY KEY (username, talk_id)
            )
            """
        )


# ============================================================
# PASSWORDS
# ============================================================

def _hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)


def create_user(username: str, password: str, user_id=None):
    """Returns (ok: bool, message: str)."""
    username = username.strip().lower()

    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    salt = os.urandom(16)
    pw_hash = _hash_password(password, salt)

    try:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO users (username, salt, password_hash, user_id) "
                "VALUES (?, ?, ?, ?)",
                (username, salt, pw_hash, user_id),
            )
    except sqlite3.IntegrityError:
        return False, "That username is already taken."

    return True, "Account created."


def authenticate(username: str, password: str):
    """Returns {'username', 'user_id'} or None."""
    username = username.strip().lower()

    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

    if row is None:
        return None

    attempt = _hash_password(password, row["salt"])
    if not hmac.compare_digest(attempt, row["password_hash"]):
        return None

    return {"username": row["username"], "user_id": row["user_id"]}


# ============================================================
# PRE-REGISTERED USERS (the users already in user_interactions.csv)
# ============================================================

def seed_existing_users(user_ids, default_password: str = DEFAULT_PASSWORD):
    """
    Create an account for every existing user_id that does not have one yet.
    Username: user_<id>   (e.g. user_1, user_2 ... user_100)
    Password: default_password (same for everyone - fine for a demo)
    Runs only for missing accounts, so it is slow only the first time.
    """
    with _connect() as conn:
        existing = {
            r["username"] for r in conn.execute("SELECT username FROM users")
        }

    missing = [int(uid) for uid in user_ids if f"user_{int(uid)}" not in existing]
    if not missing:
        return

    rows = []
    for uid in missing:
        salt = os.urandom(16)
        rows.append(
            (f"user_{uid}", salt, _hash_password(default_password, salt), uid)
        )

    with _connect() as conn:
        conn.executemany(
            "INSERT OR IGNORE INTO users (username, salt, password_hash, user_id) "
            "VALUES (?, ?, ?, ?)",
            rows,
        )


# ============================================================
# LIKED TALKS (used for cold-start users)
# ============================================================

def add_like(username: str, talk_id):
    with _connect() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO likes (username, talk_id) VALUES (?, ?)",
            (username, str(talk_id)),
        )


def remove_like(username: str, talk_id):
    with _connect() as conn:
        conn.execute(
            "DELETE FROM likes WHERE username = ? AND talk_id = ?",
            (username, str(talk_id)),
        )


def get_likes(username: str):
    with _connect() as conn:
        rows = conn.execute(
            "SELECT talk_id FROM likes WHERE username = ?", (username,)
        ).fetchall()
    return [r["talk_id"] for r in rows]


# ============================================================
# STREAMLIT UI
# ============================================================

def get_current_user():
    return st.session_state.get("auth_user")


def auth_gate(valid_user_ids=None):
    """
    Call at the top of a page. If nobody is logged in, shows the login /
    sign-up forms and stops the page. Otherwise returns the user dict.

    valid_user_ids: the IDs from user_interactions.csv. An account
    (user_<id>, password ted@123) is created for each one the first time.
    """
    init_db()

    user = get_current_user()
    if user is not None:
        return user

    if valid_user_ids is not None:
        with st.spinner("Setting up existing user accounts (first run only)..."):
            seed_existing_users(valid_user_ids)

    st.markdown("## Welcome to TED Discover")
    st.caption("Log in to get recommendations based on your profile.")

    tab_login, tab_signup = st.tabs(["Log in", "Sign up"])

    with tab_login:
        if valid_user_ids is not None:
            st.info(
                f"Existing users: username **user_<ID>** (for example "
                f"**user_{int(sorted(valid_user_ids)[0])}**), "
                f"password **{DEFAULT_PASSWORD}**."
            )

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")

        if submitted:
            user = authenticate(username, password)
            if user is None:
                st.error("Invalid username or password.")
            else:
                st.session_state["auth_user"] = user
                st.rerun()

    with tab_signup:
        with st.form("signup_form"):
            new_username = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            created = st.form_submit_button("Create account")

        if created:
            if new_password != confirm:
                st.error("Passwords do not match.")
            else:
                # New accounts have no history yet (user_id=None) -> cold start
                ok, msg = create_user(new_username, new_password, None)
                if ok:
                    st.success(msg + " Now switch to the Log in tab.")
                else:
                    st.error(msg)

    st.stop()


def logout_button():
    user = get_current_user()
    if user is None:
        return

    with st.sidebar:
        st.caption(f"Signed in as **{user['username']}**")
        if st.button("Log out"):
            st.session_state.pop("auth_user", None)
            st.rerun()