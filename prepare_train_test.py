
import pandas as pd

# 1. Load the original interaction dataset
df = pd.read_csv("data/user_interactions.csv")

print("Original dataset shape:", df.shape)

# 2. Validate required columns
required_columns = [
    "user_id",
    "talk_id",
    "rating",
    "interaction_type"
]

if not all(col in df.columns for col in required_columns):
    raise ValueError("Required columns are missing.")

# 3. Check duplicate user-talk interactions
duplicate_pairs = df.duplicated(
    subset=["user_id", "talk_id"]
).sum()

if duplicate_pairs > 0:
    raise ValueError(
        f"Found {duplicate_pairs} duplicate user-talk pairs. "
        "Resolve these before splitting."
    )

# 4. Split interactions separately for each user
test_data = (
    df.groupby("user_id", group_keys=False)
      .sample(frac=0.20, random_state=42)
)

# 5. Remaining interactions become training data
train_data = df.drop(index=test_data.index)

# 6. Sort datasets for easier inspection
train_data = train_data.sort_values(
    ["user_id", "talk_id"]
).reset_index(drop=True)

test_data = test_data.sort_values(
    ["user_id", "talk_id"]
).reset_index(drop=True)

# 7. Save both datasets
train_data.to_csv(
    "data/train_interactions.csv",
    index=False
)

test_data.to_csv(
    "data/test_interactions.csv",
    index=False
)

# 8. Display results
print("\nTRAINING DATASET")
print("Shape:", train_data.shape)
print(train_data.head())

print("\nTESTING DATASET")
print("Shape:", test_data.shape)
print(test_data.head())

print("\nINTERACTIONS PER USER")
print("Training users:", train_data["user_id"].nunique())
print("Testing users:", test_data["user_id"].nunique())

print("\nTOTAL INTERACTIONS")
print("Original:", len(df))
print("Training:", len(train_data))
print("Testing:", len(test_data))
print("Total after split:", len(train_data) + len(test_data))

print("\nTraining and testing datasets created successfully!")
