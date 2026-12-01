
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path
from scipy.sparse import load_npz, csr_matrix
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity


# ============================================================
# 1. PROJECT PATHS AND CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
MILESTONE2_DIR = DATA_DIR / "milestone2"
EVALUATION_DIR = DATA_DIR / "evaluation"

METADATA_FILE = MILESTONE2_DIR / "talks_metadata.csv"
TRAIN_FILE = DATA_DIR / "train_interactions.csv"
TEST_FILE = DATA_DIR / "test_interactions.csv"
TFIDF_FILE = MILESTONE2_DIR / "tfidf_matrix.npz"

EVALUATION_DIR.mkdir(parents=True, exist_ok=True)

K = 10
RELEVANCE_THRESHOLD = 4
SVD_COMPONENTS = 20

# Hybrid model weights
CONTENT_WEIGHT = 0.40
COLLABORATIVE_WEIGHT = 0.60


# ============================================================
# 2. LOAD DATA
# ============================================================

print("\nLoading TED Talks data...")

metadata = pd.read_csv(METADATA_FILE)
train_df = pd.read_csv(TRAIN_FILE)
test_df = pd.read_csv(TEST_FILE)

tfidf_matrix = load_npz(TFIDF_FILE)

print("\nValidating interaction data...")

required_metadata_columns = {"talk_id"}

required_interaction_columns = {
    "user_id",
    "talk_id",
    "rating"
}

if not required_metadata_columns.issubset(metadata.columns):
    raise ValueError("Metadata file must contain talk_id.")

if not required_interaction_columns.issubset(train_df.columns):
    raise ValueError("Training file is missing required columns.")

if not required_interaction_columns.issubset(test_df.columns):
    raise ValueError("Testing file is missing required columns.")

if metadata["talk_id"].duplicated().any():
    raise ValueError("Duplicate talk_id values found in metadata.")

if train_df[["user_id", "talk_id"]].duplicated().any():
    raise ValueError("Duplicate user-talk pairs found in training data.")

if test_df[["user_id", "talk_id"]].duplicated().any():
    raise ValueError("Duplicate user-talk pairs found in testing data.")

if train_df["rating"].isna().any() or test_df["rating"].isna().any():
    raise ValueError("Missing ratings found in interaction data.")

if not train_df["rating"].between(1, 5).all():
    raise ValueError("Training ratings must be between 1 and 5.")

if not test_df["rating"].between(1, 5).all():
    raise ValueError("Testing ratings must be between 1 and 5.")

# Check for overlap between training and testing data
train_pairs = set(
    zip(train_df["user_id"], train_df["talk_id"])
)

test_pairs = set(
    zip(test_df["user_id"], test_df["talk_id"])
)

if train_pairs & test_pairs:
    raise ValueError(
        "Training and testing data contain overlapping interactions."
    )

# Keep only interactions referencing talks in metadata
valid_talk_ids = set(metadata["talk_id"])

train_df = train_df[
    train_df["talk_id"].isin(valid_talk_ids)
].copy()

test_df = test_df[
    test_df["talk_id"].isin(valid_talk_ids)
].copy()

print(f"Number of TED Talks: {len(metadata)}")
print(f"Number of users: {train_df['user_id'].nunique()}")
print(f"Training interactions: {len(train_df)}")
print(f"Testing interactions: {len(test_df)}")
print(f"TF-IDF matrix shape: {tfidf_matrix.shape}")

if tfidf_matrix.shape[0] != len(metadata):
    raise ValueError(
        "TF-IDF matrix rows must match metadata rows."
    )


# ============================================================
# 3. CREATE INDEX MAPPINGS
# ============================================================

talk_to_idx = {
    talk_id: index
    for index, talk_id in enumerate(metadata["talk_id"])
}

user_ids = sorted(train_df["user_id"].unique())

user_to_idx = {
    user_id: index
    for index, user_id in enumerate(user_ids)
}

num_users = len(user_ids)
num_talks = len(metadata)

# Convert user IDs and talk IDs into matrix indices
train_df["user_idx"] = train_df["user_id"].map(user_to_idx)
train_df["talk_idx"] = train_df["talk_id"].map(talk_to_idx)

test_df["user_idx"] = test_df["user_id"].map(user_to_idx)
test_df["talk_idx"] = test_df["talk_id"].map(talk_to_idx)

# Keep test interactions for users present in training data
test_df = test_df.dropna(
    subset=["user_idx", "talk_idx"]
).copy()

train_df["user_idx"] = train_df["user_idx"].astype(int)
train_df["talk_idx"] = train_df["talk_idx"].astype(int)

test_df["user_idx"] = test_df["user_idx"].astype(int)
test_df["talk_idx"] = test_df["talk_idx"].astype(int)


# ============================================================
# 4. CREATE USER-ITEM INTERACTION MATRIX
# ============================================================

print("\nCreating user-item interaction matrix...")

user_item_matrix = csr_matrix(
    (
        train_df["rating"].astype(float),
        (
            train_df["user_idx"],
            train_df["talk_idx"]
        )
    ),
    shape=(num_users, num_talks)
)

print("User-item matrix shape:", user_item_matrix.shape)


# ============================================================
# 5. TRAIN COLLABORATIVE FILTERING MODEL
# ============================================================

print("\nTraining collaborative filtering model...")

if min(user_item_matrix.shape) <= 1:
    raise ValueError(
        "Not enough users or talks to train the SVD model."
    )

n_components = min(
    SVD_COMPONENTS,
    min(user_item_matrix.shape) - 1
)

svd_model = TruncatedSVD(
    n_components=n_components,
    random_state=42
)

user_factors = svd_model.fit_transform(
    user_item_matrix
)

item_factors = svd_model.components_

print("SVD components:", n_components)

print(
    "Explained variance ratio:",
    round(svd_model.explained_variance_ratio_.sum(), 4)
)

# Generate predicted user preferences for all talks
collaborative_predictions = (
    user_factors @ item_factors
)


# ============================================================
# 6. PREPARE RELEVANT TEST ITEMS
# ============================================================

# Ratings >= 4 are treated as relevant recommendations
relevant_test_items = {}

for user_id, group in test_df.groupby("user_id"):

    relevant_items = set(
        group.loc[
            group["rating"] >= RELEVANCE_THRESHOLD,
            "talk_idx"
        ].astype(int)
    )

    relevant_test_items[user_to_idx[user_id]] = relevant_items


# ============================================================
# 7. CONTENT-BASED RECOMMENDATION SCORES
# ============================================================

def get_content_scores(user_idx):

    user_interactions = train_df[
        train_df["user_idx"] == user_idx
    ]

    # Get talks positively rated by the user
    liked_talks = user_interactions[
        user_interactions["rating"] >= RELEVANCE_THRESHOLD
    ]["talk_idx"].to_numpy(dtype=int)

    if len(liked_talks) == 0:
        return np.zeros(num_talks)

    # Create average user TF-IDF profile
    # IMPORTANT: Convert np.matrix into a regular NumPy array
    user_profile = np.asarray(
        tfidf_matrix[liked_talks].mean(axis=0)
    )

    # Calculate cosine similarity between user profile
    # and all TED Talk TF-IDF vectors
    content_scores = cosine_similarity(
        user_profile,
        tfidf_matrix
    ).ravel()

    return content_scores


# ============================================================
# 8. SCORE NORMALIZATION
# ============================================================

def normalize_scores(scores):

    scores = np.asarray(scores, dtype=float)

    min_score = np.min(scores)
    max_score = np.max(scores)

    if max_score == min_score:
        return np.zeros_like(scores)

    return (
        (scores - min_score)
        / (max_score - min_score)
    )


# ============================================================
# 9. GENERATE RECOMMENDATIONS
# ============================================================

