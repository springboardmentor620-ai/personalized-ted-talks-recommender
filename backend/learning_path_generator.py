import pandas as pd
import re
from pathlib import Path

from user_profile import get_user_profile
from interaction_tracker import get_user_interactions
from recommender import search_talks


# ==========================================
# 1. DATASET CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR.parent / "ted_talks_categorized.csv"

ted_data = pd.read_csv(DATASET_PATH)

for column in ["title", "tags", "categories", "about_talk"]:

    if column not in ted_data.columns:
        ted_data[column] = ""

    ted_data[column] = (
        ted_data[column]
        .fillna("")
        .astype(str)
    )

ted_data["normalized_title"] = (
    ted_data["title"].str.strip().str.lower()
)


# ==========================================
# 2. LEARNING ROADMAPS
# ==========================================

LEARNING_ROADMAPS = {

    "artificial intelligence": [
        "Introduction to Artificial Intelligence",
        "Python for Artificial Intelligence",
        "Machine Learning Fundamentals",
        "Neural Networks",
        "Deep Learning",
        "Natural Language Processing",
        "Generative AI and Large Language Models",
        "Real-world AI Applications"
    ],

    "machine learning": [
        "Introduction to Machine Learning",
        "Python and Data Analysis",
        "Data Preprocessing and Feature Engineering",
        "Supervised Learning",
        "Unsupervised Learning",
        "Model Evaluation and Optimization",
        "Advanced Machine Learning Applications"
    ],

    "data science": [
        "Introduction to Data Science",
        "Python Programming",
        "Statistics and Mathematics",
        "Data Analysis and Visualization",
        "Data Preprocessing",
        "Machine Learning",
        "Real-world Data Science Projects"
    ],

    "deep learning": [
        "Introduction to Deep Learning",
        "Neural Network Fundamentals",
        "Activation Functions and Backpropagation",
        "Convolutional Neural Networks",
        "Recurrent Neural Networks",
        "Transfer Learning",
        "Advanced Deep Learning Applications"
    ],

    "python": [
        "Python Programming", "Python Data Structures", "Functions and Modules",
        "Object-Oriented Programming", "File Handling and Exceptions", "Python Projects"
    ],

    "programming": [
        "Programming Fundamentals",
        "Python Programming",
        "Data Structures and Algorithms",
        "Object-Oriented Programming",
        "Database Fundamentals",
        "Software Development",
        "Real-world Programming Projects"
    ],

    "technology": [
        "Introduction to Modern Technology",
        "Computer Science Fundamentals",
        "Artificial Intelligence",
        "Data and Cloud Computing",
        "Cybersecurity Fundamentals",
        "Emerging Technologies",
        "Real-world Technology Applications"
    ],

    "business": [
        "Business Fundamentals",
        "Understanding Markets",
        "Business Strategy",
        "Financial Management",
        "Marketing and Communication",
        "Entrepreneurship",
        "Business Innovation"
    ],

    "psychology": [
        "Introduction to Psychology",
        "Human Behavior",
        "Cognitive Psychology",
        "Emotional Intelligence",
        "Social Psychology",
        "Decision Making",
        "Applied Psychology"
    ]
}


# ==========================================
# 3. DETERMINE LEARNING ROADMAP
# ==========================================

def get_learning_roadmap(learning_goal, preferred_topics):

    goal = str(learning_goal).strip().lower()

    # Prioritize the actual learning goal
    for keyword, roadmap in LEARNING_ROADMAPS.items():

        if keyword == goal:
            return roadmap.copy()

    # Check whether the goal contains a known category
    for keyword, roadmap in LEARNING_ROADMAPS.items():

        if keyword in goal:
            return roadmap.copy()

    # Check preferred topics only if goal is not matched
    combined_topics = " ".join(
        str(topic).lower()
        for topic in preferred_topics
    )

    for keyword, roadmap in LEARNING_ROADMAPS.items():

        if keyword in combined_topics:
            return roadmap.copy()

    return [
        f"Introduction to {learning_goal}",
        f"Fundamentals of {learning_goal}",
        f"Understanding Key Concepts in {learning_goal}",
        f"Intermediate {learning_goal}",
        f"Advanced {learning_goal}",
        f"Practical Applications of {learning_goal}",
        f"Real-world Projects in {learning_goal}"
    ]


# ==========================================
# 4. DETERMINE STARTING STAGE
# ==========================================

