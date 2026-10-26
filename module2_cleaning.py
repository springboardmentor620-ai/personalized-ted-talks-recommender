import pandas as pd
from pathlib import Path

# Load the original dataset
input_path = Path("data/ted_talks_en.csv")
output_path = Path("data/ted_talks_cleaned.csv")

df = pd.read_csv(input_path, low_memory=False)

print("Original dataset shape:", df.shape)

# 1. Check duplicate talk IDs
print("\nDuplicate talk IDs:", df["talk_id"].duplicated().sum())

# 2. Remove duplicate talk IDs, keeping the first record
df = df.drop_duplicates(subset="talk_id", keep="first").copy()

# 3. Clean whitespace in important text columns
text_columns = [
    "title",
    "speaker_1",
    "topics",
    "description",
    "transcript"
]

for column in text_columns:
    df[column] = df[column].astype("string").str.strip()

# 4. Replace empty strings with missing values
for column in text_columns:
    df[column] = df[column].replace("", pd.NA)

# 5. Remove rows without a title
df = df.dropna(subset=["title"]).copy()

# 6. Convert duration and views to numeric values
for column in ["duration", "views", "comments"]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# 7. Create a duration feature in minutes
df["duration_minutes"] = df["duration"] / 60

# 8. Create a transcript word-count feature
df["transcript_word_count"] = (
    df["transcript"]
    .fillna("")
    .str.split()
    .str.len()
)

# 9. Save the cleaned dataset
df.to_csv(output_path, index=False)

print("\nCleaned dataset shape:", df.shape)
print("Remaining missing values:")
print(df.isnull().sum())

print("\nSaved cleaned dataset to:", output_path)