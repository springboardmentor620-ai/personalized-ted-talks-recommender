
import json

file_path = "data/raw/ted_dataset/TED_dataset/ted_users-10-Sep-2012.json"

# Load the TED users dataset
with open(file_path, "r", encoding="utf-8") as file:
    users = json.load(file)

# Basic dataset information
print("Data type:", type(users))
print("Total user records:", len(users))

# Inspect the first record
print("\nFirst user record:")

if isinstance(users, list):
    print(json.dumps(users[0], indent=4, ensure_ascii=False)[:2000])

elif isinstance(users, dict):
    first_key = next(iter(users))
    print("First user ID:", first_key)
    print(json.dumps(users[first_key], indent=4, ensure_ascii=False)[:2000])

# Display available fields
if isinstance(users, list) and len(users) > 0:
    print("\nAvailable fields:")
    print(users[0].keys())

elif isinstance(users, dict) and len(users) > 0:
    print("\nFirst record fields:")
    first_key = next(iter(users))
    print(users[first_key].keys())



import pandas as pd

# Convert user records into a DataFrame
user_df = pd.DataFrame(users)

# Basic information
print("\nUser Dataset Shape:", user_df.shape)

print("\nMissing Values:")
print(user_df.isnull().sum())

# Count favourites for each user
user_df["favorite_count"] = user_df["favorites"].apply(
    lambda x: len(x) if isinstance(x, list) else 0
)

print("\nFavourite Count Statistics:")
print(user_df["favorite_count"].describe())

# Total favourite interactions
total_favorites = user_df["favorite_count"].sum()

print("\nTotal Favourite Interactions:", total_favorites)

# Users with at least one favourite
active_users = (user_df["favorite_count"] > 0).sum()

print("\nUsers with Favourites:", active_users)

# Users with no favourites
inactive_users = (user_df["favorite_count"] == 0).sum()

print("\nUsers Without Favourites:", inactive_users)

# Display top 10 users by favourite count
top_users = user_df.sort_values(
    by="favorite_count", ascending=False
).head(10)

print("\nTop 10 Users by Favourite Count:")
print(top_users[["user_id", "favorite_count"]])




import re
import os

# Load the TED Talks dataset
talks_path = "data/raw/ted_dataset/TED_dataset/ted_talks-10-Sep-2012.json"

with open(talks_path, "r", encoding="utf-8") as file:
    talks = json.load(file)

talk_df = pd.DataFrame(talks)

# Extract the actual title from each TED Talk record
def get_title(value):
    if isinstance(value, list):
        return str(value[0]).strip() if value else ""
    return str(value).strip() if value is not None else ""

talk_df["talk_title"] = talk_df["title"].apply(get_title)

# Normalize titles to avoid mismatches due to case or spaces
def normalize_title(title):
    title = str(title).lower().strip()
    title = re.sub(r"\s+", " ", title)
    return title

talk_df["title_key"] = talk_df["talk_title"].apply(normalize_title)

# Keep required talk information
talk_info = talk_df[["id", "talk_title", "title_key"]].copy()

# Expand each user's favourites into separate rows
favorites_df = user_df[["user_id", "favorites"]].explode("favorites")

# Remove empty favourites
favorites_df = favorites_df.dropna(subset=["favorites"])

favorites_df["favorite_title"] = favorites_df["favorites"].astype(str).str.strip()
favorites_df["title_key"] = favorites_df["favorite_title"].apply(normalize_title)

# Match favourite titles with TED Talk titles
interactions = favorites_df.merge(
    talk_info,
    on="title_key",
    how="left"
)

# Separate matched and unmatched favourites
matched = interactions.dropna(subset=["id"]).copy()
unmatched = interactions[interactions["id"].isna()].copy()

# Remove duplicate user-talk pairs
matched = matched.drop_duplicates(subset=["user_id", "id"])

# Create binary interaction column
matched["interaction"] = 1

print("\nTotal Favourite Records:", len(favorites_df))
print("Matched Favourite Records:", len(matched))
print("Unmatched Favourite Records:", len(unmatched))
print("Unique Users Matched:", matched["user_id"].nunique())
print("Unique TED Talks Matched:", matched["id"].nunique())

# Save interaction dataset
os.makedirs("data/processed", exist_ok=True)

matched[["user_id", "id", "talk_title", "interaction"]].to_csv(
    "data/processed/user_talk_interactions.csv",
    index=False
)

# Save unmatched favourites for inspection
unmatched[["user_id", "favorite_title"]].to_csv(
    "data/processed/unmatched_favorites.csv",
    index=False
)

print("\nInteraction dataset saved successfully!")



import numpy as np
from scipy.sparse import csr_matrix, save_npz

# Load the matched interaction data
interaction_df = pd.read_csv(
    "data/processed/user_talk_interactions.csv"
)

# Include all users and all TED Talks
user_ids = user_df["user_id"].drop_duplicates().tolist()
talk_ids = talk_df["id"].drop_duplicates().tolist()

# Create ID-to-index mappings
user_to_index = {
    user_id: index
    for index, user_id in enumerate(user_ids)
}

talk_to_index = {
    talk_id: index
    for index, talk_id in enumerate(talk_ids)
}

# Convert user IDs and talk IDs into matrix positions
row_indices = interaction_df["user_id"].map(user_to_index)
column_indices = interaction_df["id"].map(talk_to_index)

# Build a sparse interaction matrix
interaction_matrix = csr_matrix(
    (
        np.ones(len(interaction_df), dtype=np.int8),
        (row_indices, column_indices)
    ),
    shape=(len(user_ids), len(talk_ids))
)

# Display matrix information
print("\nUser-Item Interaction Matrix")
print("Matrix Shape:", interaction_matrix.shape)
print("Total Interactions:", interaction_matrix.nnz)
print("Matrix Data Type:", interaction_matrix.dtype)

# Calculate sparsity
total_cells = len(user_ids) * len(talk_ids)
sparsity = (1 - interaction_matrix.nnz / total_cells) * 100

print("Matrix Sparsity:", round(sparsity, 2), "%")

# Save the sparse matrix
save_npz(
    "data/processed/user_item_matrix.npz",
    interaction_matrix
)

# Save user and talk index mappings
pd.DataFrame({
    "user_index": range(len(user_ids)),
    "user_id": user_ids
}).to_csv("data/processed/user_index_mapping.csv", index=False)

pd.DataFrame({
    "talk_index": range(len(talk_ids)),
    "talk_id": talk_ids
}).to_csv("data/processed/talk_index_mapping.csv", index=False)

print("\nUser-Item Matrix and mappings saved successfully!")