def get_starting_stage(skill_level):

    level = str(skill_level).strip().lower()

    if level in ["beginner", "novice"]:
        return 0

    if level in ["intermediate", "medium"]:
        return 2

    if level in ["advanced", "expert"]:
        return 4

    return 0


# ==========================================
# 5. TOPIC-SPECIFIC KEYWORDS
# ==========================================

TOPIC_KEYWORDS = {

    "introduction to artificial intelligence": [
        "artificial intelligence",
        "intelligent machines",
        "AI systems",
        "machine intelligence"
    ],

    "python for artificial intelligence": [
        "python",
        "programming",
        "coding",
        "python programming",
        "computer programming"
    ],

    "machine learning fundamentals": [
        "machine learning",
        "ML",
        "algorithms",
        "training data",
        "predictive models",
        "supervised learning",
        "unsupervised learning"
    ],

    "neural networks": [
        "neural network",
        "neurons",
        "perceptron",
        "artificial neurons",
        "deep neural networks"
    ],

    "deep learning": [
        "deep learning",
        "neural networks",
        "convolutional neural networks",
        "CNN",
        "recurrent neural networks",
        "RNN",
        "deep neural network"
    ],

    "natural language processing": [
        "natural language processing",
        "NLP",
        "language models",
        "text processing",
        "speech recognition",
        "machine translation",
        "computational linguistics"
    ],

    "generative ai and large language models": [
        "generative AI",
        "large language models",
        "LLM",
        "GPT",
        "ChatGPT",
        "generative models",
        "AI generated"
    ],

    "real-world ai applications": [
        "artificial intelligence",
        "AI applications",
        "AI technology",
        "machine learning",
        "intelligent systems",
        "automation"
    ],

    "python programming": [
        "python",
        "programming",
        "coding",
        "software development"
    ],

    "data analysis and visualization": [
        "data analysis",
        "data visualization",
        "data science",
        "statistics",
        "data analytics",
        "big data"
    ],

    "data preprocessing": [
        "data preprocessing",
        "data cleaning",
        "data preparation",
        "feature engineering",
        "data transformation"
    ],

    "statistics and mathematics": [
        "statistics",
        "mathematics",
        "probability",
        "mathematical models",
        "data analysis"
    ],

    "convolutional neural networks": [
        "convolutional neural networks",
        "CNN",
        "computer vision",
        "image recognition",
        "image classification"
    ],

    "recurrent neural networks": [
        "recurrent neural networks",
        "RNN",
        "sequence models",
        "sequential data",
        "time series"
    ],

    "transfer learning": [
        "transfer learning",
        "pretrained models",
        "deep learning",
        "machine learning"
    ]
}

TOPIC_KEYWORDS.update({
    "python for artificial intelligence": [
        "python programming",
        "python language",
        "python code"
    ],
    "machine learning fundamentals": [
        "machine learning",
        "supervised learning",
        "unsupervised learning",
        "predictive models",
        "training data"
    ],
    "neural networks": [
        "neural networks",
        "neural network",
        "artificial neurons",
        "perceptron"
    ],
    "deep learning": [
        "deep learning",
        "deep neural networks",
        "convolutional neural networks",
        "recurrent neural networks"
    ],
    "natural language processing": [
        "natural language processing",
        "speech recognition",
        "machine translation",
        "computational linguistics"
    ],
    "generative ai and large language models": [
        "generative ai",
        "large language models",
        "generative models",
        "chatgpt",
        "GPT"
    ]
})

# ==========================================
# 6. PRACTICAL LEARNING RESOURCES
# ==========================================

