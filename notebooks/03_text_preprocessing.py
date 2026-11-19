
import json
import re
import pandas as pd
import os
import nltk

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# Download required NLTK resources
nltk.download("stopwords")
nltk.download("punkt")
nltk.download("punkt_tab")

# Load original TED Talks dataset
file_path = "data/raw/ted_dataset/TED_dataset/ted_talks-10-Sep-2012.json"

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

df = pd.DataFrame(data)

# Extract text from list-valued fields
def extract_text(value):
    if isinstance(value, list):
        return " ".join(str(item) for item in value if item is not None)
    return str(value) if value is not None else ""

df["title"] = df["title"].apply(extract_text)
df["description"] = df["description"].apply(extract_text)
df["related_tags"] = df["related_tags"].apply(extract_text)
df["transcript"] = df["transcript"].apply(extract_text)

# Initialize English stopwords
stop_words = set(stopwords.words("english"))

# Text cleaning function
def clean_text(text):
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    words = word_tokenize(text)
    words = [word for word in words if word not in stop_words and len(word) > 1]
    return " ".join(words)

# Clean important text fields
df["clean_title"] = df["title"].apply(clean_text)
df["clean_description"] = df["description"].apply(clean_text)
df["clean_tags"] = df["related_tags"].apply(clean_text)
df["clean_transcript"] = df["transcript"].apply(clean_text)

# Inspect results
print("\nOriginal Transcript:")
print(df["transcript"].iloc[0][:500])

print("\nCleaned Transcript:")
print(df["clean_transcript"].iloc[0][:500])

# Check empty cleaned fields
print("\nEmpty Cleaned Transcripts:",
      (df["clean_transcript"].str.strip() == "").sum())

print("\nEmpty Cleaned Titles:",
      (df["clean_title"].str.strip() == "").sum())

# Handle missing cleaned tags
df["clean_tags"] = df["clean_tags"].fillna("")

# Verify missing values
print("Missing cleaned tags after handling:",
      df["clean_tags"].isnull().sum())

# Save the cleaned dataset AFTER handling missing values
os.makedirs("data/processed", exist_ok=True)

df.to_csv(
    "data/processed/ted_talks_cleaned.csv",
    index=False
)

print("Cleaned TED Talks dataset saved successfully!")

# Handle missing cleaned tags
df["clean_tags"] = df["clean_tags"].fillna("")

print("Missing cleaned tags after handling:",
      df["clean_tags"].isnull().sum())