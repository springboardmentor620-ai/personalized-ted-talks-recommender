import json

from database import get_connection


# ==========================================
# 1. CREATE USER PROFILE
# ==========================================

def create_user_profile(
    user_id: str,
    learning_goal: str,
    preferred_topics: list,
    skill_level: str,
    daily_learning_minutes: int = 30
):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO users (
                user_id,
                learning_goal,
                preferred_topics,
                skill_level,
                daily_learning_minutes
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            learning_goal,
            json.dumps(preferred_topics),
            skill_level,
            daily_learning_minutes
        ))

        connection.commit()

        return {
            "status": "success",
            "message": "User profile created successfully"
        }

    except Exception as e:

        connection.rollback()

        raise ValueError(str(e))

    finally:

        connection.close()


# ==========================================
# 2. GET USER PROFILE
# ==========================================

def get_user_profile(user_id: str):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None:
            return None

        profile = dict(user)

        profile["preferred_topics"] = json.loads(
            profile["preferred_topics"]
        )

        return profile

    finally:

        connection.close()


# ==========================================
# 3. UPDATE USER PROFILE
# ==========================================

def update_user_profile(
    user_id: str,
    learning_goal: str,
    preferred_topics: list,
    skill_level: str,
    daily_learning_minutes: int
):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            UPDATE users

            SET
                learning_goal = ?,
                preferred_topics = ?,
                skill_level = ?,
                daily_learning_minutes = ?

            WHERE user_id = ?

        """, (
            learning_goal,
            json.dumps(preferred_topics),
            skill_level,
            daily_learning_minutes,
            user_id
        ))

        connection.commit()

        return cursor.rowcount > 0

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()