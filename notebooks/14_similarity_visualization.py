
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

from scipy.sparse import load_npz

# Load TED Talk dataset
df = pd.read_csv("data/processed/ted_talks_cleaned.csv")

# Load similarity matrix
similarity_matrix = load_npz(
    "data/processed/ted_similarity_matrix.npz"
)

# Select first 20 TED Talks
sample_matrix = similarity_matrix[:20, :20].toarray()

# Plot heatmap
plt.figure(figsize=(14, 10))

plt.imshow(sample_matrix, cmap="viridis", aspect="auto")

plt.colorbar(label="Cosine Similarity")

plt.title("TED Talks Similarity Heatmap")
plt.xlabel("TED Talk Index")
plt.ylabel("TED Talk Index")

plt.tight_layout()

# Save visualization
os.makedirs("reports", exist_ok=True)

plt.savefig(
    "reports/ted_similarity_heatmap.png",
    dpi=300
)

plt.show()

print("Similarity heatmap saved successfully!")

# Display strongest similarity pairs
similarity_array = similarity_matrix.toarray()

np.fill_diagonal(similarity_array, 0)

top_pairs = []

for i in range(len(df)):
    for j in range(i + 1, len(df)):
        top_pairs.append((i, j, similarity_array[i, j]))

top_pairs.sort(key=lambda x: x[2], reverse=True)

print("\nTOP 10 MOST SIMILAR TED TALK PAIRS:")

for i, j, score in top_pairs[:10]:
    print("\nTalk 1:", df.iloc[i]["title"])
    print("Talk 2:", df.iloc[j]["title"])
    print("Similarity:", round(score, 3))
