
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.decomposition import TruncatedSVD
from scipy.sparse import csr_matrix

# -----------------------------------------
# Paths
# -----------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
META_FILE = DATA_DIR / "milestone2" / "talks_metadata.csv"
INTERACTIONS_FILE = DATA_DIR / "user_interactions.csv"
OUTPUT_FILE = DATA_DIR / "collaborative_recommendations.csv"

# -----------------------------------------
# Load data
# -----------------------------------------
metadata = pd.read_csv(META_FILE)
ratings = pd.read_csv(INTERACTIONS_FILE)

required_meta = {"talk_id", "title"}
required_ratings = {"user_id", "talk_id", "rating"}

if not required_meta.issubset(metadata.columns):
    raise ValueError(f"Metadata must contain: {required_meta}")

if not required_ratings.issubset(ratings.columns):
    raise ValueError(f"Interactions must contain: {required_ratings}")

# Keep only talk IDs present in metadata
ratings = ratings[ratings["talk_id"].isin(metadata["talk_id"])].copy()

# If duplicate user-talk ratings exist, average them
ratings = (
    ratings.groupby(["user_id", "talk_id"], as_index=False)["rating"]
    .mean()
)

# -----------------------------------------
# Create user-item matrix
# -----------------------------------------
user_ids = sorted(ratings["user_id"].unique())
talk_ids = metadata["talk_id"].tolist()

user_to_idx = {user_id: i for i, user_id in enumerate(user_ids)}
talk_to_idx = {talk_id: i for i, talk_id in enumerate(talk_ids)}

rows = ratings["user_id"].map(user_to_idx).to_numpy()
cols = ratings["talk_id"].map(talk_to_idx).to_numpy()
values = ratings["rating"].to_numpy(dtype=float)

user_item = csr_matrix(
    (values, (rows, cols)),
    shape=(len(user_ids), len(talk_ids))
)

# -----------------------------------------
# Train Truncated SVD
# -----------------------------------------
min_dimension = min(user_item.shape)

if min_dimension < 2:
    raise ValueError("Not enough users or talks for Truncated SVD.")

n_components = min(20, min_dimension - 1)

model = TruncatedSVD(
    n_components=n_components,
    random_state=42
)

user_factors = model.fit_transform(user_item)
predicted_ratings = user_factors @ model.components_

# -----------------------------------------
# Recommendation function
# -----------------------------------------
def recommend_for_user(user_id, top_n=10):
    if user_id not in user_to_idx:
        raise ValueError(f"User ID {user_id} is not present in the data.")

    user_idx = user_to_idx[user_id]
    scores = predicted_ratings[user_idx].copy()

    # Exclude talks already rated by this user
    rated_indices = user_item[user_idx].indices
    scores[rated_indices] = -np.inf

    top_indices = np.argsort(scores)[::-1][:top_n]

    results = metadata.iloc[top_indices][["talk_id", "title"]].copy()
    results["predicted_rating"] = scores[top_indices]
    return results

# -----------------------------------------
# Generate recommendations for all users
# -----------------------------------------
all_recommendations = []

for user_id in user_ids:
    recs = recommend_for_user(user_id, top_n=10)
    recs.insert(0, "user_id", user_id)
    all_recommendations.append(recs)

output_df = pd.concat(all_recommendations, ignore_index=True)
output_df.to_csv(OUTPUT_FILE, index=False)

# -----------------------------------------
# Display sample
# -----------------------------------------
sample_user = user_ids[1]

print(f"\nCollaborative recommendations for User {sample_user}:")
print(recommend_for_user(sample_user, top_n=10).to_string(index=False))

print(f"\nSaved recommendations to: {OUTPUT_FILE}")
print(f"User-item matrix shape: {user_item.shape}")
print(f"Number of SVD components: {n_components}")
