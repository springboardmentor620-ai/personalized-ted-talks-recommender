import numpy as np
import pandas as pd
import joblib
import re

from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. LOAD TRAINED HYBRID V2 MODEL
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR.parent / "hybrid_v2_model.pkl"

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Model file not found: {MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)

data = model["data"]
# Load original dataset to recover TED URLs
CSV_PATH = BASE_DIR.parent / "ted_main_v2.csv"

original_data = pd.read_csv(CSV_PATH)

# Create title + speaker based URL mapping
link_lookup = (
    original_data
    .drop_duplicates(subset=["title", "speaker_name"])
    .set_index(["title", "speaker_name"])["Link"]
)

# Restore Link column without changing model row order
data["Link"] = [
    link_lookup.get((row["title"], row["speaker_name"]), None)
    for _, row in data.iterrows()
]

print("TED Links restored:", data["Link"].notna().sum())

weighted_tfidf = model["weighted_tfidf"]
weighted_tfidf_matrix = model["weighted_tfidf_matrix"]

word2vec_model = model["word2vec_model"]
word2vec_embeddings = model["word2vec_embeddings"]

bert_embeddings = model["bert_embeddings"]

weights = model["weights"]

# Load BERT encoder
bert_model = SentenceTransformer(
    model["bert_model_name"]
)

print("TED Talk Hybrid V2 model loaded successfully!")


# ==========================================
# 2. TEXT PREPROCESSING
# ==========================================

def preprocess_text(text):

    text = str(text).lower()

    text = re.sub(r"[^a-zA-Z\s]", " ", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text


# ==========================================
# 3. WORD2VEC QUERY EMBEDDING
# ==========================================

def get_query_word2vec(query):

    tokens = query.split()

    vectors = [
        word2vec_model.wv[word]
        for word in tokens
        if word in word2vec_model.wv
    ]

    if not vectors:
        return np.zeros(word2vec_model.vector_size)

    return np.mean(vectors, axis=0)


# ==========================================
# 4. SCORE NORMALIZATION
# ==========================================

def normalize_scores(scores):

    min_score = np.min(scores)
    max_score = np.max(scores)

    if max_score == min_score:
        return np.zeros_like(scores)

    return (
        (scores - min_score)
        / (max_score - min_score)
    )


# ==========================================
# 5. HYBRID V2 SEARCH FUNCTION
# ==========================================

def search_talks(query: str, n: int = 5):

    if not isinstance(query, str) or not query.strip():
        return pd.DataFrame()

    if n <= 0:
        return pd.DataFrame()

    # Preprocess search query
    clean_query = preprocess_text(query)

    if not clean_query:
        return pd.DataFrame()

    # --------------------------------------
    # Weighted TF-IDF similarity
    # --------------------------------------

    query_tfidf = weighted_tfidf.transform(
        [clean_query]
    )

    tfidf_scores = cosine_similarity(
        query_tfidf,
        weighted_tfidf_matrix
    ).flatten()

    # --------------------------------------
    # Word2Vec similarity
    # --------------------------------------

    query_w2v = get_query_word2vec(
        clean_query
    )

    w2v_scores = cosine_similarity(
        [query_w2v],
        word2vec_embeddings
    ).flatten()

    # --------------------------------------
    # BERT semantic similarity
    # --------------------------------------

    query_bert = bert_model.encode(
        [clean_query],
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    bert_scores = cosine_similarity(
        query_bert,
        bert_embeddings
    ).flatten()

    # --------------------------------------
    # Normalize individual scores
    # --------------------------------------

    tfidf_scores = normalize_scores(tfidf_scores)

    w2v_scores = normalize_scores(w2v_scores)

    bert_scores = normalize_scores(bert_scores)

    # --------------------------------------
    # Hybrid V2 weighted scoring
    # --------------------------------------

    hybrid_scores = (
        weights["weighted_tfidf"] * tfidf_scores
        + weights["word2vec"] * w2v_scores
        + weights["bert"] * bert_scores
    )

    # --------------------------------------
    # Sort recommendations
    # --------------------------------------

    similar_indices = np.argsort(
        hybrid_scores
    )[::-1][:n]

    # Get recommended TED Talks
    recommendations = data.iloc[
        similar_indices
    ].copy()

    # Add relevance score
    recommendations["similarity_score"] = [
        float(hybrid_scores[i])
        for i in similar_indices
    ]

    return recommendations.reset_index(drop=True)


# ==========================================
# 6. TEST SEARCH FUNCTION
# ==========================================

if __name__ == "__main__":

    test_query = "How can artificial intelligence help healthcare?"

    print("\nSearch Query:")
    print(test_query)

    results = search_talks(
        test_query,
        n=5
    )

    print("\nRecommended TED Talks:")

    if not results.empty:

        print(
            results[
                ["title", "similarity_score"]
            ].to_string(index=False)
        )

    else:

        print("No recommendations found.")