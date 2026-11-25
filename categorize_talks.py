import pandas as pd
import numpy as np
import re

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# 1. CONFIGURATION
# ==========================================

INPUT_FILE = "ted_main_v2.csv"
OUTPUT_FILE = "ted_talks_categorized.csv"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading dataset...")

df = pd.read_csv(INPUT_FILE)

print("Dataset loaded:", df.shape)


# ==========================================
# 2. CATEGORIES
# ==========================================

categories = {

    "AI & Machine Learning":
        "Artificial intelligence, machine learning, deep learning, generative AI, robotics, neural networks, computer vision and intelligent automation.",

    "Finance & Economics":
        "Money, finance, economics, investment, banking, business, entrepreneurship, startups, financial markets and economic development.",

    "Science & Research":
        "Physics, chemistry, biology, astronomy, mathematics, geology, scientific discoveries, fossils, evolution, space exploration and scientific research.",

    "Health & Medicine":
        "Healthcare, medicine, diseases, cancer, medical research, human body, nutrition, fitness, mental health and physical wellness.",

    "Psychology & Human Behavior":
        "Psychology, emotions, human behavior, relationships, memory, personality, habits, motivation, decision making and cognitive science.",

    "Education & Learning":
        "Education, teaching, schools, universities, students, literacy, learning methods and educational development.",

    "Environment & Climate":
        "Climate change, global warming, pollution, forests, oceans, biodiversity, wildlife, ecosystems, sustainability and conservation.",

    "Society & Culture":
        "Society, culture, history, mythology, religion, politics, democracy, human rights, inequality, communities and social issues.",

    "Technology & Innovation":
        "Computers, internet, software, engineering, electronics, cybersecurity, digital technology and technological innovation.",

    "Art, Creativity & Design":
        "Art, music, painting, sculpture, architecture, photography, fashion, film, dance, design and creative expression."
}


# ==========================================
# 3. KEYWORD RULES
# ==========================================

keywords = {

    "AI & Machine Learning": [
        "artificial intelligence", "machine learning",
        "deep learning", "generative ai", "neural network",
        "computer vision", "natural language processing",
        "robotics", "chatbot", "large language model"
    ],

    "Finance & Economics": [
        "finance", "economics", "investment",
        "financial markets", "cryptocurrency",
        "capitalism", "entrepreneurship", "startup",
        "banking", "economic development", "stock market",
        "farmers", "agricultural policy"
    ],

    "Science & Research": [
        "physics", "chemistry", "biology",
        "astronomy", "mathematics", "volcano",
        "fossil", "evolution", "archaeology",
        "spinosaurus", "quantum", "genetics",
        "microbiology", "scientific discovery",
        "human origins", "paleontology",
        "turbulence", "ancient humans"
    ],

    "Health & Medicine": [
        "healthcare", "medicine", "medical",
        "disease", "cancer", "depression",
        "ptsd", "mental health", "human body",
        "digestion", "gut health", "heartburn",
        "nutrition", "exercise", "adhd",
        "virus", "drug discovery", "fitness"
    ],

    "Psychology & Human Behavior": [
        "psychology", "human behavior",
        "emotions", "relationships", "memory",
        "personality", "motivation", "decision making",
        "self esteem", "stress", "anxiety",
        "happiness", "brain", "perception",
        "cognitive", "identity"
    ],

    "Education & Learning": [
        "education", "teaching", "learning",
        "school", "university", "students",
        "teachers", "literacy", "classroom",
        "curriculum", "educational"
    ],

    "Environment & Climate": [
        "climate change", "global warming",
        "environment", "pollution", "biodiversity",
        "sustainability", "oceans", "wildlife",
        "conservation", "forests", "ecosystem",
        "carnivorous plants", "extinction",
        "renewable energy", "deforestation"
    ],

    "Society & Culture": [
        "society", "culture", "politics",
        "democracy", "human rights", "inequality",
        "racism", "immigration", "refugee",
        "mythology", "ancient world", "religion",
        "government", "brexit", "social change",
        "systemic racism", "nuclear weapons",
        "gender roles", "justice system",
        "human rights", "civilization",
        "fashion industry"
    ],

    "Technology & Innovation": [
        "technology", "internet", "computer",
        "software", "engineering", "innovation",
        "cybersecurity", "virtual reality",
        "quantum computing", "blockchain",
        "search engine", "social media",
        "digital technology", "video game"
    ],

    "Art, Creativity & Design": [
        "art", "artist", "music", "painting",
        "architecture", "photography", "sculpture",
        "dance", "ballroom dance", "fashion",
        "creative expression", "graphic design",
        "film", "drawing", "visual arts"
    ]
}


# ==========================================
# 4. GENERIC TAGS TO IGNORE
# ==========================================

generic_tags = {
    "ted-ed",
    "tedx",
    "animation",
    "personal growth",
    "humanity",
    "future",
    "adventure",
    "exploration",
    "global issues",
    "talks",
    "entertainment"
}


