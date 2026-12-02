# Personalized TED Talks Recommendation System

**Infosys Springboard Internship Project --- Machine Learning**

A machine-learning-based application that helps users discover TED Talks
through talk content, selected interests, historical user preferences,
and hybrid recommendations.

## 1. Project Overview

This project uses TED Talks metadata, transcripts, tags, and historical
user--talk interactions to build a personalized discovery system. The
workflow includes data exploration, preprocessing, feature engineering,
recommendation model development, evaluation, and a Streamlit
application.

## 2. Objectives

-   Explore and prepare TED Talks and user-favourite interaction data.
-   Convert talk transcripts and tags into TF-IDF representations.
-   Develop content-based, interest-based, collaborative, and hybrid
    recommendation methods.
-   Evaluate recommendation quality using ranking metrics.
-   Provide an interactive application for searching talks and receiving
    recommendations.

## 3. Recommendation Methods

1.  **Content-Based Filtering:** recommends talks similar to a selected
    TED Talk using content similarity.
2.  **Interest-Based Recommendations:** uses selected interests with the
    saved tag TF-IDF vectorizer and matrix.
3.  **Collaborative Filtering:** uses historical user--talk interaction
    patterns and latent factors to recommend talks for a selected
    historical profile.
4.  **Hybrid Recommendation:** combines content-based and collaborative
    signals, with a configurable content weight.

The application also includes talk exploration/search, recommendation
explanations where implemented, and links to watch talks.

## 4. Dataset and Processing

Recorded project dataset results:

  Item                                    Recorded value
  ------------------------------------- ----------------
  TED Talks                                        1,203
  User records                                    12,605
  Favourite interactions                         134,533
  Matched user--talk interactions                129,633
  Duplicate interaction pairs removed              4,900
  User--item matrix                       12,605 × 1,203
  User--item matrix sparsity                      99.15%

The workflow included data inspection, cleaning, text preprocessing,
feature engineering, TF-IDF vectorization, interaction matching, and
matrix preparation.

## 5. Model Evaluation

The project evaluated content-based, collaborative, and hybrid
configurations using Precision@10, Recall@10, NDCG@10, and MAP@10.

  Metric           Content-based   Collaborative   Hybrid
  -------------- --------------- --------------- --------
  Precision@10            0.0164          0.0242   0.0236
  Recall@10               0.0845          0.1011   0.1149
  NDCG@10                 0.0543          0.0686   0.0771
  MAP@10                  0.0365          0.0449   0.0527

Hybrid achieved the highest Recall@10, NDCG@10, and MAP@10 in the
recorded evaluation. Collaborative filtering achieved the highest
Precision@10.

## 6. Technology Stack

-   Python, Pandas, NumPy
-   Scikit-learn, SciPy, Joblib
-   Matplotlib, Seaborn
-   Streamlit
-   TF-IDF vectorization and cosine similarity
-   Git and GitHub

## 7. Repository Structure

``` text
personalized-ted-talks-recommender/
├── .streamlit/
│   └── config.toml
├── data/
│   └── processed/
├── models/
│   ├── collaborative_svd_model.pkl
│   ├── hybrid_config.pkl
│   ├── item_factors.npy
│   ├── tag_tfidf_vectorizer.pkl
│   ├── transcript_tfidf_vectorizer.pkl
│   └── user_factors.npy
├── notebooks/
├── reports/
│   ├── EDA_Summary.md
│   ├── Model_Training_Documentation.md
│   ├── Model_Evaluation_Report.md
│   └── Application_Testing_Report.md
├── app.py
├── requirements.txt
├── README.md
└── LICENSE
```

The raw dataset and large cleaned backup files are excluded through
`.gitignore`. The application requires the processed data and model
assets committed to the project branch.

## 8. Installation and Local Execution

### Prerequisites

Python, Git, and access to the repository.

### Clone the repository

``` bash
git clone https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender.git
cd personalized-ted-talks-recommender
```

### Check out the individual project branch

``` bash
git checkout student/Priya
```

### Create and activate a virtual environment

Windows PowerShell:

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

``` bash
python -m pip install -r requirements.txt
```

### Run the application

``` bash
python -m streamlit run app.py
```

Open the local URL printed in the terminal (normally
`http://localhost:8501`).

## 9. Reports and Notebooks

The `notebooks/` directory contains the project notebooks for
exploration, preprocessing, feature engineering, model development,
evaluation, and verification.

The `reports/` directory contains the EDA summary, model training
documentation, model evaluation report, and application testing report.

## 10. GitHub Branch

The individual implementation branch is:

``` text
student/Priya
```

The project is maintained in the Springboard-provided repository. Refer
to this branch for the latest individual implementation.

## 11. Deployment Status

The application has been run locally in a project virtual environment.
Public Streamlit Community Cloud deployment is not yet confirmed.
Deployment requires the appropriate repository permissions from the
repository owner or organization.

## 12. License

The repository includes an MIT License. Refer to the `LICENSE` file for
the license terms.
