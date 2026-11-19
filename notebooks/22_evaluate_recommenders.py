
import numpy as np
import pandas as pd
from scipy.sparse import load_npz

# Load matrices
train_matrix = load_npz("data/processed/train_matrix.npz")
test_matrix = load_npz("data/processed/test_matrix.npz")
similarity_matrix = load_npz("data/processed/ted_similarity_matrix.npz")

# Load trained collaborative factors
user_factors = np.load("models/user_factors.npy")
item_factors = np.load("models/item_factors.npy")

collaborative_scores = user_factors @ item_factors.T

# Evaluation settings
K = 10
ALPHA = 0.5


def normalize_scores(scores):
    minimum = scores.min()
    maximum = scores.max()

    if maximum == minimum:
        return np.zeros_like(scores)

    return (scores - minimum) / (maximum - minimum)


def get_recommendations(user_index, method):

    train_items = train_matrix[user_index].indices

    # Content-based scores
    if len(train_items) > 0:
        content_scores = np.asarray(
            similarity_matrix[train_items].mean(axis=0)
        ).ravel()
    else:
        content_scores = np.zeros(train_matrix.shape[1])

    # Collaborative scores
    collab_scores = collaborative_scores[user_index].copy()

    if method == "content":
        scores = content_scores

    elif method == "collaborative":
        scores = collab_scores

    elif method == "hybrid":
        scores = (
            ALPHA * normalize_scores(content_scores)
            + (1 - ALPHA) * normalize_scores(collab_scores)
        )

    else:
        raise ValueError("Invalid recommendation method")

    # Exclude training favourites
    scores[train_items] = -np.inf

    return np.argsort(scores)[::-1][:K]


def precision_at_k(recommended, relevant):
    hits = sum(item in relevant for item in recommended)
    return hits / K


def recall_at_k(recommended, relevant):
    hits = sum(item in relevant for item in recommended)
    return hits / len(relevant)


def ndcg_at_k(recommended, relevant):
    dcg = sum(
        1 / np.log2(rank + 2)
        for rank, item in enumerate(recommended)
        if item in relevant
    )

    ideal_hits = min(len(relevant), K)

    idcg = sum(
        1 / np.log2(rank + 2)
        for rank in range(ideal_hits)
    )

    return dcg / idcg if idcg > 0 else 0


def average_precision_at_k(recommended, relevant):
    hits = 0
    precision_sum = 0

    for rank, item in enumerate(recommended, start=1):
        if item in relevant:
            hits += 1
            precision_sum += hits / rank

    denominator = min(len(relevant), K)

    return precision_sum / denominator if denominator else 0


methods = ["content", "collaborative", "hybrid"]

results = []

# Evaluate users who have held-out favourites
for user_index in range(train_matrix.shape[0]):

    relevant = set(test_matrix[user_index].indices)

    if len(relevant) == 0:
        continue

    for method in methods:

        recommended = get_recommendations(
            user_index, method
        )

        results.append({
            "method": method,
            "precision": precision_at_k(recommended, relevant),
            "recall": recall_at_k(recommended, relevant),
            "ndcg": ndcg_at_k(recommended, relevant),
            "map": average_precision_at_k(recommended, relevant)
        })


# Calculate average performance
results_df = pd.DataFrame(results)

summary = results_df.groupby("method").mean().round(4)

print("\nRECOMMENDATION MODEL EVALUATION")
print(summary)

# Save evaluation results
summary.to_csv("reports/evaluation_metrics.csv")

print("\nEvaluation results saved successfully!")
