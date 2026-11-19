
import json
import pandas as pd

# Load original TED Talks dataset
file_path = "data/raw/ted_dataset/TED_dataset/ted_talks-10-Sep-2012.json"

with open(file_path, "r", encoding="utf-8") as file:
    talks = json.load(file)

# Convert dataset into DataFrame
talks_df = pd.DataFrame(talks)

# Extract title from list format, if necessary
def extract_title(value):
    if isinstance(value, list):
        return " ".join(str(x) for x in value)
    return str(value)

talks_df["title"] = talks_df["title"].apply(extract_title)

# Keep required columns
talks_df = talks_df[["id", "title", "speaker", "url"]]

# Load existing talk index mapping
mapping_df = pd.read_csv(
    "data/processed/talk_index_mapping.csv"
)

# Match talk IDs with their details
complete_mapping = mapping_df.merge(
    talks_df,
    left_on="talk_id",
    right_on="id",
    how="left"
)

# Remove duplicate ID column
complete_mapping = complete_mapping.drop(columns=["id"])

# Check for missing titles
print("Missing titles:", complete_mapping["title"].isnull().sum())

print("\nComplete Talk Mapping:")
print(complete_mapping.head())

# Save completed mapping
complete_mapping.to_csv(
    "data/processed/complete_talk_mapping.csv",
    index=False
)

print("\nComplete talk mapping saved successfully!")
