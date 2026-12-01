
import pandas as pd
from pathlib import Path

from hybrid_recommender import recommend_hybrid


# -----------------------------------------
# Project paths
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent
INTERACTIONS_FILE = BASE_DIR / "data" / "user_interactions.csv"
OUTPUT_FILE = BASE_DIR / "data" / "evaluation" / "sbert_hybrid_user_testing.csv"

TOP_N = 5
NUMBER_OF_USERS_TO_TEST = 5


# -----------------------------------------
# Load available users
# -----------------------------------------

def get_test_users():

    interactions = pd.read_csv(INTERACTIONS_FILE)

    users = (
        interactions["user_id"]
        .dropna()
        .drop_duplicates()
        .tolist()
    )

    if not users:
        raise ValueError("No user IDs found in user_interactions.csv")

    return users[:NUMBER_OF_USERS_TO_TEST]


# -----------------------------------------
# Test recommendations for each user
# -----------------------------------------

def main():

    test_users = get_test_users()

    all_results = []

    print("\nSBERT HYBRID RECOMMENDATION TESTING")
    print("=" * 65)

    for user_id in test_users:

        print(f"\nUser ID: {user_id}")
        print("-" * 65)

        try:

            recommendations = recommend_hybrid(
                user_id,
                top_n=TOP_N
            )

            if recommendations is None:
                print("The recommender returned no result.")
                continue

            if isinstance(recommendations, pd.DataFrame):

                if recommendations.empty:
                    print("No recommendations available.")
                    continue

                print(recommendations.to_string(index=False))

                user_results = recommendations.copy()
                user_results["tested_user_id"] = user_id

                all_results.append(user_results)

            else:
                print(recommendations)
                print(
                    "Inspect the recommender return format "
                    "before saving these results."
                )

        except Exception as error:

            print(f"Error for user {user_id}: {error}")

    # Save combined results if DataFrame outputs were returned.
    if all_results:

        final_results = pd.concat(
            all_results,
            ignore_index=True
        )

        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        final_results.to_csv(
            OUTPUT_FILE,
            index=False
        )

        print("\nTesting results saved to:")
        print(OUTPUT_FILE)

    print("\nRecommendation testing completed.")


if __name__ == "__main__":
    main()
