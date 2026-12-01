
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

from pathlib import Path


# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

EVALUATION_DIR = BASE_DIR / "data" / "evaluation"

TFIDF_FILE = EVALUATION_DIR / "model_comparison.csv"
SBERT_FILE = EVALUATION_DIR / "sbert_model_comparison.csv"

OUTPUT_CSV = EVALUATION_DIR / "final_model_comparison.csv"
OUTPUT_GRAPH = EVALUATION_DIR / "final_model_comparison.png"


# ==================================================
# 2. METRIC CONFIGURATION
# ==================================================

METRICS = [
    "precision_10",
    "recall_10",
    "map_10",
    "ndcg_10"
]

METRIC_LABELS = {
    "precision_10": "Precision@10",
    "recall_10": "Recall@10",
    "map_10": "MAP@10",
    "ndcg_10": "NDCG@10"
}


# ==================================================
# 3. STANDARDIZE CSV COLUMN NAMES
# ==================================================

def standardize_columns(df):

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace("@", "_", regex=False)
        .str.replace(" ", "_", regex=False)
    )

    return df


# ==================================================
# 4. LOAD EVALUATION RESULTS
# ==================================================

def load_results():

    if not TFIDF_FILE.exists():
        raise FileNotFoundError(
            f"TF-IDF results file not found: {TFIDF_FILE}"
        )

    if not SBERT_FILE.exists():
        raise FileNotFoundError(
            f"SBERT results file not found: {SBERT_FILE}"
        )

    tfidf = pd.read_csv(TFIDF_FILE)
    sbert = pd.read_csv(SBERT_FILE)

    # Standardize both CSV files.
    tfidf = standardize_columns(tfidf)
    sbert = standardize_columns(sbert)

    required_columns = [
        "model",
        "users_evaluated",
        "precision_10",
        "recall_10",
        "map_10",
        "ndcg_10"
    ]

    # Validate TF-IDF columns.
    for column in required_columns:

        if column not in tfidf.columns:
            raise ValueError(
                f"Column '{column}' missing from TF-IDF CSV."
            )

    # Validate SBERT columns.
    for column in required_columns:

        if column not in sbert.columns:
            raise ValueError(
                f"Column '{column}' missing from SBERT CSV."
            )

    print("\nEvaluation files loaded successfully.")

    print("\nTF-IDF columns:")
    print(tfidf.columns.tolist())

    print("\nSBERT columns:")
    print(sbert.columns.tolist())

    return tfidf, sbert


# ==================================================
# 5. EXTRACT INDIVIDUAL MODEL RESULTS
# ==================================================

def get_model_row(df, possible_names, model_label):

    matching_rows = df[
        df["model"].astype(str).str.strip().str.lower().isin(
            possible_names
        )
    ]

    if len(matching_rows) != 1:

        raise ValueError(
            f"Expected exactly one row for {model_label}, "
            f"but found {len(matching_rows)}."
        )

    return matching_rows.iloc[0]


# ==================================================
# 6. PREPARE FIVE-MODEL COMPARISON
# ==================================================

def prepare_comparison(tfidf, sbert):

    # TF-IDF models.
    tfidf_content = get_model_row(
        tfidf,
        {"content", "content-based", "tf-idf content-based"},
        "TF-IDF Content-Based"
    )

    tfidf_hybrid = get_model_row(
        tfidf,
        {"hybrid", "tf-idf hybrid"},
        "TF-IDF Hybrid"
    )

    tfidf_collaborative = get_model_row(
        tfidf,
        {"collaborative", "collaborative filtering"},
        "Collaborative Filtering"
    )

    # SBERT models.
    sbert_content = get_model_row(
        sbert,
        {"sbert content-based"},
        "SBERT Content-Based"
    )

    sbert_hybrid = get_model_row(
        sbert,
        {"sbert hybrid"},
        "SBERT Hybrid"
    )

    sbert_collaborative = get_model_row(
        sbert,
        {"collaborative filtering"},
        "SBERT Collaborative Filtering"
    )

    # Check that collaborative filtering results agree.
    print("\nChecking collaborative filtering consistency...")

    for metric in METRICS:

        tfidf_value = float(tfidf_collaborative[metric])
        sbert_value = float(sbert_collaborative[metric])

        if not np.isclose(
            tfidf_value,
            sbert_value,
            atol=1e-8
        ):

            raise ValueError(
                f"Collaborative filtering results differ for {metric}. "
                "Please verify that both evaluations used the same "
                "training data and settings."
            )

    print("Collaborative filtering results match.")

    # Combine the five unique models.
    selected_models = [
        ("TF-IDF Content-Based", tfidf_content),
        ("SBERT Content-Based", sbert_content),
        ("Collaborative Filtering", tfidf_collaborative),
        ("TF-IDF Hybrid", tfidf_hybrid),
        ("SBERT Hybrid", sbert_hybrid)
    ]

    rows = []

    for model_name, result in selected_models:

        row = {
            "model": model_name,
            "users_evaluated": int(result["users_evaluated"])
        }

        for metric in METRICS:
            row[metric] = float(result[metric])

        rows.append(row)

    comparison = pd.DataFrame(rows)

    return comparison


