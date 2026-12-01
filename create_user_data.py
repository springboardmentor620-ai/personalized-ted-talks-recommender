import pandas as pd
import numpy as np
from pathlib import Path

# -----------------------------------------
# 1. Load TED Talks metadata
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = DATA_DIR / "milestone2"

INPUT_FILE = OUTPUT_DIR / "talks_metadata.csv"
OUTPUT_FILE = DATA_DIR / "user_interactions.csv"

df = pd.read_csv(INPUT_FILE)

# Check required columns
if "talk_id" not in df.columns:
    raise ValueError("talk_id column not found in metadata.")

# -----------------------------------------
# 2. Configuration
# -----------------------------------------

NUM_USERS = 100
NUM_TALKS = min(500, len(df))
MIN_RATINGS = 20
MAX_RATINGS = 50

np.random.seed(42)

# Select talks for interaction simulation
talks = df.head(NUM_TALKS).copy()

# -----------------------------------------
# 3. Generate synthetic user interactions
# -----------------------------------------

interactions = []

for user_id in range(1, NUM_USERS + 1):

    # Each user interacts with a random number of talks
    num_ratings = np.random.randint(
        MIN_RATINGS,
        min(MAX_RATINGS, NUM_TALKS) + 1
    )

    selected_talks = talks.sample(
        n=num_ratings,
        replace=False
    )

    for _, talk in selected_talks.iterrows():

        # Generate rating between 1 and 5
        rating = np.random.randint(1, 6)

        # Convert rating into interaction type
        if rating >= 4:
            interaction_type = "liked"
        elif rating == 3:
            interaction_type = "neutral"
        else:
            interaction_type = "disliked"

        interactions.append({
            "user_id": user_id,
            "talk_id": talk["talk_id"],
            "rating": rating,
            "interaction_type": interaction_type
        })

# -----------------------------------------
# 4. Create DataFrame
# -----------------------------------------

interactions_df = pd.DataFrame(interactions)

# -----------------------------------------
# 5. Save user interaction dataset
# -----------------------------------------

DATA_DIR.mkdir(parents=True, exist_ok=True)

interactions_df.to_csv(OUTPUT_FILE, index=False)

# -----------------------------------------
# 6. Display results
# -----------------------------------------

print("\nUSER INTERACTION DATA CREATED SUCCESSFULLY!")

print("\nDataset shape:", interactions_df.shape)

print("\nFirst 10 records:")
print(interactions_df.head(10))

print("\nNumber of unique users:",
      interactions_df["user_id"].nunique())

print("\nNumber of unique TED Talks:",
      interactions_df["talk_id"].nunique())

print("\nRating distribution:")
print(interactions_df["rating"].value_counts().sort_index())

print("\nSaved file:", OUTPUT_FILE)