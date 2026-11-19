
import joblib
import numpy as np
from scipy.sparse import load_npz

print("=" * 60)
print("MILESTONE 2 - MODEL VALIDATION")
print("=" * 60)

# Load TF-IDF vectorizers
transcript_vectorizer = joblib.load(
    "models/transcript_tfidf_vectorizer.pkl"
)

tag_vectorizer = joblib.load(
    "models/tag_tfidf_vectorizer.pkl"
)

print("Transcript vocabulary:", len(transcript_vectorizer.vocabulary_))
print("Tag vocabulary:", len(tag_vectorizer.vocabulary_))

# Load feature matrices
transcript_matrix = load_npz(
    "data/processed/transcript_tfidf_matrix.npz"
)

tag_matrix = load_npz(
    "data/processed/tag_tfidf_matrix.npz"
)

similarity_matrix = load_npz(
    "data/processed/ted_similarity_matrix.npz"
)

print("\nTranscript matrix:", transcript_matrix.shape)
print("Tag matrix:", tag_matrix.shape)
print("Similarity matrix:", similarity_matrix.shape)

# Load interaction matrices
user_matrix = load_npz(
    "data/processed/user_item_matrix.npz"
)

train_matrix = load_npz(
    "data/processed/train_matrix.npz"
)

test_matrix = load_npz(
    "data/processed/test_matrix.npz"
)

print("\nUser-item matrix:", user_matrix.shape)
print("Training matrix:", train_matrix.shape)
print("Testing matrix:", test_matrix.shape)

# Load collaborative model
svd_model = joblib.load(
    "models/collaborative_svd_model.pkl"
)

user_factors = np.load("models/user_factors.npy")
item_factors = np.load("models/item_factors.npy")

print("\nSVD Components:", svd_model.n_components)
print("User factors:", user_factors.shape)
print("Item factors:", item_factors.shape)

# Load hybrid configuration
hybrid_config = joblib.load("models/hybrid_config.pkl")

print("\nHybrid configuration:", hybrid_config)

# Validation checks
assert transcript_matrix.shape[0] == 1203
assert tag_matrix.shape[0] == 1203
assert similarity_matrix.shape == (1203, 1203)

assert user_matrix.shape == (12605, 1203)
assert train_matrix.shape == user_matrix.shape
assert test_matrix.shape == user_matrix.shape

assert user_factors.shape == (12605, 50)
assert item_factors.shape == (1203, 50)

assert train_matrix.nnz + test_matrix.nnz == user_matrix.nnz

print("\n" + "=" * 60)
print("ALL MODEL VALIDATION CHECKS PASSED!")
print("=" * 60)
