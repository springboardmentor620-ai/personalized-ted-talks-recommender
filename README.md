# Personalized TED Talks Recommendation System Using Machine Learning

## 1. Project Overview

The **Personalized TED Talks Recommendation System** is a machine learning project that aims to recommend TED Talks to users based on the content and topics of talks they may be interested in.

TED Talks cover a wide range of subjects, including technology, science, education, psychology, business, creativity, and personal development. Finding relevant talks among thousands of available talks can be challenging.

This project uses Natural Language Processing (NLP) and machine learning techniques to analyze TED Talk titles, descriptions, tags, and transcripts and recommend similar talks based on content similarity.

The current implementation focuses on a **Content-Based Filtering Recommendation System**. Future development may include collaborative filtering and hybrid recommendations when user interaction data becomes available.

## 2. Project Objectives

- Analyze and preprocess TED Talk datasets.
- Explore TED Talk metadata and transcript information.
- Convert textual information into numerical features using TF-IDF vectorization.
- Calculate similarity between TED Talks using cosine similarity.
- Build a content-based recommendation engine.
- Develop a train-test workflow for generating recommendations.
- Save trained vectorizers, similarity matrices, and other model components for future use.
- Develop the system further for personalized recommendations.

## 3. Technologies and Libraries Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data loading and preprocessing |
| NumPy | Numerical operations |
| Scikit-learn | TF-IDF vectorization, cosine similarity, and train-test splitting |
| Matplotlib | Data visualization |
| Joblib / Pickle | Saving and loading model components |
| Jupyter Notebook | Model development and experimentation |
| VS Code | Development environment |
| Git and GitHub | Version control and project collaboration |

## 4. Dataset Description

The project uses TED Talk metadata and transcript datasets.

**Main dataset (`ted_main.csv`):**
- Talk title
- Description
- Speaker name
- Tags
- Duration
- Views
- Ratings
- Comments
- Other talk-related metadata

**Transcript dataset (`transcripts.csv`):**
- TED Talk transcript
- Talk URL

The main dataset contains 2,550 TED Talks. The transcript dataset contains 2,467 records before duplicate URL removal. After matching the datasets using their URLs, 2,464 talks have matching transcripts, while 86 talks do not have a matching transcript.

Missing transcript values are handled by filling them with empty strings so that the remaining talk information can still be used for recommendations.

## 5. Project Structure

```text
personalized-ted-talks-recommender/
│
├── data/
│   ├── ted_main.csv
│   ├── transcripts.csv
│   ├── ted_talks_clean.csv
│   ├── ted_talks_with_transcripts.csv
│   ├── talk_duration_distribution.png
│   ├── top_10_viewed_talks.png
│   └── top_10_similar_talks.png
│
├── models/
│   ├── tfidf_vectorizer.pkl
│   ├── similarity_matrix.pkl
│   ├── transcript_tfidf_vectorizer.pkl
│   ├── transcript_tfidf_matrix.pkl
│   ├── transcript_similarity_matrix.pkl
│   ├── train_test_tfidf_vectorizer.pkl
│   ├── train_tfidf_matrix.pkl
│   ├── test_tfidf_matrix.pkl
│   ├── test_train_similarity.pkl
│   ├── train_dataset.pkl
│   └── test_dataset.pkl
│
├── notebooks/
│   ├── 01_eda.ipynb
│   └── 02_recommendation_model.ipynb
│
├── README.md
└── requirements.txt
```

## 6. Project Implementation

### Milestone 1: Data Collection, Exploration and Preprocessing

- Loaded the TED Talk metadata and transcript datasets.
- Explored dataset dimensions, columns, and data types.
- Checked missing values and duplicate records.
- Handled missing values in the `speaker_occupation` column by replacing them with `"Unknown"`.
- Analyzed TED Talk duration, views, ratings, and other attributes.
- Explored transcript availability and matched transcripts with the main dataset using talk URLs.
- Created visualizations to understand the dataset.

### Milestone 2: Feature Engineering, Vectorization and Recommendation Engine

**A. Text Preprocessing**

