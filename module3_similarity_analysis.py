import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy.sparse import load_npz
from sklearn.metrics.pairwise import cosine_similarity

# Load saved Milestone 2 files
folder = Path("data/milestone2")

df = pd.read_csv(folder / "talks_metadata.csv")
tfidf_matrix = load_npz(folder / "tfidf_matrix.npz")

print("Talks loaded:", len(df))
print("TF-IDF matrix shape:", tfidf_matrix.shape)

# Select a small sample to visualize
sample_size = min(30, len(df))
sample_matrix = tfidf_matrix[:sample_size]

similarity_matrix = cosine_similarity(sample_matrix)

# Plot similarity heatmap
plt.figure(figsize=(12, 9))
sns.heatmap(
    similarity_matrix,
    cmap="viridis",
    vmin=0,
    vmax=1
)
plt.title("TED Talks Content Similarity Heatmap")
plt.xlabel("TED Talk Index")
plt.ylabel("TED Talk Index")
plt.tight_layout()

plt.savefig(folder / "similarity_heatmap.png")
plt.show()

# Analyze similarity between each talk and its closest other talk
closest_scores = []

for i in range(sample_size):
    scores = similarity_matrix[i].copy()
    scores[i] = -1
    closest_scores.append(scores.max())

plt.figure(figsize=(9, 5))
sns.histplot(closest_scores, bins=10)
plt.title("Distribution of Closest-Talk Similarity Scores")
plt.xlabel("Highest Similarity to Another Sampled Talk")
plt.ylabel("Number of Talks")
plt.tight_layout()

plt.savefig(folder / "similarity_score_distribution.png")
plt.show()

print("\nAverage closest-talk similarity:",
      round(sum(closest_scores) / len(closest_scores), 4))
print("Saved similarity visualizations successfully.")