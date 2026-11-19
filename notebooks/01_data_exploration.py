import json

file_path = "data/raw/ted_dataset/TED_dataset/ted_talks-10-Sep-2012.json"

with open(file_path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("Data type:", type(data))
print("Total records:", len(data))

print("\nFirst record:")
print(json.dumps(data[0], indent=4, ensure_ascii=False)[:3000])



print("\nTotal TED Talks:", len(data))

print("\nAvailable fields:")
print(data[0].keys())

print("\nFirst TED Talk Title:")
print(data[0]["title"])

print("\nFirst TED Talk Speaker:")
print(data[0]["speaker"])



import pandas as pd

# Convert JSON records into a DataFrame
df = pd.DataFrame(data)

# Display dataset shape
print("\nDataset Shape:", df.shape)

# Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Check data types
print("\nData Types:")
print(df.dtypes)


print("\nDataset Shape:", df.shape)

print("\nMissing Values:")
print(df.isnull().sum())

# Check duplicate TED talk IDs
print("\nDuplicate Talk IDs:", df["id"].duplicated().sum())

# Check duplicate titles
print("\nDuplicate Talk Titles:", df["title"].astype(str).duplicated().sum())




# Calculate transcript length
df["transcript_length"] = df["transcript"].astype(str).apply(len)

print("\nTranscript Length Statistics:")
print(df["transcript_length"].describe())

# Display shortest and longest transcripts
print("\nShortest Transcript:")
print(df.loc[df["transcript_length"].idxmin(), "title"])

print("\nLongest Transcript:")
print(df.loc[df["transcript_length"].idxmax(), "title"])

# Transcript length statistics
print("\nTranscript Length Statistics:")
print(df["transcript_length"].describe())

# Average transcript length
print("\nAverage Transcript Length:")
print(df["transcript_length"].mean())

# Median transcript length
print("\nMedian Transcript Length:")
print(df["transcript_length"].median())

# Calculate number of words in each transcript
df["word_count"] = df["transcript"].astype(str).apply(
    lambda x: len(x.split())
)

print("\nWord Count Statistics:")
print(df["word_count"].describe())

print("\nAverage Words per TED Talk:")
print(df["word_count"].mean())


# Check empty transcripts
empty_transcripts = df["transcript"].apply(
    lambda x: isinstance(x, str) and len(x.strip()) == 0
).sum()

print("\nEmpty Transcripts:", empty_transcripts)

# Check empty titles
empty_titles = df["title"].apply(
    lambda x: len(x) == 0 if isinstance(x, list) else not str(x).strip()
).sum()

print("\nEmpty Titles:", empty_titles)


from collections import Counter

# Count all TED tags
all_tags = []

for tags in df["related_tags"]:
    all_tags.extend(tags)

tag_counts = Counter(all_tags)

# Display top 15 popular tags
print("\nTop 15 TED Talk Tags:")

for tag, count in tag_counts.most_common(15):
    print(tag, ":", count)


import matplotlib.pyplot as plt

# Get top 15 tags
top_tags = tag_counts.most_common(15)

tags = [tag for tag, count in top_tags]
counts = [count for tag, count in top_tags]

# Create bar chart
plt.figure(figsize=(12, 6))
plt.bar(tags, counts)

plt.title("Top 15 TED Talk Topics")
plt.xlabel("TED Tags")
plt.ylabel("Number of Talks")
plt.xticks(rotation=45, ha="right")

plt.tight_layout()
plt.savefig("reports/top_15_ted_tags.png")
plt.show()


# Convert views into numeric values
df["views_numeric"] = df["views"].apply(
    lambda x: int(str(x[0]).replace(",", ""))
    if isinstance(x, list) and len(x) > 0
    else 0
)

# Find top 10 most viewed TED talks
top_viewed = df.nlargest(10, "views_numeric")

print("\nTop 10 Most Viewed TED Talks:")

for _, row in top_viewed.iterrows():
    print(row["title"][0], "-", row["views_numeric"])


# Plot top 10 most viewed TED talks
plt.figure(figsize=(12, 7))

plt.barh(
    top_viewed["title"].apply(lambda x: x[0]),
    top_viewed["views_numeric"]
)

plt.title("Top 10 Most Viewed TED Talks")
plt.xlabel("Number of Views")
plt.ylabel("TED Talk Titles")
plt.gca().invert_yaxis()

plt.tight_layout()
plt.savefig("reports/top_10_viewed_talks.png")
plt.show()