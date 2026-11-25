from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from recommender import search_talks

import pandas as pd
import json
from pathlib import Path


# ==========================================
# 1. PATHS AND CATEGORY DATA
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

# Load categorized dataset
if not CSV_PATH.exists():
    raise FileNotFoundError(
        f"Categorized dataset not found: {CSV_PATH}"
    )

category_data = pd.read_csv(CSV_PATH)

# Clean category values
category_data["categories"] = (
    category_data["categories"]
    .fillna("Other")
    .astype(str)
)


# ==========================================
# 2. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="TED Talk Recommendation System",
    description="Hybrid V2 Search and Category API",
    version="2.2.0"
)


# ==========================================
# 3. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# 4. HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "TED Talk Recommendation API is running",
        "status": "success",
        "model": "Hybrid V2",
        "search": "enabled",
        "categories": "enabled"
    }


# ==========================================
# 5. INTELLIGENT SEARCH ENDPOINT
# ==========================================

@app.get("/search")
def search_recommendations(

    query: str = Query(
        ...,
        min_length=1,
        description="Enter keywords or a natural-language search query"
    ),

    n: int = Query(
        default=5,
        ge=1,
        le=20
    )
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
            "tags",
            "views",
            "Link",
            "similarity_score"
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
# 6. GET ALL CATEGORIES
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
# 7. GET TALKS BY CATEGORY
# ==========================================

@app.get("/category/{category_name}")
def get_category_talks(

    category_name: str,

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    offset: int = Query(
        default=0,
        ge=0
    )

):

    try:

        # Find category without case sensitivity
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

        # Filter talks belonging to selected category
        filtered_data = category_data[
            category_data["categories"].apply(
                lambda value: matched_category in [
                    item.strip()
                    for item in value.split("|")
                ]
            )
        ]

        total_talks = len(filtered_data)

        # Pagination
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
            "classification_score"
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
# 8. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )