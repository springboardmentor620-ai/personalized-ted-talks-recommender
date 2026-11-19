
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

documents = [
    "artificial intelligence machine learning",
    "machine learning healthcare",
    "climate change environment"
]

talk_titles = [
    "Artificial Intelligence",
    "Machine Learning in Healthcare",
    "Climate Change"
]

# Convert text into TF-IDF vectors
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(documents)

# Calculate similarity
similarity_matrix = cosine_similarity(tfidf_matrix)

# Recommendation function
def recommend_talks(talk_index):

    similarity_scores = list(
        enumerate(similarity_matrix[talk_index])
    )

    # Sort by similarity score, highest first
    similarity_scores = sorted(
        similarity_scores,
        key=lambda x: x[1],
        reverse=True
    )

    print("\nRecommendations for:",
          talk_titles[talk_index])

    # Exclude the selected talk itself
    count = 0

    for index, score in similarity_scores:
        if index != talk_index:
            print(talk_titles[index],
                  "-> Similarity:", round(score, 3))
            count += 1

            if count == 2:
                break


# Test recommendation
recommend_talks(0)
