
from sklearn.feature_extraction.text import TfidfVectorizer

# Sample documents
documents = [
    "artificial intelligence machine learning",
    "machine learning healthcare",
    "climate change environment"
]

# Create TF-IDF vectorizer
vectorizer = TfidfVectorizer()

# Convert text into TF-IDF matrix
tfidf_matrix = vectorizer.fit_transform(documents)

# Display vocabulary
print("Vocabulary:")
print(vectorizer.get_feature_names_out())

# Display TF-IDF matrix
print("\nTF-IDF Matrix:")
print(tfidf_matrix.toarray())

# Display matrix shape
print("\nMatrix Shape:")
print(tfidf_matrix.shape)
