import json
import sqlite3
from contextlib import closing

from datetime import date
from pathlib import Path

from user_profile import get_user_profile
from learning_path_generator import generate_learning_path


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

from database import DATABASE_PATH


def initialize_planner_database():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS daily_plans (
            plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            plan_date TEXT NOT NULL,
            learning_day INTEGER NOT NULL,
            plan_data TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, plan_date)
        )
    """)

    connection.commit()
    connection.close()


# ==========================================
# 2. GENERATE DAILY TASKS
# ==========================================

def generate_daily_tasks(stage, daily_minutes, learning_day):

    talks = stage["recommended_talks"]

    tasks = []

    remaining_minutes = daily_minutes

    # Select a talk based on the learning day
    if talks:

        stage_days = max(1, int(stage.get("estimated_days", 7)))

        day_in_stage = ((learning_day - 1) % stage_days) + 1

        talk_index = min(
            len(talks) - 1,
            ((day_in_stage - 1) * len(talks)) // stage_days
        )

        selected_talk = talks[talk_index]

        watch_minutes = min(15, remaining_minutes)

        tasks.append({
            "task_type": "watch_talk",
            "title": selected_talk["title"],
            "link": selected_talk["link"],
            "estimated_minutes": watch_minutes,
            "completed": False
        })

        remaining_minutes -= watch_minutes

    # Add revision activity
    if remaining_minutes >= 5:

        tasks.append({
            "task_type": "revision",
            "title": f"Revise: {stage['topic']}",
            "estimated_minutes": 5,
            "completed": False
        })

        remaining_minutes -= 5

    # Add note-taking activity
    if remaining_minutes >= 5:

        tasks.append({
            "task_type": "practice",
            "title": f"Write important notes about {stage['topic']}",
            "estimated_minutes": 5,
            "completed": False
        })

        remaining_minutes -= 5

    if remaining_minutes > 0:
        tasks.append({"task_type": "practice", "title": f"Apply or review: {stage['topic']}",
                      "estimated_minutes": remaining_minutes, "completed": False})
    return tasks


# ==========================================
# 3. GENERATE PERSONALIZED DAILY PLAN
# ==========================================

def generate_daily_plan(
    user_id,
    learning_day=None,
    plan_date=None
):

    initialize_planner_database()

    if learning_day is not None and (not isinstance(learning_day, int) or learning_day < 1):
        return {
            "status": "error",
            "message": "Learning day must be a positive integer"
        }

    if plan_date is None:
        plan_date = date.today().isoformat()

    profile = get_user_profile(user_id)

    if not profile:

        return {
            "status": "error",
            "message": "User profile not found"
        }

    try:
        requested_date = date.fromisoformat(plan_date)
        plan_date = requested_date.isoformat()
    except (TypeError, ValueError):
        return {"status": "error", "message": "Use YYYY-MM-DD for plan_date"}

    # Never regenerate a saved plan when a page is refreshed.
    saved = get_daily_plan(user_id, plan_date)
    if saved.get("status") == "success":
        return saved
    if learning_day is None:
        # Count scheduled learning days, not elapsed calendar days. Missing days do not skip stages.
        with closing(sqlite3.connect(DATABASE_PATH, timeout=15)) as connection, connection:
            prior = connection.execute("SELECT MAX(learning_day) FROM daily_plans WHERE user_id=? AND plan_date < ?", (user_id, plan_date)).fetchone()
        learning_day = (prior[0] or 0) + 1

    daily_minutes = profile.get(
        "daily_learning_minutes", 30
    )

    if not isinstance(daily_minutes, int) or daily_minutes <= 0:
        daily_minutes = 30

    # Generate personalized learning path
    learning_path = generate_learning_path(user_id)

    if learning_path["status"] != "success":
        return learning_path

    stages = learning_path["learning_path"]

    if not stages:

        return {
            "status": "error",
            "message": "No learning stages available"
        }

    # Determine current learning stage
    day_in_stage = learning_day
    current_stage = stages[-1]
    for stage in stages:
        duration = max(1, int(stage.get("estimated_days", 7)))
        current_stage = stage
        if day_in_stage <= duration:
            break
        day_in_stage -= duration
    else:
        day_in_stage = max(1, int(current_stage.get("estimated_days", 7)))

    # Generate tasks
    tasks = generate_daily_tasks(
        current_stage,
        daily_minutes,
        day_in_stage
    )

    total_minutes = sum(
        task["estimated_minutes"]
        for task in tasks
    )

    result = {

        "status": "success",

        "user_id": user_id,

        "plan_date": plan_date,

        "learning_day": learning_day,

        "learning_goal": learning_path["learning_goal"],

        "skill_level": learning_path["skill_level"],

        "current_stage": current_stage["stage"],

        "stage_topic": current_stage["topic"],

        "daily_learning_minutes": daily_minutes,

        "total_planned_minutes": total_minutes,

        "remaining_minutes": daily_minutes - total_minutes,

        "total_tasks": len(tasks),

        "tasks": tasks

    }

    # Save plan in database
    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("""
        INSERT OR IGNORE INTO daily_plans
        (user_id, plan_date, learning_day, plan_data)
        VALUES (?, ?, ?, ?)
    """, (
        user_id,
        plan_date,
        learning_day,
        json.dumps(result)
    ))

    connection.commit()
    connection.close()

    return get_daily_plan(user_id, plan_date)


# ==========================================
# 4. RETRIEVE SAVED DAILY PLAN
# ==========================================

def get_daily_plan(user_id, plan_date=None):

    if plan_date is None:
        plan_date = date.today().isoformat()

    initialize_planner_database()

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.execute("""
        SELECT plan_data
        FROM daily_plans
        WHERE user_id = ? AND plan_date = ?
    """, (user_id, plan_date))

    row = cursor.fetchone()

    connection.close()

    if not row:

        return {
            "status": "error",
            "message": "Daily plan not found"
        }

    return json.loads(row[0])