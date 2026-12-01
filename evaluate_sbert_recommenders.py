
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path
from scipy.sparse import csr_matrix, save_npz
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize


# --------------------------------------------------
# 1. Project paths and configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MILESTONE_DIR = DATA_DIR / "milestone2"
EVALUATION_DIR = DATA_DIR / "evaluation"

METADATA_FILE = MILESTONE_DIR / "talks_metadata.csv"
EMBEDDINGS_FILE = MILESTONE_DIR / "sbert_embeddings.npy"

TRAIN_FILE = DATA_DIR / "train_interactions.csv"
TEST_FILE = DATA_DIR / "test_interactions.csv"

OUTPUT_FILE = EVALUATION_DIR / "sbert_model_comparison.csv"
PLOT_FILE = EVALUATION_DIR / "sbert_model_comparison.png"

TOP_K = 10
RELEVANCE_THRESHOLD = 4
SVD_COMPONENTS = 20

CONTENT_WEIGHT = 0.40
COLLAB_WEIGHT = 0.60


# --------------------------------------------------
# 2. Load data
# --------------------------------------------------

def load_data():

    metadata = pd.read_csv(METADATA_FILE)
    train = pd.read_csv(TRAIN_FILE)
    test = pd.read_csv(TEST_FILE)

    embeddings = np.load(EMBEDDINGS_FILE)

    required_columns = {"talk_id", "title"}
    interaction_columns = {"user_id", "talk_id", "rating"}

    if not required_columns.issubset(metadata.columns):
        raise ValueError("Metadata must contain talk_id and title.")

    if not interaction_columns.issubset(train.columns):
        raise ValueError("Training data is missing required columns.")

    if not interaction_columns.issubset(test.columns):
        raise ValueError("Testing data is missing required columns.")

    if len(metadata) != embeddings.shape[0]:
        raise ValueError(
            "Embedding count does not match metadata rows."
        )

    if metadata["talk_id"].duplicated().any():
        raise ValueError("Duplicate talk_id values found in metadata.")

    if train.duplicated(["user_id", "talk_id"]).any():
        raise ValueError("Duplicate user-talk pairs in training data.")

    if test.duplicated(["user_id", "talk_id"]).any():
        raise ValueError("Duplicate user-talk pairs in testing data.")

    train_pairs = set(zip(train["user_id"], train["talk_id"]))
    test_pairs = set(zip(test["user_id"], test["talk_id"]))

    if train_pairs.intersection(test_pairs):
        raise ValueError("Training and testing data overlap.")

    if not train["talk_id"].isin(metadata["talk_id"]).all():
        raise ValueError("Unknown talk_id found in training data.")

    if not test["talk_id"].isin(metadata["talk_id"]).all():
        raise ValueError("Unknown talk_id found in testing data.")

    print("Data loaded successfully.")
    print("TED Talks:", len(metadata))
    print("Training interactions:", len(train))
    print("Testing interactions:", len(test))
    print("SBERT embedding shape:", embeddings.shape)

    return metadata, train, test, embeddings


# --------------------------------------------------
# 3. Prepare mappings and user-item matrix
# --------------------------------------------------

def prepare_data(metadata, train, test):

    users = sorted(
        set(train["user_id"]).union(set(test["user_id"]))
    )

    talk_ids = metadata["talk_id"].tolist()

    user_to_index = {
        user_id: index
        for index, user_id in enumerate(users)
    }

    talk_to_index = {
        talk_id: index
        for index, talk_id in enumerate(talk_ids)
    }

    rows = train["user_id"].map(user_to_index).to_numpy()
    cols = train["talk_id"].map(talk_to_index).to_numpy()
    ratings = train["rating"].to_numpy(dtype=float)

    user_item_matrix = csr_matrix(
        (ratings, (rows, cols)),
        shape=(len(users), len(talk_ids))
    )

    return users, user_to_index, talk_to_index, user_item_matrix


# --------------------------------------------------
# 4. Generate SBERT content-based scores
# --------------------------------------------------

