import os
import sqlite3
from pathlib import Path


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = Path(os.environ.get("TED_DATABASE_PATH", BASE_DIR / "ted_agent.db"))


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_connection():

    connection = sqlite3.connect(DATABASE_PATH, timeout=15)

    connection.row_factory = sqlite3.Row

    # Enable foreign key constraints
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ==========================================
# 3. INITIALIZE DATABASE
# ==========================================

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # --------------------------------------
    # USERS TABLE
    # --------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (

            user_id TEXT PRIMARY KEY,

            learning_goal TEXT,

            preferred_topics TEXT,

            skill_level TEXT,

            daily_learning_minutes INTEGER DEFAULT 30,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    # --------------------------------------
    # INTERACTIONS TABLE
    # --------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interactions (

            interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id TEXT NOT NULL,

            talk_title TEXT NOT NULL,

            speaker_name TEXT,

            interaction_type TEXT NOT NULL,

            watch_duration INTEGER DEFAULT 0,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id)
                REFERENCES users(user_id)

        )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_interactions_user ON interactions(user_id, interaction_id)")
    connection.commit()

    connection.close()

    print("TED AI Agent database initialized successfully!")


# ==========================================
# 4. RUN DATABASE INITIALIZATION
# ==========================================

if __name__ == "__main__":

    initialize_database()