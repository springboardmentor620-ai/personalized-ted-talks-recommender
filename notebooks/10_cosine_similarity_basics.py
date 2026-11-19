
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Sample TED talk descriptions
documents = [
    "artificial intelligence machine learning",
    "machine learning healthcare",
    "climate change environment"
]

# Convert text into TF-IDF vectors
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(documents)

# Calculate cosine similarity
similarity_matrix = cosine_similarity(tfidf_matrix)

print("Cosine Similarity Matrix:")
print(similarity_matrix)

print("\nSimilarity between Talk 1 and Talk 2:")
print(similarity_matrix[0][1])

print("\nSimilarity between Talk 1 and Talk 3:")
print(similarity_matrix[0][2])
