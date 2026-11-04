
from pathlib import Path

import pandas as pd
import numpy as np
from sklearn.decomposition import TruncatedSVD


# ==========================================
# 1. DEFINE PROJECT PATHS
# ==========================================

DATA_DIR = Path("data")

INTERACTIONS_PATH = DATA_DIR / "user_interactions.csv"
METADATA_PATH = DATA_DIR / "milestone2" / "talks_metadata.csv"

OUTPUT_PATH = DATA_DIR / "collaborative_recommendations.csv"


# ==========================================
# 2. LOAD DATASETS
# ==========================================

print("Loading TED Talks and user interaction data...")

ratings = pd.read_csv(INTERACTIONS_PATH)
talks = pd.read_csv(METADATA_PATH)


# ==========================================
# 3. CHECK REQUIRED COLUMNS
# ==========================================

required_rating_columns = {"user_id", "talk_id", "rating"}
required_talk_columns = {"talk_id", "title", "speaker_1"}

if not required_rating_columns.issubset(ratings.columns):
    raise ValueError(
        "user_interactions.csv must contain user_id, talk_id and rating."
    )

if not required_talk_columns.issubset(talks.columns):
    raise ValueError(
        "talks_metadata.csv must contain talk_id, title and speaker_1."
    )


# ==========================================
# 4. DATA PREPROCESSING
# ==========================================

ratings = ratings.copy()
talks = talks.copy()

ratings["user_id"] = ratings["user_id"].astype(str)
ratings["talk_id"] = ratings["talk_id"].astype(str)

talks["talk_id"] = talks["talk_id"].astype(str)

ratings["rating"] = pd.to_numeric(
    ratings["rating"], errors="coerce"
)

ratings = ratings.dropna(
    subset=["user_id", "talk_id", "rating"]
)

# Remove ratings for talks not present in metadata
ratings = ratings[
    ratings["talk_id"].isin(talks["talk_id"])
]

if ratings.empty:
    raise ValueError("No valid user ratings found.")

# Handle duplicate user-talk ratings
ratings = ratings.groupby(
    ["user_id", "talk_id"],
    as_index=False
)["rating"].mean()


# ==========================================
# 5. CREATE USER-ITEM MATRIX
# ==========================================

print("Creating user-item matrix...")

talk_ids = talks["talk_id"].tolist()

user_item_matrix = ratings.pivot_table(
    index="user_id",
    columns="talk_id",
    values="rating",
    aggfunc="mean"
)

# Maintain the same talk order as metadata
user_item_matrix = user_item_matrix.reindex(
    columns=talk_ids
).fillna(0)

print("User-item matrix shape:", user_item_matrix.shape)


# ==========================================
# 6. APPLY TRUNCATED SVD
# ==========================================

print("Training collaborative filtering model...")

number_of_components = min(
    20,
    min(user_item_matrix.shape) - 1
)

if number_of_components < 1:
    raise ValueError(
        "Not enough users or talks to apply Truncated SVD."
    )

svd_model = TruncatedSVD(
    n_components=number_of_components,
    random_state=42
)

user_factors = svd_model.fit_transform(
    user_item_matrix
)

# Reconstruct predicted rating scores
predicted_ratings = (
    user_factors @ svd_model.components_
)

predicted_df = pd.DataFrame(
    predicted_ratings,
    index=user_item_matrix.index,
    columns=user_item_matrix.columns
)

print("SVD components:", number_of_components)
print("Collaborative filtering model trained successfully.")


# ==========================================
# 7. CREATE RECOMMENDATION FUNCTION
# ==========================================

def recommend_for_user(user_id, top_n=10):

    user_id = str(user_id)

    if user_id not in predicted_df.index:
        return pd.DataFrame()

    # Get predicted scores for this user
    scores = predicted_df.loc[user_id].copy()

    # Identify talks already rated by the user
    rated_talks = ratings.loc[
        ratings["user_id"] == user_id,
        "talk_id"
    ].unique()

    # Exclude already-rated talks
    scores = scores.drop(
        labels=rated_talks,
        errors="ignore"
    )

    # Select top recommendations
    top_scores = scores.nlargest(top_n)

    # Get corresponding talk information
    recommendations = talks[
        talks["talk_id"].isin(top_scores.index)
    ].copy()

    # Add predicted scores
    recommendations["predicted_score"] = (
        recommendations["talk_id"].map(
            top_scores.to_dict()
        )
    )

    # Sort by predicted score
    recommendations = recommendations.sort_values(
        by="predicted_score",
        ascending=False
    )

    return recommendations[
        ["title", "speaker_1", "predicted_score"]
    ].reset_index(drop=True)


# ==========================================
# 8. GENERATE RECOMMENDATIONS FOR ALL USERS
# ==========================================

print("\nGenerating recommendations for all users...")

all_recommendations = []

# Sort user IDs numerically
sorted_user_ids = sorted(
    predicted_df.index,
    key=int
)

for user_id in sorted_user_ids:

    recommendations = recommend_for_user(
        user_id,
        top_n=10
    )

    if not recommendations.empty:

        recommendations.insert(
            0, "user_id", user_id
        )

        recommendations.insert(
            1, "rank",
            range(1, len(recommendations) + 1)
        )

        all_recommendations.append(
            recommendations
        )


# ==========================================
# 9. SAVE ALL RECOMMENDATIONS
# ==========================================

if all_recommendations:

    final_results = pd.concat(
        all_recommendations,
        ignore_index=True
    )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    final_results.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\nCollaborative filtering completed successfully.")

    print(
        "Total users processed:",
        final_results["user_id"].nunique()
    )

    print(
        "Total recommendations generated:",
        len(final_results)
    )

    print("Saved file:", OUTPUT_PATH)


# ==========================================
# 10. DISPLAY FIRST FIVE USERS
# ==========================================

    print("\n========== SAMPLE RECOMMENDATIONS ==========")

    for user_id in sorted_user_ids[:5]:

        print(
            f"\nRecommendations for User {user_id}:"
        )

        result = recommend_for_user(
            user_id,
            top_n=10
        )

        print(
            result.to_string(index=False)
        )

else:

    print("No recommendations could be generated.")
