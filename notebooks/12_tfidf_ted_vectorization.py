
import pandas as pd
import os
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import save_npz

# 1. Load the cleaned TED Talks dataset
file_path = "data/processed/ted_talks_cleaned.csv"

df = pd.read_csv(file_path)

print("Dataset Shape:", df.shape)

# 2. Handle any missing text values
df["clean_transcript"] = df["clean_transcript"].fillna("")
df["clean_tags"] = df["clean_tags"].fillna("")

# 3. Create TF-IDF vectorizer for transcripts
transcript_vectorizer = TfidfVectorizer(
    max_features=10000,
    stop_words="english",
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95
)

# Convert transcripts into numerical vectors
transcript_matrix = transcript_vectorizer.fit_transform(
    df["clean_transcript"]
)

# 4. Create TF-IDF vectorizer for tags
tag_vectorizer = TfidfVectorizer(
    max_features=3000,
    stop_words="english",
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95
)

# Convert tags into numerical vectors
tag_matrix = tag_vectorizer.fit_transform(
    df["clean_tags"]
)

# 5. Create folders for saving models and matrices
os.makedirs("models", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# 6. Save vectorizers
joblib.dump(
    transcript_vectorizer,
    "models/transcript_tfidf_vectorizer.pkl"
)

joblib.dump(
    tag_vectorizer,
    "models/tag_tfidf_vectorizer.pkl"
)

# 7. Save numerical matrices
save_npz(
    "data/processed/transcript_tfidf_matrix.npz",
    transcript_matrix
)

save_npz(
    "data/processed/tag_tfidf_matrix.npz",
    tag_matrix
)

# 8. Display results
print("\nTRANSCRIPT TF-IDF")
print("Matrix Shape:", transcript_matrix.shape)
print("Vocabulary Size:", len(transcript_vectorizer.vocabulary_))

print("\nTAG TF-IDF")
print("Matrix Shape:", tag_matrix.shape)
print("Vocabulary Size:", len(tag_vectorizer.vocabulary_))

print("\nSaved Files Successfully!")
