from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize, minmax_scale


# -----------------------------------------
# FILE PATHS AND SETTINGS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

INTERACTIONS_FILE = DATA_DIR / "user_interactions.csv"

METADATA_FILE = DATA_DIR / "milestone2" / "talks_metadata.csv"

CLEANED_DATA_FILE = DATA_DIR / "ted_talks_cleaned.csv"

SBERT_FILE = DATA_DIR / "milestone2" / "sbert_embeddings.npy"

COLLAB_WEIGHT = 0.60
CONTENT_WEIGHT = 0.40

RANDOM_STATE = 42


# -----------------------------------------
# LOAD MODEL AND DATA
# -----------------------------------------

@st.cache_resource(show_spinner="Loading recommendation engine...")
def load_recommender():

    interactions = pd.read_csv(INTERACTIONS_FILE)
    metadata = pd.read_csv(METADATA_FILE)
    cleaned_data = pd.read_csv(CLEANED_DATA_FILE)

    required_interaction_columns = {"user_id", "talk_id", "rating"}
    required_metadata_columns = {"talk_id", "title", "speaker_1"}

    if not required_interaction_columns.issubset(interactions.columns):
        raise ValueError("Interaction dataset is missing required columns.")

    if not required_metadata_columns.issubset(metadata.columns):
        raise ValueError("Metadata is missing required columns.")

    # Convert IDs to consistent string format.
    interactions["user_id"] = interactions["user_id"].astype(str)
    interactions["talk_id"] = interactions["talk_id"].astype(str)
    metadata["talk_id"] = metadata["talk_id"].astype(str)
    cleaned_data["talk_id"] = cleaned_data["talk_id"].astype(str)

    interactions["rating"] = pd.to_numeric(
        interactions["rating"],
        errors="coerce"
    )

    interactions = interactions.dropna(
        subset=["user_id", "talk_id", "rating"]
    )

    interactions = interactions[
        interactions["talk_id"].isin(metadata["talk_id"])
    ].copy()

    interactions = interactions.groupby(
        ["user_id", "talk_id"],
        as_index=False
    )["rating"].mean()

    if metadata["talk_id"].duplicated().any():
        raise ValueError("Duplicate talk IDs in metadata.")

    if cleaned_data["talk_id"].duplicated().any():
        raise ValueError("Duplicate talk IDs in cleaned data.")

    # -----------------------------------------
    # LOAD AND ALIGN SBERT EMBEDDINGS
    # -----------------------------------------

    embeddings = np.load(SBERT_FILE)

    if len(embeddings) != len(cleaned_data):
        raise ValueError("Embedding count does not match cleaned dataset.")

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
        raise ValueError("Some metadata records have no matching embeddings.")

    embedding_indices = embedding_df["embedding_index"].astype(int).to_numpy()

    content_matrix = normalize(embeddings[embedding_indices])

    # -----------------------------------------
    # CREATE USER-ITEM MATRIX
    # -----------------------------------------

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

    try:
        user_item_matrix = user_item_matrix.loc[
            sorted(user_item_matrix.index, key=int)
        ]
    except ValueError:
        raise ValueError("User IDs must be numeric.")

    # -----------------------------------------
    # TRAIN TRUNCATED SVD
    # -----------------------------------------

    if min(user_item_matrix.shape) <= 1:
        raise ValueError("Not enough users or talks to train SVD.")

    n_components = min(20, min(user_item_matrix.shape) - 1)

    svd = TruncatedSVD(
        n_components=n_components,
        random_state=RANDOM_STATE
    )

    user_factors = svd.fit_transform(user_item_matrix)

    predicted_ratings = user_factors @ svd.components_

    return {
        "metadata": metadata,
        "interactions": interactions,
        "user_item_matrix": user_item_matrix,
        "content_matrix": content_matrix,
        "predicted_ratings": predicted_ratings,
        "talk_ids": talk_ids,
        "svd": svd,
        "n_components": n_components
    }


# -----------------------------------------
# RECOMMENDATION FUNCTION
# -----------------------------------------

def recommend_for_user(model, user_id, top_n=10):

    user_id = str(user_id)

    metadata = model["metadata"]
    user_item_matrix = model["user_item_matrix"]
    content_matrix = model["content_matrix"]
    predicted_ratings = model["predicted_ratings"]

    if user_id not in user_item_matrix.index:
        raise ValueError(f"User ID {user_id} was not found.")

    user_index = user_item_matrix.index.get_loc(user_id)

    user_ratings = user_item_matrix.loc[user_id].to_numpy()

    rated_mask = user_ratings > 0

    # Collaborative scores
    collaborative_scores = predicted_ratings[user_index].copy()

    # Identify positively rated talks
    liked_indices = np.where(user_ratings >= 4)[0]

    if len(liked_indices) == 0:
        liked_indices = np.where(rated_mask)[0]

    # SBERT content profile
    if len(liked_indices) > 0:

        liked_ratings = user_ratings[liked_indices]

        profile_weights = np.maximum(liked_ratings - 3, 1)

        user_profile = np.average(
            content_matrix[liked_indices],
            axis=0,
            weights=profile_weights
        )

        user_profile = normalize(user_profile.reshape(1, -1))[0]

        content_scores = content_matrix @ user_profile

    else:

        content_scores = np.zeros(len(metadata))

    # Normalize individual scores
    collaborative_scores = minmax_scale(collaborative_scores)
    content_scores = minmax_scale(content_scores)

    # Combine both approaches
    hybrid_scores = (
        COLLAB_WEIGHT * collaborative_scores
        + CONTENT_WEIGHT * content_scores
    )

    # Exclude already-rated talks
    hybrid_scores[rated_mask] = -np.inf

    # Select Top N
    recommendation_indices = np.argsort(hybrid_scores)[::-1]

    recommendation_indices = recommendation_indices[
        np.isfinite(hybrid_scores[recommendation_indices])
    ][:top_n]

    # Retrieve complete talk details
    recommendations = metadata.iloc[recommendation_indices].copy()

    recommendations["collaborative_score"] = collaborative_scores[recommendation_indices]
    recommendations["content_score"] = content_scores[recommendation_indices]
    recommendations["hybrid_score"] = hybrid_scores[recommendation_indices]

    recommendations["rank"] = range(1, len(recommendations) + 1)

    return recommendations.reset_index(drop=True)