def get_sbert_content_scores(
    user_id,
    train,
    embeddings,
    user_to_index,
    talk_to_index
):

    user_train = train[train["user_id"] == user_id]

    liked_talks = user_train[
        user_train["rating"] >= RELEVANCE_THRESHOLD
    ]["talk_id"].tolist()

    if not liked_talks:
        return np.zeros(embeddings.shape[0])

    liked_indices = [
        talk_to_index[talk_id]
        for talk_id in liked_talks
    ]

    # Average the embeddings of positively rated talks.
    user_profile = embeddings[liked_indices].mean(axis=0)

    # Compare the user profile with every TED Talk.
    scores = cosine_similarity(
        user_profile.reshape(1, -1),
        embeddings
    ).flatten()

    return scores


# --------------------------------------------------
# 5. Collaborative filtering using SVD
# --------------------------------------------------

def train_collaborative_model(user_item_matrix):

    max_components = min(user_item_matrix.shape) - 1

    if max_components < 1:
        raise ValueError("Not enough data to train SVD.")

    components = min(SVD_COMPONENTS, max_components)

    svd = TruncatedSVD(
        n_components=components,
        random_state=42
    )

    user_factors = svd.fit_transform(user_item_matrix)

    item_factors = svd.components_

    predicted_ratings = user_factors @ item_factors

    print("SVD components:", components)
    print(
        "Explained variance ratio:",
        round(svd.explained_variance_ratio_.sum(), 4)
    )

    return predicted_ratings


# --------------------------------------------------
# 6. Normalize recommendation scores
# --------------------------------------------------

def normalize_scores(scores):

    minimum = np.min(scores)
    maximum = np.max(scores)

    if maximum == minimum:
        return np.zeros_like(scores, dtype=float)

    return (scores - minimum) / (maximum - minimum)


# --------------------------------------------------
# 7. Recommendation metrics
# --------------------------------------------------

def precision_at_k(recommended, relevant, k):

    hits = sum(
        1 for talk in recommended[:k]
        if talk in relevant
    )

    return hits / k


def recall_at_k(recommended, relevant, k):

    if not relevant:
        return 0.0

    hits = sum(
        1 for talk in recommended[:k]
        if talk in relevant
    )

    return hits / len(relevant)


def average_precision_at_k(recommended, relevant, k):

    if not relevant:
        return 0.0

    hits = 0
    precision_sum = 0.0

    for rank, talk in enumerate(recommended[:k], start=1):

        if talk in relevant:
            hits += 1
            precision_sum += hits / rank

    denominator = min(len(relevant), k)

    return precision_sum / denominator if denominator else 0.0


def ndcg_at_k(recommended, relevant, k):

    dcg = 0.0

    for rank, talk in enumerate(recommended[:k], start=1):

        if talk in relevant:
            dcg += 1 / np.log2(rank + 1)

    ideal_hits = min(len(relevant), k)

    idcg = sum(
        1 / np.log2(rank + 1)
        for rank in range(1, ideal_hits + 1)
    )

    return dcg / idcg if idcg > 0 else 0.0


# --------------------------------------------------
# 8. Evaluate all SBERT models
# --------------------------------------------------