LEARNING_RESOURCES = {

    # 1. Artificial Intelligence
    "introduction to artificial intelligence": [
        {
            "name": "Elements of AI",
            "type": "Free Course",
            "url": "https://www.elementsofai.com/",
            "description": "Learn AI fundamentals and basic concepts."
        }
    ],

    # 2. Python
    "python for artificial intelligence": [
        {
            "name": "Python Official Tutorial",
            "type": "Documentation",
            "url": "https://docs.python.org/3/tutorial/",
            "description": "Learn Python syntax, functions, classes and data structures."
        },
        {
            "name": "Kaggle Python",
            "type": "Interactive Course",
            "url": "https://www.kaggle.com/learn/python",
            "description": "Practice Python through interactive exercises."
        }
    ],

    "python programming": [
        {
            "name": "Kaggle Python",
            "type": "Interactive Course",
            "url": "https://www.kaggle.com/learn/python",
            "description": "Practice Python programming."
        },
        {
            "name": "Python Official Tutorial",
            "type": "Documentation",
            "url": "https://docs.python.org/3/tutorial/",
            "description": "Learn Python programming fundamentals."
        }
    ],

    # 3. Machine Learning
    "machine learning fundamentals": [
        {
            "name": "Google Machine Learning Crash Course",
            "type": "Free Course",
            "url": "https://developers.google.com/machine-learning/crash-course",
            "description": "Learn regression, classification and machine learning fundamentals."
        }
    ],

    "supervised learning": [
        {
            "name": "Kaggle Intro to Machine Learning",
            "type": "Interactive Course",
            "url": "https://www.kaggle.com/learn/intro-to-machine-learning",
            "description": "Learn regression and classification."
        },
        {
            "name": "Google Machine Learning Crash Course",
            "type": "Free Course",
            "url": "https://developers.google.com/machine-learning/crash-course",
            "description": "Study supervised machine learning algorithms."
        }
    ],

    "unsupervised learning": [
        {
            "name": "Scikit-learn Clustering Guide",
            "type": "Documentation",
            "url": "https://scikit-learn.org/stable/modules/clustering.html",
            "description": "Learn clustering and unsupervised learning algorithms."
        }
    ],

    # 4. Neural Networks and Deep Learning
    "neural networks": [
        {
            "name": "3Blue1Brown Neural Networks",
            "type": "Video Course",
            "url": "https://www.3blue1brown.com/topics/neural-networks",
            "description": "Understand neural networks and backpropagation visually."
        }
    ],

    "deep learning": [
        {
            "name": "fast.ai Practical Deep Learning",
            "type": "Free Course",
            "url": "https://course.fast.ai/",
            "description": "Learn deep learning through practical projects."
        }
    ],

    # 5. Natural Language Processing
    "natural language processing": [
        {
            "name": "Hugging Face NLP Course",
            "type": "Free Course",
            "url": "https://huggingface.co/learn/nlp-course",
            "description": "Learn Transformers, tokenization and NLP applications."
        }
    ],

    # 6. Generative AI
    "generative ai and large language models": [
        {
            "name": "Hugging Face LLM Course",
            "type": "Free Course",
            "url": "https://huggingface.co/learn/llm-course",
            "description": "Learn large language models and modern NLP techniques."
        }
    ],

    # 7. Real-world AI Applications
    "real-world ai applications": [
        {
            "name": "Kaggle Learn",
            "type": "Practical Learning",
            "url": "https://www.kaggle.com/learn",
            "description": "Practice machine learning and data science projects."
        }
    ],

    # 8. Data Analysis
    "data analysis and visualization": [
        {
            "name": "Kaggle Data Visualization",
            "type": "Interactive Course",
            "url": "https://www.kaggle.com/learn/data-visualization",
            "description": "Learn data visualization and analysis."
        }
    ],

    # 9. Data Preprocessing
    "data preprocessing": [
        {
            "name": "Kaggle Data Cleaning",
            "type": "Interactive Course",
            "url": "https://www.kaggle.com/learn/data-cleaning",
            "description": "Practice cleaning and preparing datasets."
        }
    ],

    "data preprocessing and feature engineering": [
        {
            "name": "Kaggle Data Cleaning",
            "type": "Interactive Course",
            "url": "https://www.kaggle.com/learn/data-cleaning",
            "description": "Learn data cleaning and handling missing values."
        },
        {
            "name": "Kaggle Feature Engineering",
            "type": "Interactive Course",
            "url": "https://www.kaggle.com/learn/feature-engineering",
            "description": "Learn feature creation and feature engineering."
        }
    ],

    # 10. Model Evaluation
    "model evaluation and optimization": [
        {
            "name": "Scikit-learn Model Evaluation",
            "type": "Documentation",
            "url": "https://scikit-learn.org/stable/modules/model_evaluation.html",
            "description": "Learn classification metrics, regression metrics and model evaluation."
        },
        {
            "name": "Google Machine Learning Crash Course",
            "type": "Free Course",
            "url": "https://developers.google.com/machine-learning/crash-course",
            "description": "Study model performance, validation and optimization."
        }
    ],

    # 11. Advanced Machine Learning
    "advanced machine learning applications": [
        {
            "name": "fast.ai Practical Deep Learning",
            "type": "Free Course",
            "url": "https://course.fast.ai/",
            "description": "Explore practical machine learning and deep learning applications."
        },
        {
            "name": "Kaggle Learn",
            "type": "Practical Learning",
            "url": "https://www.kaggle.com/learn",
            "description": "Build practical machine learning projects."
        }
    ]
}

