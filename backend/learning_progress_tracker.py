import json
import sqlite3
from contextlib import closing

from datetime import datetime, date
from pathlib import Path

from daily_learning_planner import (
    get_daily_plan
)


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

from database import DATABASE_PATH


def initialize_progress_database():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS learning_progress (

            progress_id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id TEXT NOT NULL,

            plan_date TEXT NOT NULL,

            stage INTEGER NOT NULL,

            topic TEXT NOT NULL,

            task_title TEXT NOT NULL,

            task_type TEXT,

            estimated_minutes INTEGER DEFAULT 0,

            actual_minutes INTEGER DEFAULT 0,

            completed INTEGER DEFAULT 0,

            completed_at TIMESTAMP,

            UNIQUE(user_id, plan_date, task_title)
        )
    """)

    connection.commit()
    connection.close()


# ==========================================
# 2. UPDATE TASK PROGRESS
# ==========================================

def update_task_progress(
    user_id,
    task_title,
    completed=True,
    actual_minutes=None,
    plan_date=None
):

    initialize_progress_database()

    if plan_date is None:
        plan_date = date.today().isoformat()

    if not isinstance(completed, bool):
        return {
            "status": "error",
            "message": "Completed must be True or False"
        }

    if actual_minutes is not None:

        if not isinstance(actual_minutes, int) or actual_minutes < 0:
            return {
                "status": "error",
                "message": "Actual minutes must be a non-negative integer"
            }

    # Retrieve saved daily plan
    plan = get_daily_plan(user_id, plan_date)

    if plan["status"] != "success":
        return {
            "status": "error",
            "message": "Daily plan not found"
        }

    # Find requested task
    selected_task = None

    for task in plan["tasks"]:

        if task["title"] == task_title:
            selected_task = task
            break

    if selected_task is None:

        return {
            "status": "error",
            "message": "Task not found in daily plan"
        }

    # Update task status
    selected_task["completed"] = completed

    if actual_minutes is None:
        actual_minutes = (
            selected_task["estimated_minutes"]
            if completed else 0
        )

    if not completed:
        actual_minutes = 0

    selected_task["actual_minutes"] = actual_minutes

    # Update daily plan JSON
    connection = sqlite3.connect(DATABASE_PATH, timeout=15)
    connection.execute("BEGIN IMMEDIATE")
    latest = connection.execute("SELECT plan_data FROM daily_plans WHERE user_id=? AND plan_date=?", (user_id, plan_date)).fetchone()
    if not latest:
        connection.close()
        return {"status": "error", "message": "Daily plan not found"}
    plan = json.loads(latest[0])
    for task in plan["tasks"]:
        if task["title"] == task_title:
            task.update(selected_task)
            break

    connection.execute("""
        UPDATE daily_plans
        SET plan_data = ?
        WHERE user_id = ? AND plan_date = ?
    """, (
        json.dumps(plan),
        user_id,
        plan_date
    ))

    # Save individual task progress
    completed_at = (
        datetime.now().isoformat()
        if completed else None
    )

    connection.execute("""
        INSERT INTO learning_progress (
            user_id,
            plan_date,
            stage,
            topic,
            task_title,
            task_type,
            estimated_minutes,
            actual_minutes,
            completed,
            completed_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(user_id, plan_date, task_title)
        DO UPDATE SET

            actual_minutes = excluded.actual_minutes,

            completed = excluded.completed,

            completed_at = excluded.completed_at,

            estimated_minutes = excluded.estimated_minutes
    """, (
        user_id,
        plan_date,
        plan["current_stage"],
        plan["stage_topic"],
        selected_task["title"],
        selected_task["task_type"],
        selected_task["estimated_minutes"],
        actual_minutes,
        int(completed),
        completed_at
    ))

    connection.commit()
    connection.close()

    return {
        "status": "success",
        "user_id": user_id,
        "task_title": task_title,
        "completed": completed,
        "actual_minutes": actual_minutes,
        "message": (
            "Task marked as completed"
            if completed
            else "Task marked as incomplete"
        )
    }


# ==========================================
# 3. GET OVERALL LEARNING PROGRESS
# ==========================================

def sync_planned_tasks(user_id):
    """Backfill pending tasks so completion uses the whole plan as denominator."""
    initialize_progress_database()
    from daily_learning_planner import initialize_planner_database
    initialize_planner_database()
    with closing(sqlite3.connect(DATABASE_PATH, timeout=15)) as connection, connection:
        rows = connection.execute("SELECT plan_date, plan_data FROM daily_plans WHERE user_id=?", (user_id,)).fetchall()
        for plan_date, raw in rows:
            plan = json.loads(raw)
            for task in plan.get("tasks", []):
                done = bool(task.get("completed", False))
                connection.execute("""INSERT OR IGNORE INTO learning_progress
                    (user_id, plan_date, stage, topic, task_title, task_type, estimated_minutes, actual_minutes, completed)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", (user_id, plan_date, plan["current_stage"], plan["stage_topic"], task["title"], task.get("task_type"), task.get("estimated_minutes", 0), task.get("actual_minutes", 0) if done else 0, int(done)))


def get_learning_progress(user_id):

    sync_planned_tasks(user_id)

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.execute("""
        SELECT

            COUNT(*) AS total_tasks,

            SUM(completed) AS completed_tasks,

            SUM(
                CASE
                    WHEN completed = 0 THEN 1
                    ELSE 0
                END
            ) AS pending_tasks,

            SUM(actual_minutes) AS total_learning_minutes,

            SUM(estimated_minutes) AS total_estimated_minutes

        FROM learning_progress

        WHERE user_id = ?
    """, (user_id,))

    row = cursor.fetchone()

    connection.close()

    total_tasks = row[0] or 0
    completed_tasks = row[1] or 0
    pending_tasks = row[2] or 0
    total_minutes = row[3] or 0
    estimated_minutes = row[4] or 0

    completion_percentage = (
        round((completed_tasks / total_tasks) * 100, 2)
        if total_tasks > 0 else 0
    )

    return {

        "status": "success",

        "user_id": user_id,

        "total_tasks": total_tasks,

        "completed_tasks": completed_tasks,

        "pending_tasks": pending_tasks,

        "completion_percentage": completion_percentage,

        "total_learning_minutes": total_minutes,

        "total_learning_hours": round(total_minutes / 60, 2),

        "total_estimated_minutes": estimated_minutes

    }


# ==========================================
# 4. GET STAGE-WISE PROGRESS
# ==========================================

def get_stage_progress(user_id):

    sync_planned_tasks(user_id)

    connection = sqlite3.connect(DATABASE_PATH)

    cursor = connection.execute("""
        SELECT

            stage,

            topic,

            COUNT(*) AS total_tasks,

            SUM(completed) AS completed_tasks,

            SUM(actual_minutes) AS learning_minutes

        FROM learning_progress

        WHERE user_id = ?

        GROUP BY stage, topic

        ORDER BY stage
    """, (user_id,))

    rows = cursor.fetchall()

    connection.close()

    results = []

    for row in rows:

        total = row[2] or 0
        completed = row[3] or 0

        percentage = (
            round((completed / total) * 100, 2)
            if total > 0 else 0
        )

        results.append({

            "stage": row[0],

            "topic": row[1],

            "total_tasks": total,

            "completed_tasks": completed,

            "learning_minutes": row[4] or 0,

            "completion_percentage": percentage

        })

    return {

        "status": "success",

        "total_stages_tracked": len(results),

        "stages": results

    }


# ==========================================
# 5. GET TASK HISTORY
# ==========================================

def get_task_history(user_id):

    sync_planned_tasks(user_id)

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    cursor = connection.execute("""
        SELECT *

        FROM learning_progress

        WHERE user_id = ?

        ORDER BY plan_date DESC, progress_id DESC
    """, (user_id,))

    rows = cursor.fetchall()

    connection.close()

    return {

        "status": "success",

        "total_records": len(rows),

        "history": [
            dict(row) for row in rows
        ]

    }