# ==================================================
# 7. DISPLAY FINAL COMPARISON TABLE
# ==================================================

def display_comparison(comparison):

    print("\n" + "=" * 75)
    print("FINAL FIVE-MODEL COMPARISON")
    print("=" * 75)

    print(
        comparison.to_string(
            index=False,
            float_format=lambda value: f"{value:.6f}"
        )
    )


# ==================================================
# 8. FIND BEST MODEL FOR EACH METRIC
# ==================================================

def display_best_models(comparison):

    print("\n" + "=" * 75)
    print("BEST MODEL FOR EACH EVALUATION METRIC")
    print("=" * 75)

    for metric in METRICS:

        best_index = comparison[metric].idxmax()

        best_model = comparison.loc[
            best_index, "model"
        ]

        best_score = comparison.loc[
            best_index, metric
        ]

        print(
            f"{METRIC_LABELS[metric]}: "
            f"{best_model} ({best_score:.6f})"
        )


# ==================================================
# 9. GENERATE FINAL COMPARISON GRAPH
# ==================================================

def create_comparison_graph(comparison):

    fig, axes = plt.subplots(
        2,
        2,
        figsize=(16, 11)
    )

    for ax, metric in zip(
        axes.flatten(),
        METRICS
    ):

        bars = ax.bar(
            comparison["model"],
            comparison[metric]
        )

        ax.set_title(
            METRIC_LABELS[metric],
            fontsize=13
        )

        ax.set_ylabel("Evaluation Score")

        ax.tick_params(
            axis="x",
            rotation=20,
            labelsize=9
        )

        maximum = comparison[metric].max()

        ax.set_ylim(
            0,
            max(maximum * 1.25, 0.01)
        )

        ax.grid(
            axis="y",
            alpha=0.3
        )

        # Display exact values above bars.
        for bar in bars:

            height = bar.get_height()

            ax.annotate(
                f"{height:.5f}",
                xy=(
                    bar.get_x() + bar.get_width() / 2,
                    height
                ),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8
            )

    fig.suptitle(
        "Final Comparison of TED Talks Recommendation Models",
        fontsize=16,
        fontweight="bold"
    )

    plt.tight_layout(
        rect=[0, 0, 1, 0.96]
    )

    plt.savefig(
        OUTPUT_GRAPH,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

    print("\nFinal comparison graph saved successfully:")
    print(OUTPUT_GRAPH)


# ==================================================
# 10. MAIN EXECUTION
# ==================================================

def main():

    EVALUATION_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\nLoading TF-IDF and SBERT evaluation results...")

    tfidf, sbert = load_results()

    print("\nPreparing five-model comparison...")

    comparison = prepare_comparison(
        tfidf,
        sbert
    )

    # Save the final comparison CSV.
    comparison.to_csv(
        OUTPUT_CSV,
        index=False
    )

    display_comparison(comparison)

    print("\nFinal comparison CSV saved successfully:")
    print(OUTPUT_CSV)

    # Display the best model for each metric.
    display_best_models(comparison)

    # Generate the final graph.
    create_comparison_graph(comparison)

    print("\n" + "=" * 75)
    print("FINAL MODEL COMPARISON COMPLETED SUCCESSFULLY")
    print("=" * 75)


if __name__ == "__main__":
    main()