# ==========================================
# 7. GET LEARNING RESOURCES
# ==========================================
def get_learning_resources(topic):

    if not topic:
        return []

    topic_lower = str(topic).strip().lower()

    # Exact topic matching
    if topic_lower in LEARNING_RESOURCES:
        return LEARNING_RESOURCES[topic_lower]

    # Topic aliases
    topic_aliases = {
        "artificial intelligence": "introduction to artificial intelligence",
        "ai fundamentals": "introduction to artificial intelligence",

        "python": "python programming",
        "programming": "python programming",

        "machine learning": "machine learning fundamentals",

        "supervised learning": "supervised learning",
        "unsupervised learning": "unsupervised learning",

        "neural network": "neural networks",
        "deep learning": "deep learning",

        "nlp": "natural language processing",
        "transformers": "natural language processing",

        "generative ai": "generative ai and large language models",
        "large language models": "generative ai and large language models",

        "data visualization": "data analysis and visualization",
        "data analysis": "data analysis and visualization",

        "data cleaning": "data preprocessing",
        "feature engineering": "data preprocessing and feature engineering",

        "model evaluation": "model evaluation and optimization",

        "advanced machine learning applications": "advanced machine learning applications"
    }

    # Match exact aliases first
    if topic_lower in topic_aliases:
        resource_key = topic_aliases[topic_lower]
        return LEARNING_RESOURCES.get(resource_key, [])

    # Match partial aliases
    for keyword, resource_key in topic_aliases.items():

        if keyword in topic_lower:
            return LEARNING_RESOURCES.get(resource_key, [])

    return []