Selected the following text features:
- Title
- Description
- Tags
- Transcript

Combined these fields into a single text column for each TED Talk.

**B. TF-IDF Vectorization**

Used Term Frequency-Inverse Document Frequency (TF-IDF) to convert textual information into numerical feature vectors.

The main TF-IDF configuration used in the train-test workflow is:

| Parameter | Value |
|---|---|
| stop_words | english |
| max_features | 10000 |
| ngram_range | (1, 2) |
| max_df | 0.95 |
| min_df | 2 |

Unigrams and bigrams are used to capture individual words and two-word phrases.

**C. Cosine Similarity**

Applied cosine similarity to measure the similarity between TED Talk feature vectors.

Cosine similarity helps identify talks with similar textual content and topics.

**D. Content-Based Recommendation**

Developed recommendation functions that:
- Accept a TED Talk title as input.
- Find the corresponding talk in the dataset.
- Calculate similarity scores with other talks.
- Rank talks based on their similarity.
- Exclude the input talk from the recommendations.
- Return the top 5 similar TED Talks, including their titles, speakers, tags, and similarity scores.

**E. Train-Test Workflow**

Implemented an 80:20 train-test split:

| Dataset | Records |
|---|---:|
| Training data | 2,040 |
| Testing data | 510 |

The TF-IDF vectorizer is fitted only on the training data and then used to transform the testing data.

Cosine similarity is calculated between testing and training talk vectors to generate recommendations for unseen test talks.

**F. Model Saving**

Saved the vectorizers, TF-IDF matrices, similarity matrices, and train-test datasets using Joblib/Pickle so they can be reused in future development.

## 7. Visualizations

The project includes visualizations such as:

- TED Talk duration distribution.
- Top 10 most-viewed TED Talks.
- Top 10 similar TED Talks based on content similarity.

These visualizations help understand the dataset and recommendation results.

## 8. How to Run the Project

### Step 1: Clone the Repository

```bash
git clone https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender.git
```

### Step 2: Navigate to the Project Folder

```bash
cd personalized-ted-talks-recommender
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install Required Libraries

```bash
pip install -r requirements.txt
```

### Step 6: Launch Jupyter Notebook

```bash
jupyter notebook
```

Open the notebooks in the following order:

1. `notebooks/01_eda.ipynb`
2. `notebooks/02_recommendation_model.ipynb`

Run the notebook cells sequentially to explore the data, understand the preprocessing steps, and execute the recommendation workflow.

## 9. Current Project Status

| Component | Status |
|---|---|
| Data collection and exploration | Completed |
| Data preprocessing | Completed |
| Exploratory data analysis | Completed |
| Transcript integration | Completed |
| TF-IDF feature extraction | Completed |
| Cosine similarity calculation | Completed |
| Content-based recommendation engine | Completed |
| Train-test recommendation workflow | Completed |
| Model component saving | Completed |
| Recommendation evaluation metrics | Planned for Milestone 3 |
| Streamlit web application | Planned for future development |

## 10. Future Scope

The project can be extended through the following improvements:

- Implement collaborative filtering using user interaction data.
- Explore hybrid recommendation techniques combining content-based and collaborative filtering.
- Collect user preferences, ratings, clicks, and watch history.
- Evaluate recommendation quality using Precision, Recall, MAP, and NDCG.
- Develop an interactive Streamlit application.
- Allow users to search for TED Talks and receive personalized recommendations.
- Improve recommendations using advanced NLP techniques and text embeddings such as Word2Vec or BERT.

## 11. Conclusion

This project demonstrates how Natural Language Processing and machine learning techniques can be used to build a TED Talks recommendation system.

TF-IDF vectorization and cosine similarity form the foundation of the current content-based recommendation engine. The system analyzes talk content and identifies similar talks to help users discover relevant TED Talks.

The project will be further enhanced with recommendation evaluation, user interaction data, and an interactive application in subsequent development stages.

---

**Project:** Personalized TED Talks Recommendation System Using Machine Learning  
**Development Environment:** Python, VS Code, Jupyter Notebook  
**Repository:** [GitHub Project Repository](https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender)