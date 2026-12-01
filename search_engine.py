"""
search_engine.py - topic search for TED Discover

search_talks(model, "climate change") returns the most relevant talks.

- Uses the saved SBERT embeddings (model["content_matrix"]) and encodes
  the search text with the same all-MiniLM-L6-v2 model (semantic search).
- If sentence-transformers is not installed, falls back to TF-IDF keyword
  matching so the search bar still works.
- Talks whose title/topics contain the search words get a small boost.
"""

import re

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize


@st.cache_resource(show_spinner="Loading SBERT search model...")
def load_sbert_encoder():
    """Same SBERT model used in Milestone 2. Returns None if not installed."""
    try:
        from sentence_transformers import SentenceTransformer
        return SentenceTransformer("all-MiniLM-L6-v2")
    except Exception:
        return None


def _text_column(df, name):
    return df[name].fillna("").astype(str) if name in df.columns else ""


@st.cache_resource(show_spinner="Preparing search index...")
def _build_tfidf_index(_meta):
    text = (
        _text_column(_meta, "title") + " "
        + _text_column(_meta, "topics") + " "
        + _text_column(_meta, "description")
    )
    vectorizer = TfidfVectorizer(
        stop_words="english", max_features=20000, ngram_range=(1, 2)
    )
    matrix = vectorizer.fit_transform(text)
    return vectorizer, matrix


def search_talks(model, query, top_n=10):
    """
    Returns (results_dataframe, method_name).
    results has the metadata columns plus 'rank'.
    """
    metadata = model["metadata"].reset_index(drop=True)
    query = (query or "").strip()

    if not query:
        return metadata.head(0).copy(), "none"

    encoder = load_sbert_encoder()

    if encoder is not None:
        query_vec = normalize(encoder.encode([query]))
        scores = (model["content_matrix"] @ query_vec.T).ravel()
        method = "SBERT semantic search"
    else:
        vectorizer, matrix = _build_tfidf_index(metadata)
        scores = cosine_similarity(vectorizer.transform([query]), matrix).ravel()
        method = "keyword search"

    # Small boost when the words appear in the title or topics
    haystack = (
        _text_column(metadata, "title") + " " + _text_column(metadata, "topics")
    ).str.lower()
    hits = haystack.str.contains(query.lower(), regex=False).to_numpy()
    scores = scores + 0.25 * hits

    top = np.argsort(scores)[::-1][:top_n]

    results = metadata.iloc[top].copy()
    results["rank"] = range(1, len(results) + 1)

    return results.reset_index(drop=True), method


# ============================================================
# TOPIC / TAG HELPERS
# ============================================================

def _topic_set(value):
    """'a, b, c' or "['a', 'b']" -> {'a', 'b', 'c'} (lowercase)."""
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return set()
    text = re.sub(r"[\[\]'\"]", "", str(value))
    return {t.strip().lower() for t in text.split(",") if t.strip()}


def get_all_tags(metadata, limit=400):
    """Most common tags first, for the tag selector."""
    if "topics" not in metadata.columns:
        return []

    tags = (
        metadata["topics"]
        .dropna()
        .astype(str)
        .str.replace(r"[\[\]'\"]", "", regex=True)
        .str.split(",")
        .explode()
        .str.strip()
    )
    tags = tags[tags.ne("")]
    return tags.value_counts().head(limit).index.tolist()


# ============================================================
# RECOMMEND FROM LIKED TALKS  ("because you liked X")
# ============================================================

def recommend_similar(model, liked_pos, top_n=10):
    """
    liked_pos: list of row positions in model["metadata"].
    Profile = average SBERT embedding of the liked talks.
    Adds 'similarity', 'because' (most similar liked talk) and
    'shared_topics' columns.
    """
    metadata = model["metadata"].reset_index(drop=True)
    content_matrix = model["content_matrix"]
    liked_pos = list(liked_pos)

    query = normalize(content_matrix[liked_pos].mean(axis=0, keepdims=True))
    scores = (content_matrix @ query.T).ravel()
    scores[liked_pos] = -1                      # never recommend liked talks

    top = np.argsort(scores)[::-1][:top_n]

    results = metadata.iloc[top].copy()
    results["rank"] = range(1, len(results) + 1)
    results["similarity"] = scores[top]

    sims = content_matrix[top] @ content_matrix[liked_pos].T
    best = sims.argmax(axis=1)

    because, shared = [], []
    for talk_index, b in zip(top, best):
        liked_index = liked_pos[b]
        because.append(metadata.loc[liked_index, "title"])

        if "topics" in metadata.columns:
            common = _topic_set(metadata.loc[talk_index, "topics"]) & _topic_set(
                metadata.loc[liked_index, "topics"]
            )
            shared.append(", ".join(sorted(common)))
        else:
            shared.append("")

    results["because"] = because
    results["shared_topics"] = shared

    return results.reset_index(drop=True)


# ============================================================
# RECOMMEND FROM SELECTED TAGS
# ============================================================

def recommend_by_tags(model, tags, top_n=10):
    """
    Score = share of the selected tags found in the talk's topics
            + 0.5 * semantic similarity to the tags (SBERT, or TF-IDF fallback).
    Adds 'similarity' and 'matched_tags' columns.
    """
    metadata = model["metadata"].reset_index(drop=True)
    content_matrix = model["content_matrix"]

    display = {t.lower(): t for t in tags}
    wanted = set(display)

    if "topics" in metadata.columns:
        topic_sets = [_topic_set(v) for v in metadata["topics"]]
    else:
        topic_sets = [set() for _ in range(len(metadata))]

    overlap = np.array([len(wanted & s) / len(wanted) for s in topic_sets])

    query_text = ", ".join(tags)
    encoder = load_sbert_encoder()

    if encoder is not None:
        query_vec = normalize(encoder.encode([query_text]))
        semantic = (content_matrix @ query_vec.T).ravel()
    else:
        vectorizer, matrix = _build_tfidf_index(metadata)
        semantic = cosine_similarity(vectorizer.transform([query_text]), matrix).ravel()

    scores = overlap + 0.5 * semantic

    top = np.argsort(scores)[::-1][:top_n]

    results = metadata.iloc[top].copy()
    results["rank"] = range(1, len(results) + 1)
    results["similarity"] = scores[top]
    results["matched_tags"] = [
        ", ".join(display[t] for t in sorted(wanted & topic_sets[i])) for i in top
    ]

    return results.reset_index(drop=True)
