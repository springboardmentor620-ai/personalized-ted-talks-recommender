import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import ast
from pathlib import Path

# Load the English TED Talks dataset
df = pd.read_csv("data/ted_talks_en.csv", low_memory=False)

sns.set_theme(style="whitegrid")

# --------------------------------
# 1. Talk duration distribution
# --------------------------------
df["duration"] = pd.to_numeric(df["duration"], errors="coerce")
duration = df.loc[df["duration"] > 0, "duration"].dropna()

plt.figure(figsize=(10, 5))
sns.histplot(x=duration, bins=30)
plt.title("Distribution of TED Talk Durations")
plt.xlabel("Duration (seconds)")
plt.ylabel("Number of Talks")
plt.tight_layout()
plt.savefig("data/duration_distribution.png")
plt.show()

# --------------------------------
# 2. Most frequent TED Talk topics
# --------------------------------
def extract_topics(value):
    if pd.isna(value):
        return []

    try:
        parsed = ast.literal_eval(value)
        if isinstance(parsed, list):
            return [str(topic).strip() for topic in parsed if str(topic).strip()]
    except (ValueError, SyntaxError):
        pass

    return [topic.strip() for topic in str(value).split(",") if topic.strip()]

topic_counts = (
    df["topics"]
    .apply(extract_topics)
    .explode()
    .dropna()
    .value_counts()
    .head(15)
)

plt.figure(figsize=(10, 7))
sns.barplot(x=topic_counts.values, y=topic_counts.index)
plt.title("Top 15 Most Frequent TED Talk Topics")
plt.xlabel("Number of talks")
plt.ylabel("Topic")
plt.tight_layout()
plt.savefig("data/top_topics.png")
plt.show()

print("Duration and topic visualizations completed.")
print("Saved: data/duration_distribution.png")
print("Saved: data/top_topics.png")
print("\nTop 15 topics:")
print(topic_counts)