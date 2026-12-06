import pandas as pd
import numpy as np
from pathlib import Path

from recommender import search_talks
from interest_analyzer import analyze_user_interests
from user_profile import get_user_profile
from interaction_tracker import get_user_interactions


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR.parent / "ted_talks_categorized.csv"

ted_data = pd.read_csv(DATASET_PATH)

ted_data["title"] = ted_data["title"].fillna("").astype(str)
ted_data["tags"] = ted_data["tags"].fillna("").astype(str)
ted_data["categories"] = ted_data["categories"].fillna("Other").astype(str)

ted_data["normalized_title"] = (
    ted_data["title"].str.strip().str.lower()
)


def normalize_score(value):
    return float(np.tanh(float(value) / 5))


def get_personalized_query(user_id):

    profile = get_user_profile(user_id)
    interests = analyze_user_interests(user_id)

    query_parts = []

    if profile:

        learning_goal = profile.get("learning_goal")

        if learning_goal:
            query_parts.append(learning_goal)

        preferred_topics = profile.get("preferred_topics", [])

        if isinstance(preferred_topics, list):
            query_parts.extend(preferred_topics)

    category_interests = interests.get("category_interests", {})
    tag_interests = interests.get("tag_interests", {})

    positive_categories = [
        category
        for category, score in category_interests.items()
        if score > 0
    ]

    positive_tags = [
        tag
        for tag, score in tag_interests.items()
        if score > 0
    ]

    query_parts.extend(positive_categories[:5])
    query_parts.extend(positive_tags[:10])

    query = " ".join(dict.fromkeys(query_parts))

    if not query.strip():
        query = "Technology Science Education Innovation"

    return query


def get_personalized_recommendations(user_id, n=10):

    if n < 1:
        raise ValueError("Number of recommendations must be at least 1")

    # 1. Analyze user interests
    interests = analyze_user_interests(user_id)

    category_scores = interests.get("category_interests", {})
    tag_scores = interests.get("tag_interests", {})

    # 2. Generate personalized search query
    query = get_personalized_query(user_id)

    # 3. Get candidates from existing Hybrid V2 model
    candidates = search_talks(query, n=max(n * 5, 50))

    if candidates is None or candidates.empty:
        return {
            "status": "success",
            "user_id": user_id,
            "message": "No recommendations found",
            "recommendations": []
        }

    candidates = candidates.copy()

    # 4. Retrieve previous user interactions
    interactions = get_user_interactions(user_id)

    excluded_titles = {
        str(item["talk_title"]).strip().lower()
        for item in interactions
        if item["interaction_type"] in [
            "completed",
            "disliked",
            "skipped"
        ]
    }

    candidates["normalized_title"] = (
        candidates["title"].fillna("").astype(str).str.strip().str.lower()
    )

    candidates = candidates[
        ~candidates["normalized_title"].isin(excluded_titles)
    ].copy()

    if candidates.empty:
        return {
            "status": "success",
            "user_id": user_id,
            "message": "No new recommendations available",
            "recommendations": []
        }

    # 5. Match categories and tags
    if "categories" not in candidates.columns:
        metadata = ted_data[
            ["normalized_title", "categories"]
        ].drop_duplicates("normalized_title")

        candidates = candidates.merge(
            metadata,
            on="normalized_title",
            how="left"
        )

    if "tags" not in candidates.columns:
        tag_metadata = ted_data[
            ["normalized_title", "tags"]
        ].drop_duplicates("normalized_title")

        candidates = candidates.merge(
            tag_metadata,
            on="normalized_title",
            how="left"
        )

    candidates["categories"] = (
        candidates["categories"].fillna("Other").astype(str)
    )

    candidates["tags"] = (
        candidates["tags"].fillna("").astype(str)
    )
    # 6. Calculate personalized scores
    def calculate_personalization_score(row):

        category_bonus = 0
        tag_bonus = 0

        categories = [
            item.strip()
            for item in row["categories"].split("|")
            if item.strip()
        ]

        tags = [
            item.strip().lower()
            for item in row["tags"].split(",")
            if item.strip()
        ]

        for category in categories:
            score = category_scores.get(category, 0)
            category_bonus += normalize_score(score)

        for tag in tags:
            score = tag_scores.get(tag, 0)
            tag_bonus += normalize_score(score)

        category_bonus = float(np.clip(category_bonus, -1, 1))
        tag_bonus = float(np.clip(tag_bonus, -1, 1))

        return (
            float(np.clip((float(row["similarity_score"])
            + (0.15 * category_bonus)
            + (0.10 * tag_bonus)) / 1.25, 0, 1))
        )

    candidates["personalization_score"] = candidates.apply(
        calculate_personalization_score,
        axis=1
    )

    # 7. Rank recommendations
    candidates = candidates.sort_values(
        by="personalization_score",
        ascending=False
    )

    recommendations = candidates.head(n).copy()

    # 8. Explain recommendations
    def explain_recommendation(row):

        reasons = []

        categories = [
            item.strip()
            for item in row["categories"].split("|")
            if item.strip()
        ]

        tags = [
            item.strip().lower()
            for item in row["tags"].split(",")
            if item.strip()
        ]

        for category in categories:
            if category_scores.get(category, 0) > 0:
                reasons.append(f"Matches your interest in {category}")

        for tag in tags:
            if tag_scores.get(tag, 0) > 0:
                reasons.append(f"Related to your interest in {tag}")

        if not reasons:
            reasons.append("Recommended based on your learning profile")

        return list(dict.fromkeys(reasons))[:3]

    recommendations["recommendation_reasons"] = (
        recommendations.apply(explain_recommendation, axis=1)
    )

    # 9. Prepare response
    output_columns = [
        column for column in [
            "title",
            "speaker_name",
            "about_speaker",
            "about_talk",
            "duration",
            "thumbnail",
            "thumbnail_url",
            "image",
            "image_url",
            "tags",
            "categories",
            "views",
            "Link",
            "similarity_score",
            "personalization_score",
            "recommendation_reasons"
        ]
        if column in recommendations.columns
    ]

    recommendations = recommendations[output_columns]

    return {
        "status": "success",
        "user_id": user_id,
        "personalized_query": query,
        "total_recommendations": len(recommendations),
        "recommendations": __import__("json").loads(recommendations.to_json(orient="records"))
    }