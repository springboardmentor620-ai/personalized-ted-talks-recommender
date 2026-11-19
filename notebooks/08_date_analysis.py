
import pandas as pd
import matplotlib.pyplot as plt
import ast
import os

# Load cleaned dataset
df = pd.read_csv(
    "data/processed/ted_talks_cleaned.csv",
    keep_default_na=False
)


# Preserve original date values before conversion
df["film_date_original"] = df["film_date"].copy()


# Function to extract date values
def extract_date(value):
    try:
        parsed = ast.literal_eval(value)

        if isinstance(parsed, list):
            return parsed[0] if parsed else None

        return parsed

    except (ValueError, SyntaxError):
        return value if value else None


# Extract publication and film dates
df["publish_date"] = df["publish_date"].apply(extract_date)
df["film_date"] = df["film_date"].apply(extract_date)

# Convert values into datetime format
df["publish_date"] = pd.to_datetime(
    df["publish_date"], errors="coerce"
)

df["film_date"] = pd.to_datetime(
    df["film_date"], errors="coerce"
)

# Extract years
df["publish_year"] = df["publish_date"].dt.year
df["film_year"] = df["film_date"].dt.year

# Display date information
print("DATE ANALYSIS")
print("\nPublication Date Range:")
print(df["publish_date"].min(), "to", df["publish_date"].max())

print("\nFilm Date Range:")
print(df["film_date"].min(), "to", df["film_date"].max())

print("\nMissing Publication Years:")
print(df["publish_year"].isnull().sum())

print("\nMissing Film Years:")
print(df["film_year"].isnull().sum())


# Treat bullet symbols as missing dates
df["film_date"] = df["film_date"].replace(
    ["•", " • ", ""], pd.NA
)

# Convert film dates
df["film_date"] = pd.to_datetime(
    df["film_date"],
    errors="coerce"
)


# Count talks by publication year
publish_counts = df["publish_year"].value_counts().sort_index()

print("\nTED TALKS BY PUBLICATION YEAR:")
print(publish_counts)

# Count talks by film year
film_counts = df["film_year"].value_counts().sort_index()

print("\nTED TALKS BY FILM YEAR:")
print(film_counts)

# Create reports folder
os.makedirs("reports", exist_ok=True)

# Publication year visualization
plt.figure(figsize=(12, 6))
publish_counts.plot(kind="bar")

plt.title("Number of TED Talks by Publication Year")
plt.xlabel("Publication Year")
plt.ylabel("Number of Talks")
plt.tight_layout()

plt.savefig("reports/talks_by_publication_year.png")
plt.show()

# Film year visualization
plt.figure(figsize=(12, 6))
film_counts.plot(kind="bar")

plt.title("Number of TED Talks by Film Year")
plt.xlabel("Film Year")
plt.ylabel("Number of Talks")
plt.tight_layout()

plt.savefig("reports/talks_by_film_year.png")
plt.show()


# Inspect records with missing film dates
print("\nTALKS WITH MISSING FILM DATES:")

print(
    df.loc[
        df["film_year"].isnull(),
        ["title", "film_date", "publish_date"]
    ]
)

print("\nDETAILED MISSING FILM DATE RECORDS:")

missing_films = df[df["film_year"].isnull()]

for index, row in missing_films.iterrows():
    print("\nTalk:", row["title"])
    print("Original Film Date:",
          repr(row["film_date_original"]))
    print("Publication Date:", row["publish_date"])




print("Date analysis completed successfully!")
