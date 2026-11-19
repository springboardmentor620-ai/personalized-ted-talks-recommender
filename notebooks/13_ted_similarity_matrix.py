
import pandas as pd
import numpy as np
import os

from scipy.sparse import load_npz, hstack, save_npz
from sklearn.metrics.pairwise import cosine_similarity

# 1. Load TED Talk details
df = pd.read_csv("data/processed/ted_talks_cleaned.csv")

# 2. Load saved TF-IDF matrices
transcript_matrix = load_npz(
    "data/processed/transcript_tfidf_matrix.npz"
)

tag_matrix = load_npz(
    "data/processed/tag_tfidf_matrix.npz"
)

# 3. Combine transcript and tag features
combined_matrix = hstack(
    [transcript_matrix, tag_matrix],
    format="csr"
)

print("Combined Feature Matrix:", combined_matrix.shape)

# 4. Calculate cosine similarity
similarity_matrix = cosine_similarity(
    combined_matrix,
    dense_output=False
)

# 5. Save similarity matrix
save_npz(
    "data/processed/ted_similarity_matrix.npz",
    similarity_matrix
)

print("Similarity Matrix Shape:", similarity_matrix.shape)
print("Similarity Matrix Saved Successfully!")

# 6. Test recommendations using one TED Talk
talk_index = 0

similarity_scores = similarity_matrix[talk_index].toarray().flatten()

# Sort talks by similarity (highest first)
similar_talk_indices = np.argsort(similarity_scores)[::-1]

print("\nSelected TED Talk:")
print(df.iloc[talk_index]["title"])

print("\nTop 5 Similar TED Talks:")

count = 0

for index in similar_talk_indices:
    if index == talk_index:
        continue

    print(
        df.iloc[index]["title"],
        "-> Similarity:",
        round(similarity_scores[index], 3)
    )

    count += 1

    if count == 5:
        break
