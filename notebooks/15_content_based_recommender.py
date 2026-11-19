
import pandas as pd
import numpy as np
from scipy.sparse import load_npz

# 1. Load TED Talk dataset
df = pd.read_csv("data/processed/ted_talks_cleaned.csv")

# 2. Load similarity matrix
similarity_matrix = load_npz(
    "data/processed/ted_similarity_matrix.npz"
)

# 3. Recommendation function
def recommend_talks(talk_title, top_n=5):

    # Find the selected talk
    matches = df.index[
        df["title"].str.strip().str.lower()
        == talk_title.strip().lower()
    ].tolist()

    if not matches:
        print("TED Talk not found!")
        return

    talk_index = matches[0]

    # Get similarity scores
    scores = similarity_matrix.getrow(talk_index).toarray().flatten()

    # Sort by highest similarity
    similar_indices = np.argsort(scores)[::-1]

    print("\nSelected TED Talk:")
    print(df.iloc[talk_index]["title"])

    print("\nRecommended TED Talks:")

    count = 0

    for index in similar_indices:

        # Exclude the selected talk
        if index == talk_index:
            continue

        print("\nTitle:", df.iloc[index]["title"])
        print("Speaker:", df.iloc[index]["speaker"])
        print("Similarity:", round(scores[index], 3))
        print("URL:", df.iloc[index]["url"])

        count += 1

        if count == top_n:
            break


# 4. Test the recommendation engine
recommend_talks(
    "Kenichi Ebina's magic moves",
    top_n=5
)
