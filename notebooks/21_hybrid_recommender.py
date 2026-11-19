
import numpy as np
import pandas as pd
import joblib
from scipy.sparse import load_npz

# Load matrices and mappings
train_matrix = load_npz("data/processed/train_matrix.npz")
similarity_matrix = load_npz("data/processed/ted_similarity_matrix.npz")

user_factors = np.load("models/user_factors.npy")
item_factors = np.load("models/item_factors.npy")

talk_mapping = pd.read_csv(
    "data/processed/complete_talk_mapping.csv"
)

# Collaborative filtering scores
collaborative_scores = user_factors @ item_factors.T


def normalize_scores(scores):
    minimum = scores.min()
    maximum = scores.max()

    if maximum == minimum:
        return np.zeros_like(scores)

    return (scores - minimum) / (maximum - minimum)


def hybrid_recommend(user_index, top_n=5, alpha=0.5):

    # Get talks liked by this user in training data
    liked_indices = train_matrix[user_index].indices

    if len(liked_indices) == 0:
        raise ValueError("This user has no training favourites.")

    # Content-based scores: average similarity to liked talks
    content_scores = np.asarray(
        similarity_matrix[liked_indices].mean(axis=0)
    ).ravel()

    # Collaborative scores
    collab_scores = collaborative_scores[user_index]

    # Normalize both score sets
    content_normalized = normalize_scores(content_scores)
    collab_normalized = normalize_scores(collab_scores)

    # Combine both recommendation signals
    hybrid_scores = (
        alpha * content_normalized
        + (1 - alpha) * collab_normalized
    )

    # Exclude talks already liked in training
    hybrid_scores[liked_indices] = -np.inf

    # Get top recommendations
    top_indices = np.argsort(hybrid_scores)[::-1][:top_n]

    recommendations = talk_mapping[
        talk_mapping["talk_index"].isin(top_indices)
    ].copy()

    ranking = {
        index: rank + 1
        for rank, index in enumerate(top_indices)
    }

    recommendations["rank"] = recommendations[
        "talk_index"
    ].map(ranking)

    recommendations["hybrid_score"] = recommendations[
        "talk_index"
    ].map(lambda index: hybrid_scores[index])

    recommendations = recommendations.sort_values("rank")

    return recommendations[
        ["rank", "title", "speaker", "hybrid_score", "url"]
    ]


# Test hybrid recommendations
print("HYBRID RECOMMENDATION RESULTS")

print(
    hybrid_recommend(
        user_index=0,
        top_n=5,
        alpha=0.5
    ).to_string(index=False)
)

# Save hybrid configuration
joblib.dump(
    {"alpha": 0.5, "method": "weighted hybrid"},
    "models/hybrid_config.pkl"
)

print("\nHybrid recommendation configuration saved!")
