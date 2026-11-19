import pandas as pd

# Load cleaned dataset
df = pd.read_csv(
    "data/processed/ted_talks_cleaned.csv",
    keep_default_na=False
)

print("Dataset Shape:", df.shape)

print("\nAvailable Columns:")
print(df.columns.tolist())

print("\nFirst 5 Cleaned Titles:")
print(df[["title", "clean_title"]].head())

print("\nMissing Values:")
print(df[["clean_title", "clean_description",
          "clean_tags", "clean_transcript"]].isnull().sum())

print("\nCleaned Dataset Information:")
print(df[["clean_title", "clean_description",
          "clean_tags", "clean_transcript"]].info())

print("\nEmpty Tags Count:")
print((df["clean_tags"] == "").sum())