def find_relevant_talks(topic, completed_titles, limit=3):

    # ==========================================
    # 1. SEARCH USING HYBRID V2
    # ==========================================

    candidates = search_talks(topic, n=len(ted_data))

    if candidates is None or candidates.empty:
        return []

    candidates = candidates.copy()

    # ==========================================
    # 2. NORMALIZE TITLES
    # ==========================================

    candidates["normalized_title"] = (
        candidates["title"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # ==========================================
    # 3. REMOVE COMPLETED TALKS
    # ==========================================

    completed = {
        str(title).strip().lower()
        for title in completed_titles
    }

    candidates = candidates[
        ~candidates["normalized_title"].isin(completed)
    ].copy()

    if candidates.empty:
        return []

    # ==========================================
    # 4. RESTORE TED METADATA
    # ==========================================

    metadata = (
        ted_data.drop_duplicates("normalized_title")
        .set_index("normalized_title")
    )

    for column in ["categories", "tags", "about_talk"]:

        if column in metadata.columns:

            if column not in candidates.columns:

                candidates[column] = candidates["normalized_title"].map(
                    metadata[column]
                )

            else:

                candidates[column] = candidates[column].fillna(
                    candidates["normalized_title"].map(metadata[column])
                )

    # ==========================================
    # 5. PREPARE TEXT DATA
    # ==========================================

    for column in ["title", "tags", "categories", "about_talk"]:

        if column not in candidates.columns:
            candidates[column] = ""

        candidates[column] = (
            candidates[column]
            .fillna("")
            .astype(str)
            .str.lower()
        )

    topic_key = str(topic).strip().lower()

    # ==========================================
    # 6. TOPIC-SPECIFIC KEYWORDS
    # ==========================================

    STAGE_TOPIC_KEYWORDS = {

        "introduction to machine learning": [
            "machine learning",
            "machine learning algorithms",
            "supervised learning",
            "unsupervised learning",
            "predictive models"
        ],

        "python and data analysis": [
            "python programming",
            "data analysis",
            "data visualization",
            "pandas",
            "numpy"
        ],

        "data preprocessing and feature engineering": [
            "data preprocessing",
            "feature engineering",
            "data cleaning",
            "missing values",
            "data transformation"
        ],

        "supervised learning": [
            "supervised learning",
            "classification",
            "regression",
            "decision trees",
            "support vector machines"
        ],

        "unsupervised learning": [
            "unsupervised learning",
            "clustering",
            "k-means",
            "dimensionality reduction",
            "principal component analysis"
        ],

        "model evaluation and optimization": [
            "model evaluation",
            "cross validation",
            "hyperparameter tuning",
            "precision and recall",
            "model optimization"
        ],

        "advanced machine learning applications": [
            "machine learning applications",
            "deep learning",
            "neural networks",
            "artificial intelligence",
            "predictive modeling"
        ]
    }

    if topic_key in STAGE_TOPIC_KEYWORDS:

        keywords = STAGE_TOPIC_KEYWORDS[topic_key]

    else:

        keywords = TOPIC_KEYWORDS.get(
            topic_key,
            topic_key.split()
        )

    # ==========================================
    # 7. REMOVE GENERIC KEYWORDS
    # ==========================================

    STOPWORDS = {
        "to", "and", "the", "of", "in", "for",
        "a", "an", "with", "on", "by",
        "learning", "introduction", "fundamentals"
    }

    keywords = [
        keyword.lower().strip()
        for keyword in keywords
        if keyword.lower().strip()
        and (
            " " in keyword.strip()
            or keyword.lower().strip() not in STOPWORDS
        )
    ]

    # ==========================================
    # 8. CALCULATE TOPIC RELEVANCE
    # ==========================================

    def calculate_relevance(row):

        title = row["title"]
        tags = row["tags"]
        description = row["about_talk"]
        categories = row["categories"]

        title_score = 0
        description_score = 0
        tags_score = 0
        category_score = 0

        matched = []

        for keyword in keywords:

            keyword = keyword.lower().strip()

            if not keyword:
                continue

            # Exact word matching for short keywords
            if len(keyword) <= 3:

                pattern = r"\b" + re.escape(keyword) + r"\b"

                title_match = bool(re.search(pattern, title))
                description_match = bool(
                    re.search(pattern, description)
                )
                tags_match = bool(re.search(pattern, tags))
                category_match = bool(
                    re.search(pattern, categories)
                )

            else:

                title_match = keyword in title
                description_match = keyword in description
                tags_match = keyword in tags
                category_match = keyword in categories

            # Give priority to title matches
            if title_match:

                title_score += 10
                matched.append(keyword)

            elif description_match:

                description_score += 5
                matched.append(keyword)

            elif tags_match:

                tags_score += 2

            elif category_match:

                category_score += 1

        total_score = (
            title_score
            + description_score
            + tags_score
            + category_score
        )

        return pd.Series({

            "topic_relevance": total_score,

            "title_score": title_score,

            "description_score": description_score,

            "matched_keywords": list(set(matched))

        })

    # ==========================================
    # 9. APPLY RELEVANCE SCORING
    # ==========================================

    relevance = candidates.apply(
        calculate_relevance,
        axis=1
    )

    candidates["topic_relevance"] = relevance["topic_relevance"]

    candidates["title_score"] = relevance["title_score"]

    candidates["description_score"] = relevance["description_score"]

    candidates["matched_keywords"] = relevance["matched_keywords"]

    # ==========================================
    # 10. FILTER IRRELEVANT TALKS
    # ==========================================

    candidates = candidates[
        (candidates["topic_relevance"] >= 5)
        &
        (
            (candidates["title_score"] > 0)
            |
            (candidates["description_score"] >= 5)
        )
    ].copy()

    if candidates.empty:
        return []

    # ==========================================
    # 11. CONVERT SIMILARITY SCORES
    # ==========================================

    candidates["similarity_score"] = pd.to_numeric(
        candidates["similarity_score"],
        errors="coerce"
    ).fillna(0)

    # ==========================================
    # 12. COMBINE HYBRID V2 + RELEVANCE
    # ==========================================

    candidates["final_score"] = (
        candidates["similarity_score"]
        + candidates["topic_relevance"] * 0.02
    )

    candidates = candidates.sort_values(
        "final_score",
        ascending=False
    )

    # ==========================================
    # 13. GENERATE FINAL RECOMMENDATIONS
    # ==========================================

    results = []

    for _, row in candidates.head(limit).iterrows():

        results.append({

            "title": row["title"],

            "speaker": row.get("speaker_name", ""),

            "link": row.get("Link", ""),

            "categories": row["categories"],

            "tags": row["tags"],

            "similarity_score": round(
                float(row["similarity_score"]), 4
            ),

            "topic_relevance_score": int(
                row["topic_relevance"]
            ),

            "matched_keywords": row["matched_keywords"]

        })

    return results

# ==========================================
# 9. GENERATE PERSONALIZED LEARNING PATH
# ==========================================

def generate_learning_path(user_id, topic_override=None):

    profile = get_user_profile(user_id)

    if not profile:

        return {
            "status": "error",
            "message": "User profile not found"
        }

    learning_goal = topic_override or profile.get("learning_goal") or "Technology"

    preferred_topics = profile.get("preferred_topics", [])

    if not isinstance(preferred_topics, list):
        preferred_topics = []

    skill_level = profile.get("skill_level", "Beginner")

    try:
        daily_minutes = int(
            profile.get("daily_learning_minutes", 30)
        )
    except (TypeError, ValueError):
        daily_minutes = 30

    if daily_minutes <= 0:
        daily_minutes = 30

    # Get roadmap
    roadmap = get_learning_roadmap(
        learning_goal,
        [] if topic_override else preferred_topics
    )

    starting_stage = get_starting_stage(skill_level)

    selected_roadmap = roadmap[starting_stage:]

    if not selected_roadmap:
        selected_roadmap = roadmap

    # Get completed talks
    interactions = get_user_interactions(user_id)

    completed_titles = {
        str(item["talk_title"]).strip().lower()
        for item in interactions
        if item["interaction_type"] == "completed"
    }

    # Generate learning stages
    learning_stages = []

    # Prevent repeated recommendations across stages
    used_titles = set(completed_titles)

    for index, topic in enumerate(selected_roadmap, start=1):

        talks = find_relevant_talks(
            topic,
            used_titles,
            limit=3
        )

        # Track recommended talks
        for talk in talks:
            used_titles.add(
                talk["title"].strip().lower()
            )

        # Get practical resources
        resources = get_learning_resources(topic)

        # Add learning stage
        learning_stages.append({

            "stage": index,

            "topic": topic,

            "level": skill_level,

            "estimated_days": max(
                1,
                round(7 * 30 / daily_minutes)
            ),

            "daily_learning_minutes": daily_minutes,

            "recommended_talks": talks,

            "total_talks": len(talks),

            "learning_resources": resources,

            "practical_exercise": (
                f"Complete one practical exercise related to {topic} "
                "and document what you learned."
            )

        })

    total_stages = len(learning_stages)

    total_estimated_days = sum(
        stage["estimated_days"]
        for stage in learning_stages
    )

    return {

        "status": "success",

        "user_id": user_id,

        "learning_goal": learning_goal,

        "preferred_topics": preferred_topics,

        "skill_level": skill_level,

        "daily_learning_minutes": daily_minutes,

        "total_stages": total_stages,

        "estimated_completion_days": total_estimated_days,

        "learning_path": learning_stages

    }


# ==========================================
# 10. MODULE TEST
# ==========================================

if __name__ == "__main__":

    test_user_id = "javeed_test_001"

    result = generate_learning_path(test_user_id)

    print("\n========== PERSONALIZED LEARNING PATH ==========")

    if result["status"] != "success":

        print(result["message"])

    else:

        print("Learning Goal:", result["learning_goal"])
        print("Skill Level:", result["skill_level"])
        print("Total Stages:", result["total_stages"])
        print(
            "Estimated Days:",
            result["estimated_completion_days"]
        )

        for stage in result["learning_path"]:

            print("\n" + "=" * 60)

            print(
                f"STAGE {stage['stage']}: {stage['topic']}"
            )

            print("\nRECOMMENDED TED TALKS:")

            if stage["recommended_talks"]:

                for talk in stage["recommended_talks"]:

                    print("-", talk["title"])
                    print("  Speaker:", talk["speaker"])
                    print("  Relevance:", talk["topic_relevance_score"])

            else:

                print("No suitable TED Talks found.")

            print("\nLEARNING RESOURCES:")

            if stage["learning_resources"]:

                for resource in stage["learning_resources"]:

                    print("-", resource["name"])
                    print("  Type:", resource["type"])
                    print("  URL:", resource["url"])

            else:

                print("No additional resources configured.")

            print("\nPRACTICAL EXERCISE:")
            print(stage["practical_exercise"])

    print("\nLEARNING PATH TEST COMPLETED!")