def evaluate_models(
    metadata,
    train,
    test,
    embeddings,
    users,
    user_to_index,
    talk_to_index,
    collaborative_scores
):

    results = []

    for user_id in users:

        user_test = test[test["user_id"] == user_id]

        relevant_talks = set(
            user_test[
                user_test["rating"] >= RELEVANCE_THRESHOLD
            ]["talk_id"]
        )

        # Skip users without relevant test interactions.
        if not relevant_talks:
            continue

        user_index = user_to_index[user_id]

        seen_talks = set(
            train[
                train["user_id"] == user_id
            ]["talk_id"]
        )

        sbert_scores = get_sbert_content_scores(
            user_id,
            train,
            embeddings,
            user_to_index,
            talk_to_index
        )

        collab_scores = collaborative_scores[user_index]

        # Normalize scores before combining them.
        normalized_sbert = normalize_scores(sbert_scores)
        normalized_collab = normalize_scores(collab_scores)

        hybrid_scores = (
            CONTENT_WEIGHT * normalized_sbert
            + COLLAB_WEIGHT * normalized_collab
        )

        model_scores = {
            "SBERT Content-Based": sbert_scores,
            "Collaborative Filtering": collab_scores,
            "SBERT Hybrid": hybrid_scores
        }

        for model_name, scores in model_scores.items():

            # Exclude talks already present in training data.
            candidate_indices = [
                index
                for index, talk_id in enumerate(metadata["talk_id"])
                if talk_id not in seen_talks
            ]

            ranked_indices = sorted(
                candidate_indices,
                key=lambda index: scores[index],
                reverse=True
            )

            recommended_talks = [
                metadata.iloc[index]["talk_id"]
                for index in ranked_indices[:TOP_K]
            ]

            results.append({
                "model": model_name,
                "user_id": user_id,
                "precision": precision_at_k(
                    recommended_talks, relevant_talks, TOP_K
                ),
                "recall": recall_at_k(
                    recommended_talks, relevant_talks, TOP_K
                ),
                "map": average_precision_at_k(
                    recommended_talks, relevant_talks, TOP_K
                ),
                "ndcg": ndcg_at_k(
                    recommended_talks, relevant_talks, TOP_K
                )
            })

    results_df = pd.DataFrame(results)

    if results_df.empty:
        raise ValueError("No users with relevant test interactions.")

    summary = (
        results_df.groupby("model")
        .agg(
            users_evaluated=("user_id", "nunique"),
            precision_10=("precision", "mean"),
            recall_10=("recall", "mean"),
            map_10=("map", "mean"),
            ndcg_10=("ndcg", "mean")
        )
        .reset_index()
    )

    return summary


# --------------------------------------------------
# 9. Visualize SBERT evaluation
# --------------------------------------------------

def create_visualization(summary):

    metrics = [
        "precision_10",
        "recall_10",
        "map_10",
        "ndcg_10"
    ]

    labels = [
        "Precision@10",
        "Recall@10",
        "MAP@10",
        "NDCG@10"
    ]

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))

    for ax, metric, label in zip(
        axes.flatten(), metrics, labels
    ):

        bars = ax.bar(
            summary["model"],
            summary[metric]
        )

        ax.set_title(label)
        ax.set_ylabel("Score")
        ax.tick_params(axis="x", rotation=15)
        ax.set_ylim(0, max(summary[metric].max() * 1.25, 0.01))
        ax.grid(axis="y", alpha=0.3)

        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"{height:.4f}",
                ha="center",
                va="bottom"
            )

    plt.tight_layout()
    plt.savefig(PLOT_FILE, dpi=300)
    plt.show()

    print("SBERT comparison graph saved:", PLOT_FILE)


# --------------------------------------------------
# 10. Main execution
# --------------------------------------------------

def main():

    EVALUATION_DIR.mkdir(parents=True, exist_ok=True)

    metadata, train, test, embeddings = load_data()

    # Normalize SBERT vectors for cosine similarity.
    embeddings = normalize(embeddings)

    (
        users,
        user_to_index,
        talk_to_index,
        user_item_matrix
    ) = prepare_data(metadata, train, test)

    print("User-item matrix shape:", user_item_matrix.shape)

    collaborative_scores = train_collaborative_model(
        user_item_matrix
    )

    summary = evaluate_models(
        metadata,
        train,
        test,
        embeddings,
        users,
        user_to_index,
        talk_to_index,
        collaborative_scores
    )

    summary.to_csv(OUTPUT_FILE, index=False)

    print("\nSBERT MODEL COMPARISON")
    print(summary.to_string(index=False))

    print("\nSaved comparison table:", OUTPUT_FILE)

    create_visualization(summary)


if __name__ == "__main__":
    main()