# ==========================================
# 5. TEXT CLEANING
# ==========================================

def clean_text(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def get_tags(tags):

    if pd.isna(tags):
        return []

    return [
        clean_text(tag)
        for tag in str(tags).split(",")
        if clean_text(tag) not in generic_tags
    ]


# ==========================================
# 6. PREPARE DATA
# ==========================================

print("\nPreparing text...")

df["title_clean"] = df["title"].apply(clean_text)

df["description_clean"] = df["about_talk"].apply(clean_text)

df["tags_clean"] = df["tags"].apply(get_tags)

# Limit text length to avoid unnecessary processing
df["classification_text"] = (
    df["title_clean"] + ". " +
    df["description_clean"].str[:1800]
)


# ==========================================
# 7. LOAD BERT
# ==========================================

print("\nLoading BERT model...")

model = SentenceTransformer(MODEL_NAME)


# ==========================================
# 8. CATEGORY EMBEDDINGS
# ==========================================

print("\nCreating category embeddings...")

category_names = list(categories.keys())

category_descriptions = list(categories.values())

category_embeddings = model.encode(
    category_descriptions,
    convert_to_numpy=True,
    normalize_embeddings=True
)


# ==========================================
# 9. TALK EMBEDDINGS
# ==========================================

print("\nGenerating TED Talk embeddings...")

talk_embeddings = model.encode(
    df["classification_text"].tolist(),
    convert_to_numpy=True,
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
)


# ==========================================
# 10. SEMANTIC SIMILARITY
# ==========================================

print("\nCalculating similarities...")

similarity_matrix = cosine_similarity(
    talk_embeddings,
    category_embeddings
)


# ==========================================
# 11. KEYWORD MATCHING
# ==========================================

def keyword_bonus(text, tag_list, category):

    score = 0

    title = text["title_clean"]

    description = text["description_clean"]

    category_keywords = keywords[category]

    for word in category_keywords:

        # Strong evidence from title
        if word in title.split():
            score += 0.16

        elif re.search(
            r"(?<!\w)" + re.escape(word) + r"(?!\w)",
            title
        ):
            score += 0.16

        # Supporting evidence from description
        elif re.search(
            r"(?<!\w)" + re.escape(word) + r"(?!\w)",
            description
        ):
            score += 0.07

        # Supporting evidence from TED tags
        elif any(
            word in tag for tag in tag_list
        ):
            score += 0.10

    return min(score, 0.30)


# ==========================================
# 12. CLASSIFICATION
# ==========================================

def classify_talk(index, row):

    scores = similarity_matrix[index].copy()

    for i, category in enumerate(category_names):

        bonus = keyword_bonus(
            row,
            row["tags_clean"],
            category
        )

        scores[i] += bonus

    ranked = np.argsort(scores)[::-1]

    best_index = ranked[0]

    best_score = float(scores[best_index])

    best_category = category_names[best_index]

    # Reserve Other for genuinely weak matches
    if best_score < 0.20:

        return "Other", round(best_score, 4)

    selected = [best_category]

    # Optional second category
    second_index = ranked[1]

    second_score = float(scores[second_index])

    if (
        second_score >= 0.30
        and second_score >= best_score * 0.88
    ):

        selected.append(category_names[second_index])

    return " | ".join(selected), round(best_score, 4)


# ==========================================
# 13. CLASSIFY ALL TALKS
# ==========================================

print("\nClassifying TED Talks...")

results = []

for index, row in df.iterrows():

    category, score = classify_talk(index, row)

    results.append({
        "categories": category,
        "classification_score": score
    })


df["categories"] = [
    result["categories"] for result in results
]

df["classification_score"] = [
    result["classification_score"] for result in results
]


# ==========================================
# 14. CATEGORY COUNTS
# ==========================================

print("\n================================")
print("CLASSIFICATION COMPLETED")
print("================================")

print("Total TED Talks:", len(df))

print("\nCATEGORY COUNTS:")

for category in category_names:

    count = sum(
        category in str(value).split(" | ")
        for value in df["categories"]
    )

    print(f"{category}: {count}")


other_count = (df["categories"] == "Other").sum()

print(f"Other: {other_count}")


# ==========================================
# 15. SAMPLE RESULTS
# ==========================================

print("\nSAMPLE CLASSIFICATIONS:")

print(
    df[
        [
            "title",
            "tags",
            "categories",
            "classification_score"
        ]
    ].sample(
        min(30, len(df)),
        random_state=42
    ).to_string(index=False)
)


# ==========================================
# 16. SAVE CSV
# ==========================================

# Remove temporary columns
df.drop(
    columns=[
        "title_clean",
        "description_clean",
        "tags_clean",
        "classification_text"
    ],
    inplace=True
)

df.to_csv(OUTPUT_FILE, index=False)

print("\nSaved successfully:", OUTPUT_FILE)