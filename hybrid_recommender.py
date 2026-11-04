
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.sparse import csr_matrix, load_npz
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity

# -----------------------------------------
# Paths
# -----------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
META_FILE = DATA_DIR / "milestone2" / "talks_metadata.csv"
INTERACTIONS_FILE = DATA_DIR / "user_interactions.csv"
TFIDF_FILE = DATA_DIR / "milestone2" / "tfidf_matrix.npz"
OUTPUT_FILE = DATA_DIR / "hybrid_recommendations.csv"

# -----------------------------------------
# Load data
# -----------------------------------------
metadata = pd.read_csv(META_FILE)
ratings = pd.read_csv(INTERACTIONS_FILE)
tfidf_matrix = load_npz(TFIDF_FILE)

# Ensure metadata and TF-IDF rows align
if len(metadata) != tfidf_matrix.shape[0]:
    raise ValueError(
        "Metadata rows and TF-IDF matrix rows do not match."
    )

# Keep ratings for talks available in metadata
ratings = ratings[ratings["talk_id"].isin(metadata["talk_id"])].copy()

# Average duplicate ratings
ratings = (
    ratings.groupby(["user_id", "talk_id"], as_index=False)["rating"]
    .mean()
)

# -----------------------------------------
# Create user-item matrix
# -----------------------------------------
user_ids = sorted(ratings["user_id"].unique())
talk_ids = metadata["talk_id"].tolist()

user_to_idx = {uid: i for i, uid in enumerate(user_ids)}
talk_to_idx = {tid: i for i, tid in enumerate(talk_ids)}

rows = ratings["user_id"].map(user_to_idx).to_numpy()
cols = ratings["talk_id"].map(talk_to_idx).to_numpy()
values = ratings["rating"].to_numpy(dtype=float)

user_item = csr_matrix(
    (values, (rows, cols)),
    shape=(len(user_ids), len(talk_ids))
)

# -----------------------------------------
# Collaborative filtering: Truncated SVD
# -----------------------------------------
min_dimension = min(user_item.shape)

if min_dimension < 2:
    raise ValueError("Not enough users or talks for Truncated SVD.")

n_components = min(20, min_dimension - 1)

svd = TruncatedSVD(
    n_components=n_components,
    random_state=42
)

user_factors = svd.fit_transform(user_item)
collab_scores_all = user_factors @ svd.components_

# -----------------------------------------
# Helper: min-max normalization
# -----------------------------------------
def normalize_scores(scores):
    scores = np.asarray(scores, dtype=float)

    min_score = np.min(scores)
    max_score = np.max(scores)

    if max_score == min_score:
        return np.zeros_like(scores)

    return (scores - min_score) / (max_score - min_score)

# -----------------------------------------
# Hybrid recommendation function
# -----------------------------------------
def recommend_hybrid(user_id, top_n=10,
                     collaborative_weight=0.6,
                     content_weight=0.4):

    if user_id not in user_to_idx:
        raise ValueError(f"User ID {user_id} not found.")

    if not np.isclose(
        collaborative_weight + content_weight, 1.0
    ):
        raise ValueError("Weights must add up to 1.0.")

    user_idx = user_to_idx[user_id]

    # Collaborative scores for this user
    collaborative_scores = collab_scores_all[user_idx].copy()
    collaborative_scores = normalize_scores(collaborative_scores)

    # Identify talks already rated by user
    rated_indices = user_item[user_idx].indices

    # Content score based on positively rated talks
    user_ratings = ratings[ratings["user_id"] == user_id]

    positive_ratings = user_ratings[user_ratings["rating"] >= 4]

    if len(positive_ratings) > 0:
        positive_indices = [
            talk_to_idx[tid]
            for tid in positive_ratings["talk_id"]
            if tid in talk_to_idx
        ]

        # Compare liked talks against all talks
        similarity_matrix = cosine_similarity(
            tfidf_matrix[positive_indices],
            tfidf_matrix
        )

        # Average similarity across the user's positively rated talks
        content_scores = similarity_matrix.mean(axis=0)
        content_scores = normalize_scores(content_scores)

    else:
        # No positive ratings: use collaborative scores only
        content_scores = np.zeros(len(talk_ids))
        collaborative_weight = 1.0
        content_weight = 0.0

    # Combine the two score types
    hybrid_scores = (
        collaborative_weight * collaborative_scores
        + content_weight * content_scores
    )

    # Exclude talks already rated
    hybrid_scores[rated_indices] = -np.inf

    top_indices = np.argsort(hybrid_scores)[::-1][:top_n]

    results = metadata.iloc[top_indices][["talk_id", "title"]].copy()
    results["collaborative_score"] = collaborative_scores[top_indices]
    results["content_score"] = content_scores[top_indices]
    results["hybrid_score"] = hybrid_scores[top_indices]

    return results

# -----------------------------------------
# Generate recommendations for all users
# -----------------------------------------
all_results = []

for user_id in user_ids:
    recs = recommend_hybrid(user_id, top_n=10)
    recs.insert(0, "user_id", user_id)
    all_results.append(recs)

final_df = pd.concat(all_results, ignore_index=True)
final_df.to_csv(OUTPUT_FILE, index=False)

# -----------------------------------------
# Display sample
# -----------------------------------------
sample_user = user_ids[0]

print(f"\nHybrid recommendations for User {sample_user}:")
print(recommend_hybrid(sample_user, top_n=10).to_string(index=False))

print(f"\nSaved hybrid recommendations to: {OUTPUT_FILE}")
print(f"User-item matrix shape: {user_item.shape}")
print(f"TF-IDF matrix shape: {tfidf_matrix.shape}")
