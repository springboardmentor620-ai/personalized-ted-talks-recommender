from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.responses import StreamingResponse
from fastapi.encoders import jsonable_encoder
from auth_guard import enforce_user
from database import initialize_database
from chat_memory import init_chat, get_history, clear_history
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from pathlib import Path
from datetime import date
import pandas as pd
import json
import os

# ==========================================
# 1. EXISTING HYBRID V2 RECOMMENDER
# ==========================================

from recommender import search_talks


# ==========================================
# 2. AI AGENT CONTROLLER
# ==========================================

from ai_agent_controller import (
    register_agent_user,
    get_agent_profile,
    get_agent_recommendations,
    get_agent_interest_analysis,
    get_agent_learning_path,
    get_agent_daily_plan,
    get_agent_progress_report,
    get_agent_adaptive_report,
    get_complete_agent_dashboard
)


# ==========================================
# 3. CONVERSATIONAL AI
# ==========================================

from conversational_ai import chat_with_agent, stream_chat, OLLAMA_MODEL


# ==========================================
# 4. OTHER AGENT MODULES
# ==========================================

from interaction_tracker import record_interaction, get_user_interactions, remove_interaction, VALID_INTERACTIONS
from user_profile import get_user_profile, update_user_profile

from learning_progress_tracker import update_task_progress


# ==========================================
# 5. PATHS AND CATEGORY DATA
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR.parent / "ted_talks_categorized.csv"

CATEGORIES = [
    "AI & Machine Learning",
    "Finance & Economics",
    "Science & Research",
    "Health & Medicine",
    "Psychology & Human Behavior",
    "Education & Learning",
    "Environment & Climate",
    "Society & Culture",
    "Technology & Innovation",
    "Art, Creativity & Design",
    "Other"
]

if not CSV_PATH.exists():
    raise FileNotFoundError(
        f"Categorized dataset not found: {CSV_PATH}"
    )

category_data = pd.read_csv(CSV_PATH)

category_data["categories"] = (
    category_data["categories"]
    .fillna("Other")
    .astype(str)
)


# ==========================================
# 6. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Personalized TED Talk AI Learning Agent",
    description=(
        "Hybrid V2 TED Talk Recommendation System "
        "with Personalized AI Learning Agent"
    ),
    version="3.1.0",
    dependencies=[Depends(enforce_user)]
)


# ==========================================
# 7. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:3000"
    ] + [
        origin.strip()
        for origin in os.getenv("TED_CORS_ORIGINS", "").split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# 8. REQUEST MODELS
# ==========================================

class UserRegistration(BaseModel):

    user_id: str = Field(min_length=1, max_length=128)

    learning_goal: str = Field(min_length=1, max_length=200)

    preferred_topics: List[str] = Field(default_factory=list, max_length=30)

    skill_level: str = "Beginner"

    daily_learning_minutes: int = Field(
        default=30,
        ge=5,
        le=600
    )


class InteractionRequest(BaseModel):

    user_id: str = Field(min_length=1, max_length=128)

    talk_title: str = Field(min_length=1, max_length=500)

    speaker_name: str = "Unknown"

    interaction_type: str

    watch_duration: int = Field(
        default=0,
        ge=0
    )


class TaskProgressRequest(BaseModel):

    user_id: str = Field(min_length=1, max_length=128)

    task_title: str = Field(min_length=1, max_length=500)

    completed: bool = True

    actual_minutes: Optional[int] = Field(
        default=None,
        ge=0
    )

    plan_date: Optional[str] = None


class ChatRequest(BaseModel):

    user_id: str = Field(min_length=1, max_length=128)

    message: str = Field(min_length=1, max_length=4000)


# ==========================================
# 9. HELPER FUNCTION
# ==========================================

def check_agent_result(result):

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=500,
            detail="Unexpected response from AI Agent"
        )

    if result.get("status") == "error":

        raise HTTPException(
            status_code=404 if "profile not found" in str(result.get("message", "")).lower() else 400,
            detail=result.get("message", "Agent operation failed")
        )

    return result


# ==========================================
# 10. HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "status": "success",
        "message": "Personalized TED Talk AI Learning Agent API is running",
        "version": "3.1.0",
        "model": "Hybrid V2",
        "features": [
            "Intelligent TED Talk Search",
            "Category Recommendations",
            "User Profiles",
            "Personalized Recommendations",
            "Interest Analysis",
            "Learning Path Generation",
            "Daily Learning Planner",
            "Learning Progress Tracking",
            "Adaptive Learning",
            "Conversational AI",
            "Agent Dashboard"
        ]
    }


# ==========================================
# 11. EXISTING INTELLIGENT SEARCH
# ==========================================

