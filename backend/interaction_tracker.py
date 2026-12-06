from database import get_connection


# ==========================================
# 1. VALID INTERACTION TYPES
# ==========================================

VALID_INTERACTIONS = [
    "watched",
    "liked",
    "disliked",
    "skipped",
    "completed",
    "saved"
]


# ==========================================
# 2. RECORD USER INTERACTION
# ==========================================

def record_interaction(
    user_id: str,
    talk_title: str,
    speaker_name: str,
    interaction_type: str,
    watch_duration: int = 0
):

    if interaction_type not in VALID_INTERACTIONS:
        raise ValueError("Invalid interaction type")

    if watch_duration < 0:
        raise ValueError("Watch duration cannot be negative")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("BEGIN IMMEDIATE")
        if interaction_type in {"liked", "saved", "completed", "disliked"}:
            cursor.execute("SELECT 1 FROM interactions WHERE user_id=? AND lower(trim(talk_title))=lower(trim(?)) AND lower(trim(COALESCE(speaker_name,'')))=lower(trim(?)) AND interaction_type=?", (user_id, talk_title, speaker_name, interaction_type))
            if cursor.fetchone():
                connection.commit()
                return {"status": "success", "message": "Interaction already recorded"}
        if interaction_type in {"liked", "disliked"}:
            opposite = "disliked" if interaction_type == "liked" else "liked"
            cursor.execute("DELETE FROM interactions WHERE user_id=? AND lower(trim(talk_title))=lower(trim(?)) AND lower(trim(COALESCE(speaker_name,'')))=lower(trim(?)) AND interaction_type=?", (user_id, talk_title, speaker_name, opposite))

        cursor.execute("""
            INSERT INTO interactions (
                user_id,
                talk_title,
                speaker_name,
                interaction_type,
                watch_duration
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            talk_title,
            speaker_name,
            interaction_type,
            watch_duration
        ))

        connection.commit()

        return {
            "status": "success",
            "message": "Interaction recorded successfully"
        }

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# ==========================================
# 3. GET USER INTERACTION HISTORY
# ==========================================

def get_user_interactions(user_id: str):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT *
            FROM interactions
            WHERE user_id = ?
            ORDER BY created_at DESC, interaction_id DESC
        """, (user_id,))

        interactions = cursor.fetchall()

        return [dict(row) for row in interactions]

    finally:

        connection.close()


# ==========================================
# 4. GET INTERACTIONS BY TYPE
# ==========================================

def get_interactions_by_type(
    user_id: str,
    interaction_type: str
):

    if interaction_type not in VALID_INTERACTIONS:
        raise ValueError("Invalid interaction type")

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT *
            FROM interactions
            WHERE user_id = ?
            AND interaction_type = ?
            ORDER BY created_at DESC, interaction_id DESC
        """, (user_id, interaction_type))

        interactions = cursor.fetchall()

        return [dict(row) for row in interactions]

    finally:

        connection.close()


# ==========================================
# 5. GET USER INTERACTION SUMMARY
# ==========================================

def get_interaction_summary(user_id: str):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT
                interaction_type,
                COUNT(*) AS total
            FROM interactions
            WHERE user_id = ?
            GROUP BY interaction_type
        """, (user_id,))

        results = cursor.fetchall()

        summary = {
            interaction: 0
            for interaction in VALID_INTERACTIONS
        }

        for row in results:

            summary[row["interaction_type"]] = row["total"]

        return summary

    finally:

        connection.close()

def remove_interaction(user_id, talk_title, speaker_name, interaction_type):
    if interaction_type not in {"liked", "saved", "disliked", "completed"}:
        raise ValueError("This interaction cannot be removed")
    connection = get_connection()
    try:
        with connection:
            cursor = connection.execute("DELETE FROM interactions WHERE user_id=? AND lower(trim(talk_title))=lower(trim(?)) AND lower(trim(COALESCE(speaker_name,'')))=lower(trim(?)) AND interaction_type=?", (user_id, talk_title, speaker_name, interaction_type))
        return {"status": "success", "removed": cursor.rowcount}
    finally:
        connection.close()