def get_recommendations(user_idx, model_name, top_n=K):

    content_scores = get_content_scores(user_idx)

    collaborative_scores = collaborative_predictions[user_idx]

    # Normalize both recommendation score arrays
    normalized_content = normalize_scores(content_scores)

    normalized_collaborative = normalize_scores(
        collaborative_scores
    )

    if model_name == "content":

        scores = normalized_content

    elif model_name == "collaborative":

        scores = normalized_collaborative

    elif model_name == "hybrid":

        scores = (
            CONTENT_WEIGHT * normalized_content
            + COLLABORATIVE_WEIGHT * normalized_collaborative
        )

    else:
        raise ValueError(
            f"Unknown recommendation model: {model_name}"
        )

    # Exclude talks already rated during training
    rated_talks = train_df[
        train_df["user_idx"] == user_idx
    ]["talk_idx"].to_numpy(dtype=int)

    scores = scores.copy()
    scores[rated_talks] = -np.inf

    # Select the top-ranked recommendations
    top_indices = np.argsort(scores)[::-1][:top_n]

    return top_indices


# ============================================================
# 10. CALCULATE EVALUATION METRICS
# ============================================================

def calculate_metrics(recommendations, relevant_items, k=K):

    if len(relevant_items) == 0:
        return None

    recommendations = recommendations[:k]

    hits = [
        1 if item in relevant_items else 0
        for item in recommendations
    ]

    # Precision@K
    precision = sum(hits) / k

    # Recall@K
    recall = sum(hits) / len(relevant_items)

    # Average Precision@K
    precision_sum = 0.0
    relevant_count = 0

    for rank, hit in enumerate(hits, start=1):

        if hit:
            relevant_count += 1
            precision_at_rank = relevant_count / rank
            precision_sum += precision_at_rank

    denominator = min(len(relevant_items), k)

    average_precision = (
        precision_sum / denominator
        if denominator > 0
        else 0.0
    )

    # NDCG@K using binary relevance
    dcg = sum(
        hit / np.log2(rank + 1)
        for rank, hit in enumerate(hits, start=1)
    )

    ideal_hits = min(len(relevant_items), k)

    idcg = sum(
        1 / np.log2(rank + 1)
        for rank in range(1, ideal_hits + 1)
    )

    ndcg = dcg / idcg if idcg > 0 else 0.0

    return {
        "Precision@10": precision,
        "Recall@10": recall,
        "MAP@10": average_precision,
        "NDCG@10": ndcg
    }


# ============================================================
# 11. EVALUATE ALL RECOMMENDATION MODELS
# ============================================================

print("\nEvaluating recommendation models...")

model_names = [
    "content",
    "collaborative",
    "hybrid"
]

results = []

for model_name in model_names:

    print(f"\nEvaluating {model_name} model...")

    user_metrics = []

    for user_idx, relevant_items in relevant_test_items.items():

        # Skip users without relevant test interactions
        if not relevant_items:
            continue

        recommendations = get_recommendations(
            user_idx,
            model_name,
            top_n=K
        )

        metrics_result = calculate_metrics(
            recommendations,
            relevant_items,
            k=K
        )

        if metrics_result is not None:
            user_metrics.append(metrics_result)

    if not user_metrics:
        print(f"No eligible users found for {model_name}.")
        continue

    metrics_df = pd.DataFrame(user_metrics)

    result = {
        "Model": model_name,
        "Users Evaluated": len(user_metrics),
        "Precision@10": metrics_df["Precision@10"].mean(),
        "Recall@10": metrics_df["Recall@10"].mean(),
        "MAP@10": metrics_df["MAP@10"].mean(),
        "NDCG@10": metrics_df["NDCG@10"].mean()
    }

    results.append(result)


# ============================================================
# 12. SAVE EVALUATION RESULTS
# ============================================================

results_df = pd.DataFrame(results)

if results_df.empty:
    raise ValueError(
        "No evaluation results were generated."
    )

results_df.to_csv(
    EVALUATION_DIR / "model_comparison.csv",
    index=False
)

print("\n====================================")
print("TED TALKS MODEL EVALUATION RESULTS")
print("====================================")