@app.get("/search")
def search_recommendations(

    query: str = Query(..., min_length=1),

    n: int = Query(default=5, ge=1, le=20)

):

    try:

        results = search_talks(query, n)

        if results.empty:

            raise HTTPException(
                status_code=404,
                detail="No relevant TED Talks found"
            )

        required_columns = [
            "title",
            "speaker_name",
            "about_speaker",
            "about_talk",
            "categories",
            "tags",
            "views",
            "Link",
            "similarity_score", "duration", "thumbnail", "thumbnail_url", "image", "image_url"
        ]

        available_columns = [
            col for col in required_columns
            if col in results.columns
        ]

        clean_results = results[available_columns]

        recommendations = json.loads(
            clean_results.to_json(orient="records")
        )

        return {
            "status": "success",
            "model": "Hybrid V2",
            "query": query,
            "total_recommendations": len(recommendations),
            "recommendations": recommendations
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 12. EXISTING CATEGORIES
# ==========================================

@app.get("/categories")
def get_categories():

    try:

        category_counts = []

        for category in CATEGORIES:

            count = category_data[
                category_data["categories"].apply(
                    lambda value: category in [
                        item.strip()
                        for item in value.split("|")
                    ]
                )
            ].shape[0]

            category_counts.append({
                "name": category,
                "total_talks": count
            })

        return {
            "status": "success",
            "total_categories": len(CATEGORIES),
            "categories": category_counts
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 13. EXISTING CATEGORY TALKS
# ==========================================

@app.get("/category/{category_name}")
def get_category_talks(

    category_name: str,

    limit: int = Query(default=20, ge=1, le=100),

    offset: int = Query(default=0, ge=0)

):

    try:

        matched_category = next(
            (
                category for category in CATEGORIES
                if category.lower() == category_name.lower()
            ),
            None
        )

        if matched_category is None:

            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

        filtered_data = category_data[
            category_data["categories"].apply(
                lambda value: matched_category in [
                    item.strip()
                    for item in value.split("|")
                ]
            )
        ]

        total_talks = len(filtered_data)

        paginated_data = filtered_data.iloc[
            offset:offset + limit
        ]

        required_columns = [
            "title",
            "speaker_name",
            "about_speaker",
            "about_talk",
            "tags",
            "views",
            "Link",
            "categories",
            "classification_score", "duration", "thumbnail", "thumbnail_url", "image", "image_url"
        ]

        available_columns = [
            col for col in required_columns
            if col in paginated_data.columns
        ]

        clean_data = paginated_data[available_columns]

        talks = json.loads(
            clean_data.to_json(orient="records")
        )

        return {
            "status": "success",
            "category": matched_category,
            "total_talks": total_talks,
            "limit": limit,
            "offset": offset,
            "talks": talks
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 14. REGISTER AGENT USER
# ==========================================

@app.post("/agent/register")
def register_user(request: UserRegistration):
    validate_profile(request)
    try:

        result = register_agent_user(
            user_id=request.user_id,
            learning_goal=request.learning_goal,
            preferred_topics=request.preferred_topics,
            skill_level=request.skill_level,
            daily_learning_minutes=request.daily_learning_minutes
        )

        return check_agent_result(result)

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 15. GET USER PROFILE
# ==========================================

@app.get("/agent/profile/{user_id}")
def get_profile(user_id: str):

    try:

        return check_agent_result(
            get_agent_profile(user_id)
        )

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 16. PERSONALIZED RECOMMENDATIONS
# ==========================================

@app.get("/agent/recommendations/{user_id}")
def personalized_recommendations(

    user_id: str,

    n: int = Query(default=5, ge=1, le=20)

):

    try:

        result = get_agent_recommendations(
            user_id,
            n=n
        )

        return check_agent_result(result)

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 17. USER INTEREST ANALYSIS
# ==========================================

@app.get("/agent/interests/{user_id}")
def user_interests(user_id: str):

    try:

        return check_agent_result(
            get_agent_interest_analysis(user_id)
        )

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 18. PERSONALIZED LEARNING PATH
# ==========================================

@app.get("/agent/learning-path/{user_id}")
def learning_path(user_id: str):

    try:

        return check_agent_result(
            get_agent_learning_path(user_id)
        )

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 19. DAILY LEARNING PLAN
# ==========================================

@app.get("/agent/daily-plan/{user_id}")
def daily_plan(

    user_id: str,

    learning_day: Optional[int] = Query(default=None, ge=1),

    plan_date: Optional[str] = None

):

    try:

        result = get_agent_daily_plan(
            user_id,
            learning_day=learning_day,
            plan_date=plan_date or date.today().isoformat()
        )

        return check_agent_result(result)

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 20. LEARNING PROGRESS REPORT
# ==========================================

@app.get("/agent/progress/{user_id}")
def learning_progress(user_id: str):

    try:

        return check_agent_result(
            get_agent_progress_report(user_id)
        )

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 21. UPDATE TASK PROGRESS
# ==========================================

@app.post("/agent/progress/update")
def update_progress(request: TaskProgressRequest):

    try:

        result = update_task_progress(
            user_id=request.user_id,
            task_title=request.task_title,
            completed=request.completed,
            actual_minutes=request.actual_minutes,
            plan_date=request.plan_date
        )

        return check_agent_result(result)

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 22. ADAPTIVE LEARNING REPORT
# ==========================================

@app.get("/agent/adaptive/{user_id}")
def adaptive_learning(user_id: str):

    try:

        return check_agent_result(
            get_agent_adaptive_report(user_id)
        )

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 23. COMPLETE AGENT DASHBOARD
# ==========================================

@app.get("/agent/dashboard/{user_id}")
def agent_dashboard(user_id: str):

    try:

        return check_agent_result(
            get_complete_agent_dashboard(user_id)
        )

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 24. RECORD USER INTERACTION
# ==========================================

@app.post("/agent/interactions")
def create_interaction(request: InteractionRequest):

    if request.interaction_type not in VALID_INTERACTIONS:
        raise HTTPException(status_code=400, detail="Invalid interaction type")
    if get_user_profile(request.user_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    try:

        result = record_interaction(
            user_id=request.user_id,
            talk_title=request.talk_title,
            speaker_name=request.speaker_name,
            interaction_type=request.interaction_type,
            watch_duration=request.watch_duration
        )

        return check_agent_result(result)

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 25. CONVERSATIONAL AI
# ==========================================

@app.post("/agent/chat")
def agent_chat(request: ChatRequest):

    try:

        result = chat_with_agent(
            user_id=request.user_id,
            message=request.message
        )

        return check_agent_result(result)

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# 26. INTERACTION HISTORY AND PROFILE UPDATE
# ==========================================

@app.get("/agent/interactions/{user_id}")
def user_interaction_history(user_id: str):
    if get_user_profile(user_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    # Resolve saved titles to dataset metadata so history cards can play videos.
    columns = [c for c in ("title", "speaker_name", "Link", "about_talk", "about_speaker", "tags", "categories") if c in category_data.columns]
    catalog = json.loads(category_data[columns].to_json(orient="records"))
    def key(value):
        return str(value or "").strip().casefold()
    by_pair = {(key(t.get("title")), key(t.get("speaker_name"))): t for t in catalog}
    by_title = {}
    for talk in catalog:
        by_title.setdefault(key(talk.get("title")), []).append(talk)
    history = []
    for row in get_user_interactions(user_id):
        title = key(row.get("talk_title"))
        matches = by_title.get(title, [])
        talk = by_pair.get((title, key(row.get("speaker_name"))))
        if talk is None and len(matches) == 1:
            talk = matches[0]
        history.append({**(talk or {}), **row, "title": (talk or {}).get("title") or row.get("talk_title")})
    return {"status": "success", "interactions": history}


@app.put("/agent/profile")
def edit_agent_profile(request: UserRegistration):
    validate_profile(request)
    updated = update_user_profile(
        user_id=request.user_id,
        learning_goal=request.learning_goal.strip(),
        preferred_topics=[t.strip() for t in request.preferred_topics if t.strip()],
        skill_level=request.skill_level,
        daily_learning_minutes=request.daily_learning_minutes,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"status": "success", "profile": get_user_profile(request.user_id)}


def validate_profile(request):
    if not request.learning_goal.strip() or any(len(t)>100 for t in request.preferred_topics):
        raise HTTPException(status_code=400, detail="Invalid learning goal or topic")
    request.skill_level = request.skill_level.strip().title()
    if request.skill_level not in {"Beginner", "Intermediate", "Advanced"}:
        raise HTTPException(status_code=400, detail="Invalid skill level")


@app.on_event("startup")
def prepare_database():
    initialize_database()
    init_chat()


@app.get("/agent/chat/history/{user_id}")
def chat_history(user_id: str, limit: int = Query(30, ge=1, le=100)):
    if get_user_profile(user_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"status":"success", "history":get_history(user_id,limit)}


@app.delete("/agent/chat/history/{user_id}")
def delete_chat_history(user_id: str):
    if get_user_profile(user_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    clear_history(user_id)
    return {"status":"success"}


@app.post("/agent/chat/stream")
def agent_chat_stream(request: ChatRequest):
    if get_user_profile(request.user_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Enter a message")
    def events():
        for event in stream_chat(request.user_id, request.message):
            yield json.dumps(jsonable_encoder(event), ensure_ascii=False, allow_nan=False) + "\n"
    return StreamingResponse(events(), media_type="application/x-ndjson", headers={"Cache-Control":"no-cache", "X-Accel-Buffering":"no"})


@app.post("/agent/interactions/remove")
def undo_interaction(request: InteractionRequest):
    if get_user_profile(request.user_id) is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    try:
        return remove_interaction(request.user_id, request.talk_title, request.speaker_name, request.interaction_type)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/talks/popular")
def popular_talks(limit: int = Query(12, ge=1, le=50)):
    frame = category_data.copy()
    if "views" in frame:
        frame = frame.assign(_views=pd.to_numeric(frame["views"].astype(str).str.replace(",", "", regex=False), errors="coerce")).sort_values("_views", ascending=False)
    cols = [c for c in ("title","speaker_name","about_talk","about_speaker","Link","categories","tags","views","duration","thumbnail","thumbnail_url","image","image_url") if c in frame]
    return {"status":"success", "talks":json.loads(frame.head(limit)[cols].to_json(orient="records"))}


# ==========================================
# 27. RUN APPLICATION
# ==========================================

# TED AI discovery V3.4
from talk_discovery import make_router as make_discovery_router
app.include_router(make_discovery_router(category_data))

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
