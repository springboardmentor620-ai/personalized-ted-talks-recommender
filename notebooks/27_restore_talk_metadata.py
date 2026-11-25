
import json
import pandas as pd
from pathlib import Path

# Load original TED dataset
raw_path = Path(
    "data/raw/ted_dataset/TED_dataset/ted_talks-10-Sep-2012.json"
)

with open(raw_path, "r", encoding="utf-8") as file:
    raw_data = json.load(file)

original_df = pd.DataFrame(raw_data)

# Load existing cleaned dataset
clean_path = Path("data/processed/ted_talks_cleaned.csv")
cleaned_df = pd.read_csv(clean_path)

# Create backup before modifying anything
backup_path = Path("data/processed/ted_talks_cleaned_backup.csv")
cleaned_df.to_csv(backup_path, index=False)

# Remove overlapping metadata columns before merging
cleaned_base = cleaned_df.drop(
    columns=["title", "speaker", "url"],
    errors="ignore"
)

# Select original metadata
metadata = original_df[["id", "title", "speaker", "url"]].copy()

# Restore metadata by matching unique talk IDs
updated_df = cleaned_base.merge(
    metadata,
    on="id",
    how="left",
    validate="one_to_one"
)

# Validate
print("Total cleaned talks:", len(updated_df))
print("Missing titles:", updated_df["title"].isna().sum())
print("Missing speakers:", updated_df["speaker"].isna().sum())
print("Missing URLs:", updated_df["url"].isna().sum())

# Save updated dataset
updated_df.to_csv(clean_path, index=False)


import ast

def get_display_title(value):
    try:
        parsed = ast.literal_eval(value)
        if isinstance(parsed, list) and parsed:
            return str(parsed[0])
    except (ValueError, SyntaxError):
        pass
    return str(value)

updated_df["display_title"] = updated_df["title"].apply(get_display_title)



print("\nUpdated columns:")
print(updated_df.columns.tolist())

print("\nSample restored metadata:")
print(updated_df[["title", "speaker", "url"]].head())

print("\nMetadata restoration completed!")

