
import os
import numpy as np
import pandas as pd

from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize, minmax_scale


# --------------------------------------------------
# 1. FILE PATHS AND SETTINGS
# --------------------------------------------------

INTERACTIONS_FILE = "data/user_interactions.csv"
METADATA_FILE = "data/milestone2/talks_metadata.csv"
CLEANED_DATA_FILE = "data/ted_talks_cleaned.csv"
SBERT_FILE = "data/milestone2/sbert_embeddings.npy"

OUTPUT_FILE = "data/hybrid_recommendations.csv"

COLLAB_WEIGHT = 0.60
CONTENT_WEIGHT = 0.40

TOP_N = 10
RANDOM_STATE = 42


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading TED Talks and user interaction data...")

interactions = pd.read_csv(INTERACTIONS_FILE)
metadata = pd.read_csv(METADATA_FILE)
cleaned_data = pd.read_csv(CLEANED_DATA_FILE)

required_interaction_columns = {"user_id", "talk_id", "rating"}
required_metadata_columns = {"talk_id", "title", "speaker_1"}

if not required_interaction_columns.issubset(interactions.columns):
    raise ValueError(
        "user_interactions.csv must contain user_id, talk_id and rating."
    )

if not required_metadata_columns.issubset(metadata.columns):
    raise ValueError(
        "talks_metadata.csv must contain talk_id, title and speaker_1."
    )

if "talk_id" not in cleaned_data.columns:
    raise ValueError("Cleaned dataset must contain talk_id.")

interactions["user_id"] = interactions["user_id"].astype(str)
interactions["talk_id"] = interactions["talk_id"].astype(str)

metadata["talk_id"] = metadata["talk_id"].astype(str)
cleaned_data["talk_id"] = cleaned_data["talk_id"].astype(str)

interactions["rating"] = pd.to_numeric(
    interactions["rating"], errors="coerce"
)

interactions = interactions.dropna(
    subset=["user_id", "talk_id", "rating"]
)

interactions = interactions[
    interactions["talk_id"].isin(metadata["talk_id"])
].copy()

interactions = (
    interactions.groupby(
        ["user_id", "talk_id"],
        as_index=False
    )["rating"].mean()
)

if metadata["talk_id"].duplicated().any():
    raise ValueError("Duplicate talk_id values in metadata.")

if cleaned_data["talk_id"].duplicated().any():
    raise ValueError("Duplicate talk_id values in cleaned data.")


# --------------------------------------------------
# 3. LOAD AND ALIGN SBERT EMBEDDINGS
# --------------------------------------------------

print("\nLoading SBERT embeddings...")

sbert_embeddings = np.load(SBERT_FILE)

if len(sbert_embeddings) != len(cleaned_data):
    raise ValueError(
        "SBERT embedding count does not match cleaned dataset rows."
    )

embedding_df = pd.DataFrame({
    "talk_id": cleaned_data["talk_id"].values,
    "embedding_index": np.arange(len(cleaned_data))
})

embedding_df = metadata[["talk_id"]].merge(
    embedding_df,
    on="talk_id",
    how="left",
    validate="one_to_one"
)

if embedding_df["embedding_index"].isna().any():
    raise ValueError(
        "Some metadata talk IDs do not have matching SBERT embeddings."
    )

embedding_indices = (
    embedding_df["embedding_index"].astype(int).to_numpy()
)

content_matrix = sbert_embeddings[embedding_indices]
content_matrix = normalize(content_matrix)

print("SBERT embeddings loaded successfully.")
print("Content matrix shape:", content_matrix.shape)


# --------------------------------------------------
# 4. CREATE USER-ITEM MATRIX
# --------------------------------------------------

print("\nCreating user-item matrix...")

user_item_matrix = interactions.pivot_table(
    index="user_id",
    columns="talk_id",
    values="rating",
    aggfunc="mean",
    fill_value=0
)

talk_ids = metadata["talk_id"].tolist()

user_item_matrix = user_item_matrix.reindex(
    columns=talk_ids,
    fill_value=0
)

# IMPORTANT: Sort user IDs numerically.
try:
    user_item_matrix = user_item_matrix.loc[
        sorted(user_item_matrix.index, key=int)
    ]
except ValueError:
    raise ValueError(
        "User IDs must be numeric, such as User 1, User 2, etc. "
        "If your IDs contain text prefixes, update the sorting logic."
    )

print("User-item matrix shape:", user_item_matrix.shape)


# --------------------------------------------------
# 5. TRAIN COLLABORATIVE FILTERING MODEL
# --------------------------------------------------

print("\nTraining collaborative filtering model...")

