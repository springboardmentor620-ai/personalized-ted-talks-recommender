import pandas as pd
import joblib
from pathlib import Path
from scipy.sparse import load_npz
from sklearn.metrics.pairwise import cosine_similarity

# File paths
folder = Path("data/milestone2")

metadata_path = folder / "talks_metadata.csv"
matrix_path = folder / "tfidf_matrix.npz"
vectorizer_path = folder / "tfidf_vectorizer.joblib"

# Load saved files
df = pd.read_csv(metadata_path, low_memory=False)
tfidf_matrix = load_npz(matrix_path)
vectorizer = joblib.load(vectorizer_path)

print("Recommendation engine loaded successfully!")
print("Number of TED Talks:", len(df))

# Find recommendations for a given talk title
def recommend_talks(talk_title, top_n=5):
    matches = df.index[
        df["title"].fillna("").str.contains(
            talk_title, case=False, regex=False
        )
    ].tolist()

    if not matches:
        print("\nNo matching talk found.")
        print("Try another title or a shorter keyword.")
        return

    talk_index = matches[0]

    # Compare this talk with all other talks
    similarities = cosine_similarity(
        tfidf_matrix[talk_index],
        tfidf_matrix
    ).flatten()

    # Sort by similarity, highest first
    ranked_indices = similarities.argsort()[::-1]

    # Exclude the selected talk itself
    ranked_indices = [
        idx for idx in ranked_indices
        if idx != talk_index
    ][:top_n]

    print("\nSelected TED Talk:")
    print(df.iloc[talk_index]["title"])

    print("\nRecommended TED Talks:")
    for rank, idx in enumerate(ranked_indices, start=1):
        print(f"\n{rank}. {df.iloc[idx]['title']}")
        print(f"   Similarity score: {similarities[idx]:.4f}")

# Show example titles to help you test
print("\nExample TED Talk titles:")
for title in df["title"].dropna().head(10):
    print("-", title)

# Test the recommendation engine
search_title = input(
    "\nEnter a TED Talk title or a unique keyword: "
)

recommend_talks(search_title)