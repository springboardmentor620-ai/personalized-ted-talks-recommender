
import pandas as pd
import matplotlib.pyplot as plt
import os

# Load cleaned dataset
df = pd.read_csv(
    "data/processed/ted_talks_cleaned.csv",
    keep_default_na=False
)

# Calculate word count for each transcript
df["transcript_word_count"] = (
    df["clean_transcript"].str.split().str.len()
)

# Display statistics
print("TED Talk Transcript Word Count Statistics:")
print(df["transcript_word_count"].describe())

# Create output directory
os.makedirs("reports", exist_ok=True)

# Plot transcript length distribution
plt.figure(figsize=(10, 6))

plt.hist(
    df["transcript_word_count"],
    bins=30,
    edgecolor="black"
)

plt.title("Distribution of TED Talk Transcript Lengths")
plt.xlabel("Number of Words")
plt.ylabel("Number of TED Talks")
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()

# Save graph
plt.savefig("reports/talk_length_distribution.png")

plt.show()

print("Talk length distribution graph saved successfully!")
