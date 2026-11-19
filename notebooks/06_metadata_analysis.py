import ast
import pandas as pd

# Load the cleaned TED Talks dataset
df = pd.read_csv(
    "data/processed/ted_talks_cleaned.csv",
    keep_default_na=False
)

print("DATASET SHAPE:", df.shape)

# 1. Inspect important metadata columns
metadata_columns = [
    "speaker",
    "ted_event",
    "publish_date",
    "film_date",
    "views"
]

print("\nMETADATA INFORMATION:")
print(df[metadata_columns].info())

# 2. Display sample records
print("\nFIRST 5 METADATA RECORDS:")
print(df[metadata_columns].head())


df["speaker"] = df["speaker"].str.strip()
df["ted_event"] = df["ted_event"].str.strip()
# 3. Count unique speakers and TED events
print("\nUNIQUE SPEAKERS:")
print(df["speaker"].nunique())

print("\nUNIQUE TED EVENTS:")
print(df["ted_event"].nunique())

# 4. Check missing and empty values
print("\nMISSING VALUES:")
print(df[metadata_columns].isnull().sum())

print("\nEMPTY VALUES:")
for column in metadata_columns:
    print(column, ":", (df[column] == "").sum())

# 5. Check duplicate speakers and TED events
print("\nTOP 10 SPEAKERS:")
print(df["speaker"].value_counts().head(10))

print("\nTOP 10 TED EVENTS:")
print(df["ted_event"].value_counts().head(10))

# 6. View numerical statistics

# 7. Convert views into numeric values

def convert_views(value):
    try:
        # Convert string representation into a Python list
        parsed_value = ast.literal_eval(value)

        # Extract the first value from the list
        if isinstance(parsed_value, list):
            parsed_value = parsed_value[0] if parsed_value else None

        # Remove commas and convert into integer
        if parsed_value is not None:
            return int(str(parsed_value).replace(",", ""))

        return None

    except (ValueError, SyntaxError, TypeError):
        return None


df["views_numeric"] = df["views"].apply(convert_views)

print("\nCONVERTED VIEWS:")
print(df[["views", "views_numeric"]].head())

print("\nVIEWS STATISTICS:")
print(df["views_numeric"].describe())

