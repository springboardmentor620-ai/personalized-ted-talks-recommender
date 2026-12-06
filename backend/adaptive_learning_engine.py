from user_profile import get_user_profile
from interaction_tracker import get_user_interactions
from interest_analyzer import analyze_user_interests

from learning_progress_tracker import (
    get_learning_progress,
    get_stage_progress
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

VALID_SKILL_LEVELS = [
    "Beginner",
    "Intermediate",
    "Advanced"
]


# ==========================================
# 2. ANALYSE USER PERFORMANCE
# ==========================================

def analyze_learning_performance(user_id):

    progress = get_learning_progress(user_id)

    if progress["status"] != "success":
        return progress

    total_tasks = progress["total_tasks"]
    completed_tasks = progress["completed_tasks"]

    completion_percentage = progress["completion_percentage"]

    # Avoid making decisions with very little data
    if total_tasks < 3:

        performance = "insufficient_data"
        recommendation = "Continue learning to collect more progress data."

    elif completion_percentage >= 80:

        performance = "high"
        recommendation = "The user is progressing well. Gradually increase difficulty."

    elif completion_percentage < 40:

        performance = "low"
        recommendation = "Reduce difficulty and provide more revision activities."

    else:

        performance = "moderate"
        recommendation = "Maintain the current learning difficulty."

    return {
        "status": "success",
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_percentage": completion_percentage,
        "performance": performance,
        "recommendation": recommendation
    }


# ==========================================
# 3. ANALYSE USER ENGAGEMENT
# ==========================================

def analyze_user_engagement(user_id):

    interactions = get_user_interactions(user_id)

    counts = {
        "liked": 0,
        "disliked": 0,
        "completed": 0,
        "skipped": 0,
        "watched": 0,
        "saved": 0
    }

    for interaction in interactions:

        interaction_type = interaction.get("interaction_type")

        if interaction_type in counts:
            counts[interaction_type] += 1

    positive = (
        counts["liked"]
        + counts["completed"]
        + counts["saved"]
    )

    negative = (
        counts["disliked"]
        + counts["skipped"]
    )

    total = sum(counts.values())

    if total == 0:

        engagement = "unknown"

    elif negative > positive:

        engagement = "low"

    elif positive > negative:

        engagement = "high"

    else:

        engagement = "moderate"

    return {
        "status": "success",
        "total_interactions": total,
        "interaction_counts": counts,
        "positive_interactions": positive,
        "negative_interactions": negative,
        "engagement": engagement
    }


# ==========================================
# 4. IDENTIFY WEAK LEARNING TOPICS
# ==========================================

def identify_weak_topics(user_id):

    stage_result = get_stage_progress(user_id)

    if stage_result["status"] != "success":
        return []

    weak_topics = []

    for stage in stage_result["stages"]:

        percentage = stage["completion_percentage"]

        if percentage < 50:

            weak_topics.append({
                "stage": stage["stage"],
                "topic": stage["topic"],
                "completion_percentage": percentage,
                "suggestion": "Revise this topic and complete pending activities."
            })

    return weak_topics


# ==========================================
# 5. GENERATE ADAPTIVE RECOMMENDATIONS
# ==========================================

def generate_adaptive_recommendations(user_id):

    profile = get_user_profile(user_id)

    if not profile:

        return {
            "status": "error",
            "message": "User profile not found"
        }

    performance = analyze_learning_performance(user_id)

    engagement = analyze_user_engagement(user_id)

    if performance["status"] != "success":
        return performance

    # Current skill level
    current_level = profile.get(
        "skill_level",
        "Beginner"
    )

    if current_level not in VALID_SKILL_LEVELS:
        current_level = "Beginner"

    level_index = VALID_SKILL_LEVELS.index(current_level)

    recommended_level = current_level

    # Adapt based on learning performance
    if performance["performance"] == "high":

        recommended_level = VALID_SKILL_LEVELS[
            min(level_index + 1, 2)
        ]

    elif performance["performance"] == "low":

        recommended_level = VALID_SKILL_LEVELS[
            max(level_index - 1, 0)
        ]

    # Engagement adjustment
    if engagement["engagement"] == "low":

        difficulty_action = "Simplify learning activities and increase revision."

    elif performance["performance"] == "high":

        difficulty_action = "Introduce more challenging learning activities."

    else:

        difficulty_action = "Continue with the current learning approach."

    # Identify weak topics
    weak_topics = identify_weak_topics(user_id)

    # Analyse interests
    interests = analyze_user_interests(user_id)

    top_categories = []

    if interests.get("status") == "success":

        category_scores = interests.get(
            "category_interests",
            {}
        )

        top_categories = sorted(
            [
                {
                    "topic": topic,
                    "score": score
                }
                for topic, score in category_scores.items()
                if score > 0
            ],
            key=lambda item: item["score"],
            reverse=True
        )[:5]

    return {

        "status": "success",

        "user_id": user_id,

        "current_skill_level": current_level,

        "recommended_skill_level": recommended_level,

        "performance": performance,

        "engagement": engagement,

        "weak_topics": weak_topics,

        "preferred_categories": top_categories,

        "difficulty_action": difficulty_action,

        "learning_suggestions": [

            performance["recommendation"],

            difficulty_action,

            (
                "Spend additional time revising weak topics."
                if weak_topics
                else "Continue following the current learning path."
            )

        ]

    }


# ==========================================
# 6. GET COMPLETE ADAPTIVE LEARNING REPORT
# ==========================================

def get_adaptive_learning_report(user_id):

    result = generate_adaptive_recommendations(user_id)

    if result["status"] != "success":
        return result

    return {

        "status": "success",

        "user_id": user_id,

        "current_skill_level": result["current_skill_level"],

        "recommended_skill_level": result["recommended_skill_level"],

        "performance": result["performance"],

        "engagement": result["engagement"],

        "weak_topics": result["weak_topics"],

        "preferred_categories": result["preferred_categories"],

        "learning_suggestions": result["learning_suggestions"],

        "difficulty_action": result["difficulty_action"]

    }