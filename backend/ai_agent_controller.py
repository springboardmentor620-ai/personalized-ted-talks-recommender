from user_profile import (
    get_user_profile,
    create_user_profile
)

from interaction_tracker import (
    record_interaction,
    get_interaction_summary
)

from interest_analyzer import (
    analyze_user_interests,
    get_top_interests
)

from personalized_recommender import (
    get_personalized_recommendations
)

from learning_path_generator import (
    generate_learning_path
)

from daily_learning_planner import (
    generate_daily_plan
)

from learning_progress_tracker import (
    update_task_progress,
    get_learning_progress,
    get_stage_progress,
    get_task_history
)

from adaptive_learning_engine import (
    get_adaptive_learning_report
)


# ==========================================
# 1. USER PROFILE
# ==========================================

def get_agent_profile(user_id):

    profile = get_user_profile(user_id)

    if not profile:
        return {
            "status": "error",
            "message": "User profile not found"
        }

    return {
        "status": "success",
        "profile": profile
    }


def register_agent_user(
    user_id,
    learning_goal,
    preferred_topics,
    skill_level,
    daily_learning_minutes=30
):

    try:

        create_user_profile(
            user_id=user_id,
            learning_goal=learning_goal,
            preferred_topics=preferred_topics,
            skill_level=skill_level,
            daily_learning_minutes=daily_learning_minutes
        )

        return {
            "status": "success",
            "message": "User registered successfully",
            "user_id": user_id
        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 2. PERSONALIZED RECOMMENDATIONS
# ==========================================

def get_agent_recommendations(user_id, n=5):

    if not get_user_profile(user_id):
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        result = get_personalized_recommendations(
            user_id,
            n=n
        )

        if not isinstance(result, dict):
            return {
                "status": "error",
                "message": "Invalid recommendation engine response"
            }

        if result.get("status") != "success":
            return result

        recommendations = result.get("recommendations", [])

        explained_recommendations = []

        for talk in recommendations:

            if not isinstance(talk, dict):
                continue

            reasons = talk.get(
                "recommendation_reasons",
                []
            )

            explained_recommendations.append({

                "title": talk.get("title"),

                "speaker_name": talk.get("speaker_name"),

                "about_speaker": talk.get("about_speaker"),
                "about_talk": talk.get("about_talk"),
                "duration": talk.get("duration"),
                "thumbnail_url": talk.get("thumbnail_url") or talk.get("thumbnail") or talk.get("image") or talk.get("image_url"),

                "categories": talk.get("categories"),

                "tags": talk.get("tags"),

                "views": talk.get("views"),

                "link": talk.get("Link") or talk.get("link"),

                "similarity_score": talk.get("similarity_score"),

                "personalization_score": talk.get(
                    "personalization_score"
                ),

                "recommendation_reasons": reasons,

                "explanation": (
                    "This TED Talk was selected based on "
                    "your learning goal, preferred topics, "
                    "and personalized recommendation score."
                )

            })

        return {

            "status": "success",

            "user_id": user_id,

            "personalized_query": result.get(
                "personalized_query"
            ),

            "total_recommendations": len(
                explained_recommendations
            ),

            "recommendations": explained_recommendations

        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 3. USER INTEREST ANALYSIS
# ==========================================

def get_agent_interest_analysis(user_id):

    if not get_user_profile(user_id):
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        return {

            "status": "success",

            "interest_analysis": analyze_user_interests(
                user_id
            ),

            "top_interests": get_top_interests(
                user_id
            )

        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 4. LEARNING PATH
# ==========================================

def get_agent_learning_path(user_id):

    if not get_user_profile(user_id):
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        return generate_learning_path(user_id)

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 5. DAILY LEARNING PLAN
# ==========================================

def get_agent_daily_plan(
    user_id,
    learning_day=None,
    plan_date=None
):

    if not get_user_profile(user_id):
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        return generate_daily_plan(
            user_id=user_id,
            learning_day=learning_day,
            plan_date=plan_date
        )

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 6. RECORD USER INTERACTION
# ==========================================

def agent_record_interaction(
    user_id,
    talk_title,
    interaction_type,
    speaker_name=None,
    watch_duration=0
):

    if not get_user_profile(user_id):
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        return record_interaction(
            user_id=user_id,
            talk_title=talk_title,
            interaction_type=interaction_type,
            speaker_name=speaker_name,
            watch_duration=watch_duration
        )

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 7. UPDATE LEARNING PROGRESS
# ==========================================

def agent_update_progress(
    user_id,
    task_title,
    completed=True,
    actual_minutes=None,
    plan_date=None
):

    if not get_user_profile(user_id):
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        return update_task_progress(
            user_id=user_id,
            task_title=task_title,
            completed=completed,
            actual_minutes=actual_minutes,
            plan_date=plan_date
        )

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 8. LEARNING PROGRESS REPORT
# ==========================================

def get_agent_progress_report(user_id):

    if not get_user_profile(user_id):
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        return {

            "status": "success",

            "overall_progress": get_learning_progress(
                user_id
            ),

            "stage_progress": get_stage_progress(
                user_id
            ),

            "task_history": get_task_history(
                user_id
            ),

            "interaction_summary": get_interaction_summary(
                user_id
            )

        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 9. ADAPTIVE LEARNING
# ==========================================

def get_agent_adaptive_report(user_id):

    if not get_user_profile(user_id):
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        return get_adaptive_learning_report(user_id)

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==========================================
# 10. COMPLETE AI AGENT DASHBOARD
# ==========================================

def get_complete_agent_dashboard(user_id):

    profile = get_user_profile(user_id)

    if not profile:
        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:

        return {

            "status": "success",

            "user_id": user_id,

            "profile": profile,

            "recommendations": get_agent_recommendations(
                user_id,
                n=5
            ),

            "interests": get_agent_interest_analysis(
                user_id
            ),

            "learning_path": get_agent_learning_path(
                user_id
            ),

            "progress": get_agent_progress_report(
                user_id
            ),

            "adaptive_learning": get_agent_adaptive_report(
                user_id
            )

        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }