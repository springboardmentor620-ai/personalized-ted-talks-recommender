from pathlib import Path
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

# Project paths
DATA_PATH = Path("data/ted_talks_cleaned.csv")
OUTPUT_DIR = Path("data/milestone2")
OUTPUT_PATH = OUTPUT_DIR / "sbert_embeddings.npy"

# Create output folder if it does not exist
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load cleaned TED Talks dataset
df = pd.read_csv(DATA_PATH)

# Check required columns
required_columns = ["title", "topics", "description"]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Required column '{column}' is missing from the dataset.")

# Handle missing text values
for column in required_columns:
    df[column] = df[column].fillna("").astype(str)

# Combine text fields for each TED Talk
df["combined_text"] = (
    "Title: " + df["title"] +
    " Topics: " + df["topics"] +
    " Description: " + df["description"]
)

# Load pretrained Sentence-BERT model
print("Loading Sentence-BERT model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

# Generate embeddings
print("Generating embeddings for TED Talks...")
embeddings = model.encode(
    df["combined_text"].tolist(),
    batch_size=32,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

# Save embeddings
np.save(OUTPUT_PATH, embeddings)

print("\nSBERT embedding generation completed.")
print("Number of TED Talks:", len(df))
print("Embedding matrix shape:", embeddings.shape)
print("Saved to:", OUTPUT_PATH)