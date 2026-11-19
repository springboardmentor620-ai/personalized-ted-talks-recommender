
import pandas as pd

talk_mapping = pd.read_csv(
    "data/processed/talk_index_mapping.csv"
)

user_mapping = pd.read_csv(
    "data/processed/user_index_mapping.csv"
)

print("TALK MAPPING COLUMNS:")
print(talk_mapping.columns.tolist())
print(talk_mapping.head())

print("\nUSER MAPPING COLUMNS:")
print(user_mapping.columns.tolist())
print(user_mapping.head())
