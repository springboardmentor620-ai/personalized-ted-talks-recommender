
import os
import numpy as np
import pandas as pd

from sklearn.preprocessing import normalize


# --------------------------------------------------
# 1. FILE PATHS AND SETTINGS
# --------------------------------------------------

DATA_FILE = "data/ted_talks_cleaned.csv"
EMBEDDINGS_FILE = "data/milestone2/sbert_embeddings.npy"

OUTPUT_FILE = "data/sbert_recommendations.csv"

TOP_N = 5
DISPLAY_TITLES = 10


# --------------------------------------------------
# 2. LOAD DATASET AND EMBEDDINGS
# --------------------------------------------------

print("\nLoading TED Talks dataset...")

if not os.path.exists(DATA_FILE):
    raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

if not os.path.exists(EMBEDDINGS_FILE):
    raise FileNotFoundError(
        f"SBERT embeddings not found: {EMBEDDINGS_FILE}"
    )

df = pd.read_csv(DATA_FILE)

embeddings = np.load(EMBEDDINGS_FILE)

print("Dataset loaded successfully!")
print("Total TED Talks:", len(df))
print("Embedding shape:", embeddings.shape)


# --------------------------------------------------
# 3. VALIDATE DATA
# --------------------------------------------------

if "title" not in df.columns:
    raise ValueError("Dataset must contain a title column.")

if len(df) != len(embeddings):
    raise ValueError(
        "Dataset rows and embeddings do not match."
    )

if embeddings.ndim != 2:
    raise ValueError("Embeddings must be a 2D matrix.")

df["title"] = df["title"].fillna("").astype(str)

embeddings = normalize(embeddings)


# --------------------------------------------------
# 4. DISPLAY 10 AVAILABLE TED TALK TITLES
# --------------------------------------------------

def display_available_titles():

    available_talks = df[
        df["title"].str.strip() != ""
    ].head(DISPLAY_TITLES)

    print("\n========================================")
    print("     AVAILABLE TED TALK TITLES")
    print("========================================")

    for number, (_, row) in enumerate(
        available_talks.iterrows(), start=1
    ):
        print(f"{number}. {row['title']}")

    print("========================================")

    return available_talks


# --------------------------------------------------
# 5. RECOMMENDATION FUNCTION
# --------------------------------------------------

def recommend_talks(talk_index, top_n=TOP_N):

    selected_talk = df.iloc[talk_index]

    print("\nSelected TED Talk:")
    print(selected_talk["title"])

    selected_embedding = embeddings[talk_index]

    # Calculate cosine similarity.
    similarity_scores = embeddings @ selected_embedding

    # Exclude the selected talk.
    similarity_scores[talk_index] = -1

    # Get top similar TED Talks.
    top_indices = np.argsort(
        similarity_scores
    )[::-1][:top_n]

    recommendations = df.iloc[top_indices].copy()

    recommendations["similarity_score"] = (
        similarity_scores[top_indices]
    )

    recommendations["rank"] = range(
        1, len(recommendations) + 1
    )

    output_columns = [
        column for column in [
            "talk_id",
            "title",
            "speaker_1",
            "similarity_score",
            "rank"
        ]
        if column in recommendations.columns
    ]

    return recommendations[output_columns].reset_index(drop=True)


# --------------------------------------------------
# 6. SELECT A TED TALK
# --------------------------------------------------

print("\n========================================")
print(" SBERT TED TALKS RECOMMENDATION SYSTEM")
print("========================================")

available_talks = display_available_titles()

print("\nSelect a TED Talk using:")
print("1-10 : Enter the number from the displayed list")
print("Title: Enter any other exact or partial title")

user_choice = input(
    "\nEnter your choice: "
).strip()

talk_index = None

# Check whether the user entered a number.
if user_choice.isdigit():

    choice = int(user_choice)

    if 1 <= choice <= len(available_talks):

        selected_row_index = available_talks.index[choice - 1]

        talk_index = df.index.get_loc(selected_row_index)

    else:
        print("\nInvalid number. Please select a number from the list.")

else:

    # Search for an exact title first.
    exact_matches = df[
        df["title"].str.strip().str.lower()
        == user_choice.lower()
    ]

    if not exact_matches.empty:

        talk_index = df.index.get_loc(
            exact_matches.index[0]
        )

    else:

        # Search for a partial title.
        partial_matches = df[
            df["title"].str.contains(
                user_choice,
                case=False,
                na=False,
                regex=False
            )
        ]

        if len(partial_matches) == 1:

            talk_index = df.index.get_loc(
                partial_matches.index[0]
            )

        elif len(partial_matches) > 1:

            print("\nMultiple matching titles found:")

            for number, (index, row) in enumerate(
                partial_matches.head(10).iterrows(), start=1
            ):
                print(f"{number}. {row['title']}")

            selected_number = input(
                "\nSelect the matching title number: "
            ).strip()

            if selected_number.isdigit():

                selected_number = int(selected_number)

                if 1 <= selected_number <= min(
                    10, len(partial_matches)
                ):
                    selected_row_index = partial_matches.index[
                        selected_number - 1
                    ]

                    talk_index = df.index.get_loc(
                        selected_row_index
                    )

        else:
            print("\nSorry! This title is not present in the dataset.")


# --------------------------------------------------
# 7. GENERATE AND DISPLAY RECOMMENDATIONS
# --------------------------------------------------

if talk_index is not None:

    recommendations = recommend_talks(
        talk_index,
        TOP_N
    )

    print("\n========================================")
    print("       TOP TED TALK RECOMMENDATIONS")
    print("========================================")

    print(
        recommendations.to_string(index=False)
    )

    # --------------------------------------------------
    # 8. SAVE RECOMMENDATIONS TO CSV
    # --------------------------------------------------

    os.makedirs("data", exist_ok=True)

    recommendations.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n========================================")
    print("Recommendations saved successfully!")
    print("CSV file:", OUTPUT_FILE)
    print("========================================")

else:
    print("\nNo recommendations generated.")
    print("Please run the program again and select a valid title.")

print("\nSBERT recommendation process completed.")
