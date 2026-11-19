
from pathlib import Path

# Project root directory
ROOT = Path(__file__).resolve().parent.parent

# Required Milestone 2 files
required_files = [
    # Cleaned dataset and interaction data
    "data/processed/ted_talks_cleaned.csv",
    "data/processed/user_item_matrix.npz",
    "data/processed/user_talk_interactions.csv",

    # Mapping files
    "data/processed/user_index_mapping.csv",
    "data/processed/talk_index_mapping.csv",
    "data/processed/complete_talk_mapping.csv",

    # TF-IDF vectorizers
    "models/transcript_tfidf_vectorizer.pkl",
    "models/tag_tfidf_vectorizer.pkl",

    # Vectorized representations
    "data/processed/transcript_tfidf_matrix.npz",
    "data/processed/tag_tfidf_matrix.npz",

    # Content similarity
    "data/processed/ted_similarity_matrix.npz",

    # Train-test matrices
    "data/processed/train_matrix.npz",
    "data/processed/test_matrix.npz",

    # Collaborative filtering models
    "models/collaborative_svd_model.pkl",
    "models/user_factors.npy",
    "models/item_factors.npy",

    # Hybrid configuration
    "models/hybrid_config.pkl",

    # Training documentation
    "reports/Model_Training_Documentation.md",

    # Similarity visualization
    "reports/ted_similarity_heatmap.png",
]

print("=" * 65)
print("MILESTONE 2 - FILE VERIFICATION")
print("=" * 65)

completed = []
missing = []

for file in required_files:
    path = ROOT / file

    if path.exists() and path.is_file():
        completed.append(file)
        print(f"[OK]      {file}")
    else:
        missing.append(file)
        print(f"[MISSING] {file}")

print("\n" + "=" * 65)
print(f"Available files: {len(completed)}/{len(required_files)}")
print(f"Missing files: {len(missing)}")

if missing:
    print("\nFILES THAT NEED ATTENTION:")
    for file in missing:
        print("-", file)
else:
    print("\nAll checked Milestone 2 files are present!")

print("=" * 65)
