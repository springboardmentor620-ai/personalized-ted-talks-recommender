import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import save_npz
import joblib

# ---------------------------------------
# 1. Load the cleaned dataset
# ---------------------------------------
input_path = Path("data/ted_talks_cleaned.csv")
output_folder = Path("data/milestone2")

output_folder.mkdir(parents=True, exist_ok=True)

if not input_path.exists():
    raise FileNotFoundError(
        f"Cleaned dataset not found: {input_path}\n"
        "Check the filename and location inside your data folder."
    )

df = pd.read_csv(input_path, low_memory=False)

print("Dataset loaded successfully")
print("Number of talks:", len(df))
print("Available columns:", df.columns.tolist())

# ---------------------------------------
# 2. Check required text columns
# ---------------------------------------
required_columns = ["title", "topics", "description"]
missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# ---------------------------------------
# 3. Prepare text for each TED Talk
# ---------------------------------------
text_columns = ["title", "topics", "description"]

# Include transcripts if available
if "transcript" in df.columns:
    text_columns.append("transcript")

for column in text_columns:
    df[column] = df[column].fillna("").astype(str)

df["combined_text"] = (
    df["title"] + " "
    + df["topics"] + " "
    + df["description"] + " "
    + (
        df["transcript"]
        if "transcript" in df.columns
        else ""
    )
).str.strip()

# Remove records with no usable text
df = df[df["combined_text"].str.len() > 0].copy()
df.reset_index(drop=True, inplace=True)

print("\nText preparation completed")
print("Talks with usable text:", len(df))

# ---------------------------------------
# 4. Convert text into TF-IDF vectors
# ---------------------------------------
vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=10000,
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.95,
    sublinear_tf=True
)

tfidf_matrix = vectorizer.fit_transform(df["combined_text"])

print("\nTF-IDF vectorization completed")
print("Matrix shape:", tfidf_matrix.shape)
print("Number of text features:", len(vectorizer.get_feature_names_out()))

# ---------------------------------------
# 5. Save the vectorizer and matrix
# ---------------------------------------
save_npz(output_folder / "tfidf_matrix.npz", tfidf_matrix)

joblib.dump(
    vectorizer,
    output_folder / "tfidf_vectorizer.joblib"
)

df.drop(columns=["combined_text"]).to_csv(
    output_folder / "talks_metadata.csv",
    index=False
)

print("\nMilestone 2 feature extraction completed!")
print("Saved files:")
print("- data/milestone2/tfidf_matrix.npz")
print("- data/milestone2/tfidf_vectorizer.joblib")
print("- data/milestone2/talks_metadata.csv")