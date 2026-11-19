
import pandas as pd
import matplotlib.pyplot as plt
import os

# Load cleaned dataset
df = pd.read_csv(
    "data/processed/ted_talks_cleaned.csv",
    keep_default_na=False
)

# Clean metadata
df["speaker"] = df["speaker"].str.strip()
df["ted_event"] = df["ted_event"].str.strip()

os.makedirs("reports", exist_ok=True)

# 1. Top 10 speakers
top_speakers = df["speaker"].value_counts().head(10)

plt.figure(figsize=(10, 6))
top_speakers.sort_values().plot(kind="barh")

plt.title("Top 10 TED Speakers")
plt.xlabel("Number of Talks")
plt.ylabel("Speaker")

plt.tight_layout()
plt.savefig("reports/top_10_speakers.png")
plt.show()

# 2. Top 10 TED events
top_events = df["ted_event"].value_counts().head(10)

plt.figure(figsize=(10, 6))
top_events.sort_values().plot(kind="barh")

plt.title("Top 10 TED Events")
plt.xlabel("Number of Talks")
plt.ylabel("TED Event")

plt.tight_layout()
plt.savefig("reports/top_10_ted_events.png")
plt.show()

print("Metadata visualizations saved successfully!")