print(
    results_df.to_string(
        index=False,
        float_format=lambda value: f"{value:.6f}"
    )
)

print("\nCSV saved at:")
print(EVALUATION_DIR / "model_comparison.csv")


# ============================================================
# 13. DISPLAY BEST MODEL FOR EACH METRIC
# ============================================================

print("\n====================================")
print("FINAL MODEL SUMMARY")
print("====================================")

metrics = [
    "Precision@10",
    "Recall@10",
    "MAP@10",
    "NDCG@10"
]

for metric in metrics:

    best_index = results_df[metric].idxmax()

    best_model = results_df.loc[
        best_index, "Model"
    ]

    best_score = results_df.loc[
        best_index, metric
    ]

    print(
        f"Best model for {metric}: "
        f"{best_model} ({best_score:.6f})"
    )


# ============================================================
# 14. COMBINED MODEL COMPARISON GRAPH
# ============================================================

print("\nGenerating evaluation graphs...")

models = results_df["Model"].tolist()

x = np.arange(len(models))

bar_width = 0.18

fig, ax = plt.subplots(figsize=(12, 7))

for i, metric in enumerate(metrics):

    values = results_df[metric].astype(float).values

    bars = ax.bar(
        x + (i - 1.5) * bar_width,
        values,
        bar_width,
        label=metric
    )

    # Display values above bars
    for bar, value in zip(bars, values):

        if value > 0:

            ax.annotate(
                f"{value:.4f}",
                xy=(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height()
                ),
                xytext=(0, 5),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8,
                rotation=45
            )

ax.set_title(
    "TED Talks Recommendation Model Comparison",
    fontsize=16
)

ax.set_xlabel(
    "Recommendation Model",
    fontsize=12
)

ax.set_ylabel(
    "Evaluation Score",
    fontsize=12
)

ax.set_xticks(x)
ax.set_xticklabels(models)

maximum = results_df[metrics].astype(float).to_numpy().max()

ax.set_ylim(
    0,
    maximum * 1.35 if maximum > 0 else 1
)

ax.legend(title="Evaluation Metrics")

ax.grid(
    axis="y",
    linestyle="--",
    alpha=0.4
)

ax.set_axisbelow(True)

plt.tight_layout()

plt.savefig(
    EVALUATION_DIR / "model_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 15. INDIVIDUAL METRIC COMPARISON GRAPHS
# ============================================================

for metric in metrics:

    values = results_df[metric].astype(float).values

    fig, ax = plt.subplots(figsize=(9, 6))

    bars = ax.bar(
        models,
        values,
        width=0.55
    )

    # Display exact metric values above bars
    for bar, value in zip(bars, values):

        ax.annotate(
            f"{value:.6f}",
            xy=(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height()
            ),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=10
        )

    ax.set_title(
        f"{metric} Comparison",
        fontsize=15
    )

    ax.set_xlabel(
        "Recommendation Model",
        fontsize=12
    )

    ax.set_ylabel(
        "Evaluation Score",
        fontsize=12
    )

    # Automatically adjust the Y-axis for each metric
    maximum = values.max()

    ax.set_ylim(
        0,
        maximum * 1.30 if maximum > 0 else 1
    )

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.4
    )

    ax.set_axisbelow(True)

    plt.tight_layout()

    filename = (
        metric.lower()
        .replace("@", "_")
        + "_comparison.png"
    )

    plt.savefig(
        EVALUATION_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# ============================================================
# 16. COMPLETION MESSAGE
# ============================================================

print("\nAll evaluation graphs generated successfully!")

print("\n====================================")
print("EVALUATION COMPLETED SUCCESSFULLY")
print("====================================")

print("\nAll evaluation files saved in:")
print(EVALUATION_DIR)

print("\nGenerated files:")
print("- model_comparison.csv")
print("- model_comparison.png")
print("- precision_10_comparison.png")
print("- recall_10_comparison.png")
print("- map_10_comparison.png")
print("- ndcg_10_comparison.png")