if min(user_item_matrix.shape) <= 1:
    raise ValueError(
        "Not enough users or talks to train the SVD model."
    )

n_components = min(
    20,
    min(user_item_matrix.shape) - 1
)

svd = TruncatedSVD(
    n_components=n_components,
    random_state=RANDOM_STATE
)

user_factors = svd.fit_transform(user_item_matrix)

predicted_ratings = (
    user_factors @ svd.components_
)

print("Collaborative filtering model trained successfully.")
print("SVD components:", n_components)


# --------------------------------------------------
# 6. HYBRID RECOMMENDATION FUNCTION
# --------------------------------------------------

def recommend_for_user(user_id, top_n=TOP_N):

    user_id = str(user_id)

    if user_id not in user_item_matrix.index:
        return pd.DataFrame()

    user_index = user_item_matrix.index.get_loc(user_id)

    user_ratings = user_item_matrix.loc[user_id]

    rated_mask = user_ratings.to_numpy() > 0

    # Collaborative filtering scores
    collaborative_scores = predicted_ratings[user_index]

    # Find talks rated 4 or above.
    liked_indices = np.where(
        user_ratings.to_numpy() >= 4
    )[0]

    # If no highly rated talks, use all rated talks.
    if len(liked_indices) == 0:
        liked_indices = np.where(rated_mask)[0]

    # SBERT content-based scores
    if len(liked_indices) > 0:

        liked_ratings = user_ratings.to_numpy()[liked_indices]

        profile_weights = np.maximum(
            liked_ratings - 3,
            1
        )

        user_profile = np.average(
            content_matrix[liked_indices],
            axis=0,
            weights=profile_weights
        )

        user_profile = normalize(
            user_profile.reshape(1, -1)
        )[0]

        content_scores = content_matrix @ user_profile

    else:
        content_scores = np.zeros(len(metadata))

    # Normalize both score sets.
    collaborative_scores = minmax_scale(
        collaborative_scores
    )

    content_scores = minmax_scale(
        content_scores
    )

    # Combine both approaches.
    hybrid_scores = (
        COLLAB_WEIGHT * collaborative_scores
        + CONTENT_WEIGHT * content_scores
    )

    # Exclude already-rated talks.
    hybrid_scores[rated_mask] = -np.inf

    # Select top recommendations.
    recommendation_indices = np.argsort(
        hybrid_scores
    )[::-1]

    recommendation_indices = recommendation_indices[
        np.isfinite(hybrid_scores[recommendation_indices])
    ][:top_n]

    recommendations = metadata.iloc[
        recommendation_indices
    ][["talk_id", "title", "speaker_1"]].copy()

    recommendations["collaborative_score"] = (
        collaborative_scores[recommendation_indices]
    )

    recommendations["content_score"] = (
        content_scores[recommendation_indices]
    )

    recommendations["hybrid_score"] = (
        hybrid_scores[recommendation_indices]
    )

    recommendations["rank"] = range(
        1, len(recommendations) + 1
    )

    return recommendations.reset_index(drop=True)


# --------------------------------------------------
# 7. GENERATE RECOMMENDATIONS FOR ALL USERS
# --------------------------------------------------

print("\nGenerating hybrid recommendations for all users...")

all_results = []

# IMPORTANT: Generate recommendations in numerical user order.
for user_id in sorted(user_item_matrix.index, key=int):

    recommendations = recommend_for_user(
        user_id,
        top_n=TOP_N
    )

    if not recommendations.empty:

        recommendations.insert(
            0,
            "user_id",
            user_id
        )

        all_results.append(recommendations)


# --------------------------------------------------
# 8. COMBINE AND SORT FINAL RESULTS
# --------------------------------------------------

if all_results:

    final_results = pd.concat(
        all_results,
        ignore_index=True
    )

    # Ensure final CSV is also in numerical user order.
    final_results["user_id"] = (
        final_results["user_id"].astype(int)
    )

    final_results = final_results.sort_values(
        by=["user_id", "rank"],
        ascending=[True, True]
    ).reset_index(drop=True)

    os.makedirs("data", exist_ok=True)

    final_results.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\nHybrid recommendations generated successfully!")

    print("Total users:", user_item_matrix.shape[0])
    print("Total recommendations:", len(final_results))
    print("Saved file:", OUTPUT_FILE)

    print("\nSample recommendations in numerical order:")

    print(
        final_results.head(20).to_string(index=False)
    )

    print("\nUser order verification:")
    print(
        sorted(
            final_results["user_id"].unique().tolist()
        )[:20]
    )

else:
    print("No recommendations were generated.")

print("\nHybrid filtering process completed.")
