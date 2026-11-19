
import numpy as np
import pandas as pd
from scipy.sparse import load_npz

# Load required files
train_matrix = load_npz("data/processed/train_matrix.npz")
user_mapping = pd.read_csv("data/processed/user_index_mapping.csv")
talk_mapping = pd.read_csv("data/processed/complete_talk_mapping.csv")

user_factors = np.load("models/user_factors.npy")
item_factors = np.load("models/item_factors.npy")

# Generate predicted preference scores
predicted_scores = user_factors @ item_factors.T


def recommend_for_user(user_index, top_n=5):

    # Get scores for the selected user
    scores = predicted_scores[user_index].copy()

    # Exclude talks already present in training data
    already_liked = train_matrix[user_index].toarray().ravel()
    scores[already_liked > 0] = -np.inf

    # Find top recommended talks
    recommended_indices = np.argsort(scores)[::-1][:top_n]

    # Get talk details
    recommendations = talk_mapping[
        talk_mapping["talk_index"].isin(recommended_indices)
    ].copy()

    # Preserve recommendation ranking
    rank_order = {
        talk_index: rank + 1
        for rank, talk_index in enumerate(recommended_indices)
    }

    recommendations["rank"] = recommendations[
        "talk_index"
    ].map(rank_order)

    recommendations["predicted_score"] = recommendations[
        "talk_index"
    ].map(lambda index: scores[index])

    recommendations = recommendations.sort_values("rank")

    return recommendations[
        ["rank", "title", "speaker", "predicted_score", "url"]
    ]


# Test with the first user
print("COLLABORATIVE FILTERING RECOMMENDATIONS")
print(recommend_for_user(user_index=0, top_n=5).to_string(index=False))
