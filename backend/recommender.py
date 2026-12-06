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

# ==========================================
# RESTORE ORIGINAL TED TALK METADATA
# ==========================================

CATEGORIZED_CSV_PATH = BASE_DIR.parent / "ted_talks_categorized.csv"

categorized_data = pd.read_csv(CATEGORIZED_CSV_PATH)

# Remove duplicate title-speaker combinations
categorized_data = categorized_data.drop_duplicates(
    subset=["title", "speaker_name"]
)

# Create metadata lookup
metadata_lookup = categorized_data.set_index(
    ["title", "speaker_name"]
)

# Metadata columns to restore
metadata_columns = [
    "about_talk",
    "categories",
    "classification_score",
    "duration",
    "posted_date"
]

# Check matching records
metadata_keys = list(
    zip(data["title"], data["speaker_name"])
)

missing_keys = [
    key for key in metadata_keys
    if key not in metadata_lookup.index
]

if missing_keys:
    raise ValueError(
        f"Could not restore metadata for {len(missing_keys)} TED Talks."
    )

# Restore metadata without changing model row order
for column in metadata_columns + [c for c in ("thumbnail", "thumbnail_url", "image", "image_url") if c in metadata_lookup.columns]:

    data[column] = [
        metadata_lookup.loc[key, column]
        for key in metadata_keys
    ]

print("TED Metadata restored:", len(data))
print("Categories available:", data["categories"].notna().sum())
print("Descriptions available:", data["about_talk"].notna().sum())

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

def search_talks(query: str, n: int = 5, mode: str = "hybrid"):

    if mode not in {"hybrid", "tfidf", "word2vec", "bert"}:
        raise ValueError("Unknown ranking mode")

    if not isinstance(query, str) or not query.strip():
        return pd.DataFrame()

    if n <= 0:
        return pd.DataFrame()

    # Preprocess search query
    clean_query = preprocess_text(query)

    if not clean_query:
        return pd.DataFrame()

    scores = {}
    if mode in {"tfidf", "hybrid"}:
        query_tfidf = weighted_tfidf.transform([clean_query])
        scores["tfidf"] = normalize_scores(cosine_similarity(query_tfidf, weighted_tfidf_matrix).flatten())
    if mode in {"word2vec", "hybrid"}:
        query_w2v = get_query_word2vec(clean_query)
        scores["word2vec"] = normalize_scores(cosine_similarity([query_w2v], word2vec_embeddings).flatten())
    if mode in {"bert", "hybrid"}:
        query_bert = bert_model.encode([clean_query], normalize_embeddings=True, convert_to_numpy=True)
        scores["bert"] = normalize_scores(cosine_similarity(query_bert, bert_embeddings).flatten())
    if mode == "hybrid":
        hybrid_scores = weights["weighted_tfidf"] * scores["tfidf"] + weights["word2vec"] * scores["word2vec"] + weights["bert"] * scores["bert"]
    else:
        hybrid_scores = scores[mode]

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