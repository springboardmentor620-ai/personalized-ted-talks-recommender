import pandas as pd
from pathlib import Path

from database import get_connection


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR.parent / "ted_talks_categorized.csv"

INTERACTION_WEIGHTS = {
    "liked": 3,
    "completed": 2,
    "saved": 2,
    "watched": 1,
    "skipped": -1,
    "disliked": -3
}


# ==========================================
# 2. LOAD TED TALK DATASET
# ==========================================

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}"
    )

ted_data = pd.read_csv(DATASET_PATH)

ted_data["title"] = (
    ted_data["title"]
    .fillna("")
    .astype(str)
)

ted_data["tags"] = (
    ted_data["tags"]
    .fillna("")
    .astype(str)
)

ted_data["categories"] = (
    ted_data["categories"]
    .fillna("Other")
    .astype(str)
)

# Normalize titles for matching
ted_data["normalized_title"] = (
    ted_data["title"]
    .str.strip()
    .str.lower()
)


# ==========================================
# 3. GET USER INTERACTIONS
# ==========================================

def get_user_history(user_id: str):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                talk_title,
                interaction_type
            FROM interactions
            WHERE user_id = ?
        """, (user_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:

        connection.close()


# ==========================================
# 4. ANALYZE USER INTERESTS
# ==========================================

def analyze_user_interests(user_id: str):

    interactions = get_user_history(user_id)

    if not interactions:

        return {
            "status": "success",
            "user_id": user_id,
            "message": "No interaction history available",
            "total_interactions": 0,
            "category_interests": {},
            "tag_interests": {}
        }

    category_scores = {}
    tag_scores = {}

    matched_talks = 0
    unmatched_talks = []

    seen = set()
    for interaction in interactions:

        title = (
            str(interaction["talk_title"])
            .strip()
            .lower()
        )

        interaction_type = interaction["interaction_type"]

        key = (title, interaction_type)
        if key in seen:
            continue
        seen.add(key)

        weight = INTERACTION_WEIGHTS.get(
            interaction_type,
            0
        )

        if weight == 0:
            continue

        # Match actual TED Talk
        matched_data = ted_data[
            ted_data["normalized_title"] == title
        ]

        if matched_data.empty:

            unmatched_talks.append(
                interaction["talk_title"]
            )

            continue

        matched_talks += 1

        talk = matched_data.iloc[0]

        # ----------------------------------
        # CATEGORY INTEREST
        # ----------------------------------

        categories = [
            item.strip()
            for item in talk["categories"].split("|")
            if item.strip()
        ]

        for category in categories:

            category_scores[category] = (
                category_scores.get(category, 0)
                + weight
            )

        # ----------------------------------
        # TAG INTEREST
        # ----------------------------------

        tags = [
            item.strip().lower()
            for item in talk["tags"].split(",")
            if item.strip()
        ]

        for tag in tags:

            tag_scores[tag] = (
                tag_scores.get(tag, 0)
                + weight
            )

    # Sort by interest score
    category_scores = dict(
        sorted(
            category_scores.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )

    tag_scores = dict(
        sorted(
            tag_scores.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )

    return {
        "status": "success",
        "user_id": user_id,
        "total_interactions": len(interactions),
        "matched_talks": matched_talks,
        "unmatched_talks": unmatched_talks,
        "category_interests": category_scores,
        "tag_interests": tag_scores
    }


# ==========================================
# 5. GET TOP USER INTERESTS
# ==========================================

def get_top_interests(user_id: str, limit: int = 5):

    if limit < 1:
        raise ValueError("Limit must be at least 1")

    results = analyze_user_interests(user_id)

    categories = results["category_interests"]

    positive_interests = {
        category: score
        for category, score in categories.items()
        if score > 0
    }

    return dict(
        list(positive_interests.items())[:limit]
    )