# TED Talks Recommendation — Milestone 1: Data Collection, EDA & Preprocessing

This package implements the first milestone for **Personalized TED Talks Recommendation System Using Machine Learning**. It contains source TED Talks metadata and transcript data, a preprocessing pipeline, exploratory data analysis (EDA), generated plots, and data-quality reports.

## Contents
- `data/ted_main.csv` — TED Talk metadata.
- `data/transcripts.csv` — transcript text and associated URLs.
- `preprocess.py` — validates input columns, normalizes URLs, joins transcripts to metadata, cleans text, handles duplicate URLs, and saves the processed dataset.
- `eda/eda.py` — generates data-quality summaries, talk-duration and tag-frequency plots, and reports.
- `requirements.txt` — Python dependencies.
- `data/processed/processed_ted_talks.csv` — generated cleaned dataset (created by running preprocessing).
- `eda/plots/` and `reports/` — generated EDA visualizations and reports.

## Requirements
Python 3.10 or newer is recommended.

## Run the project
From this directory:

```bash
python -m venv .venv
```

Activate the environment, then install dependencies:

```bash
pip install -r requirements.txt
```

Run preprocessing first:

```bash
python preprocess.py
```

Then run EDA:

```bash
python eda/eda.py
```

## Expected outputs
- `data/processed/processed_ted_talks.csv`
- `reports/data_quality_summary.json`
- `reports/EDA_SUMMARY.md`
- `reports/missing_values_ted_main.csv`
- `reports/top_tags.csv`
- `eda/plots/talk_length_distribution.png`
- `eda/plots/tag_frequency.png`

The preprocessing pipeline prints input row counts, matched and unmatched transcript counts, duplicate URL counts, and final processed row counts. The EDA summary includes dataset sizes and key quality checks.

## Notes and limitations
- Milestone 2 scripts implement TF-IDF feature vectorization and a content-based recommendation engine.

- Transcript matching is performed using normalized URLs. Some talks may have no matching transcript; these are retained with empty transcript text and are reported.
- The EDA charts are descriptive, not evidence of recommendation quality.
- Before using or redistributing TED transcripts, check the dataset source, license, and TED's current terms and usage policy.


# TED Talks Recommendation — Milestone 2: Feature Engineering & Recommendation Engine

This package implements the second milestone for **Personalized TED Talks Recommendation System Using Machine Learning**. It contains TF-IDF feature engineering, text and tag vectorization, content similarity computation, content-based recommendation, collaborative filtering, generated model artifacts, and evaluation reports.

## Contents

- `module3_features.py` — extracts text and tag features using TF-IDF vectorization, calculates content similarity, and generates feature engineering reports.
- `module4_recommender.py` — implements the content-based recommendation engine and evaluates recommendation performance using held-out related-talk metadata.
- `module4_collaborative.py` — implements collaborative filtering using user-item interaction data and item-item similarity.
- `data/processed/processed_ted_talks.csv` — cleaned TED Talks dataset generated during Milestone 1.
- `data/interactions/demo_interactions.csv` — synthetic demonstration user interaction data.
- `data/interactions/user_interactions.csv` — file for recording real user interaction events.
- `models/` — stores TF-IDF vectorizers, sparse feature matrices, content similarity matrices, collaborative filtering artifacts, and recommendation model information.
- `reports/module3_feature_summary.json` — feature engineering summary containing dataset size, feature count, and similarity matrix information.
- `reports/MILESTONE_2_METHODS.md` — documentation of feature settings, recommendation methods, evaluation approach, and limitations.
- `reports/top_tfidf_terms.csv` — top weighted TF-IDF terms.
- `reports/top_tfidf_terms.png` — visualization of important TF-IDF terms.
- `reports/content_similarity_sample.png` — visualization of a sample content similarity matrix.
- `reports/` — generated feature engineering summaries, recommendation evaluation reports, and visualizations.
- `requirements.txt` — Python dependencies.

## Requirements

Python 3.10 or newer is recommended.

Required Python libraries include Pandas, NumPy, Scikit-learn, SciPy, Matplotlib, and Joblib.

## Run the project

From this directory:

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment, then install dependencies.

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Ensure the processed dataset from Milestone 1 is available:

`data/processed/processed_ted_talks.csv`

Run feature engineering first:

```bash
python module3_features.py
```

Then run the content-based recommendation engine:

```bash
python module4_recommender.py
```

Run collaborative filtering:

```bash
python module4_collaborative.py
```

## Expected outputs

### Module 3 outputs

- `models/tfidf_vectorizer.joblib`
- `models/talk_tfidf_matrix.npz`
- `models/content_similarity_matrix.npz`
- Tag TF-IDF vectorizer and matrix.
- `reports/module3_feature_summary.json`
- `reports/top_tfidf_terms.csv`
- `reports/top_tfidf_terms.png`
- `reports/content_similarity_sample.png`

### Module 4 outputs

- `models/content_recommender_vectorizer.joblib`
- `models/content_recommender_matrix.npz`
- `models/recommendation_catalog.csv`
- `models/recommendation_model_info.joblib`
- Collaborative filtering user-item matrix and similarity artifacts.
- Recommendation evaluation summaries.

## Module 3: Feature Engineering

Module 3 converts TED Talk text and tags into numerical representations that can be used by machine learning recommendation algorithms.

### TF-IDF feature extraction

The text feature extraction pipeline uses:

- TF-IDF vectorization.
- Maximum features: 10,000.
- N-gram range: (1, 2).
- Minimum document frequency: 2.
- English stop-word removal.
- Sublinear term frequency scaling.
- L2 normalization.
- Float32 data type.

### Tag feature extraction

A separate TF-IDF vectorizer converts TED Talk tags into numerical representations.

- Maximum tag features: 3,000.
- TF-IDF-based tag representation.
- Sparse matrix storage.

### Content similarity computation

Cosine similarity is calculated between TED Talks using their TF-IDF feature representations.

The similarity matrix is stored in sparse CSR format to reduce memory consumption.

### Module 3 summary

| Description | Result |
|---|---:|
| Total TED Talks | 2,550 |
| Text TF-IDF features | 10,000 |
| Non-zero TF-IDF values | 1,157,687 |
| Similarity matrix shape | 2,550 × 2,550 |
| Matrix format | Sparse CSR |

## Module 4: Recommendation Engine

Module 4 develops recommendation algorithms using the features generated in Module 3.

### Content-based recommendation

The content-based recommendation engine recommends TED Talks based on similarities in their titles, descriptions, tags, and transcript content.

The final content-based model uses:

- Maximum features: 5,000.
- Unigram text features.
- Minimum document frequency: 2.
- Maximum document frequency: 0.95.
- TF-IDF vectorization.
- Cosine similarity.

### Collaborative filtering

The collaborative filtering model uses user-item interaction history to identify user preferences and recommend relevant TED Talks.

Interaction event weights:

| Interaction | Weight |
|---|---:|
| View | 1.0 |
| Like | 3.0 |
| Save | 2.5 |
| Dislike | -2.0 |

The workflow builds a sparse user-item interaction matrix and an item-item collaborative similarity model.

### Recommendation catalog

The recommendation catalog contains:

- Talk name and title.
- Main speaker.
- Speaker occupation.
- Tags.
- Description.
- TED Talk URL.
- Views.
- Duration.

## Evaluation methodology

The content-based recommendation model is evaluated using held-out related-talk metadata as a relevance proxy.

Evaluation configuration:

- Training data: 80%.
- Testing data: 20%.
- Random state: 42.
- Evaluated talks: 508.
- Evaluation metrics: Precision@10, Recall@10, and NDCG@10.

The related-talk metadata is used as a relevance proxy and does not represent actual user feedback.

## Experimental results

### Content-based recommendation evaluation

| Evaluation metric | Result |
|---|---:|
| Precision@10 | 0.1935 |
| Recall@10 | 0.4157 |
| NDCG@10 | 0.6656 |

The content-based model was evaluated on 508 talks.

### Collaborative filtering summary

- Synthetic demonstration users: 80.
- Synthetic interaction events: 998.
- Unique interacted talks: 836.
- Real user interaction events: 0.
- User-item matrix shape: 80 × 2,550.
- Matrix format: Sparse CSR.

## Notes and limitations

- The dataset contains 2,550 TED Talks.
- The content-based model uses text and metadata features.
- Related-talk metadata is used as an evaluation proxy, not genuine user feedback.
- Collaborative filtering uses synthetic demonstration interactions because genuine user-item interaction history is unavailable.
- Synthetic demonstration events should not be reported as real-user recommendation performance.
- Recommendation quality can improve when genuine user interaction data becomes available.
- Sparse matrix storage helps reduce memory requirements when processing text features and similarity data.

## Milestone 2 handoff

Milestone 2 develops the machine learning foundation of the Personalized TED Talks Recommendation System.

Module 3 performs TF-IDF feature extraction, tag vectorization, and content similarity computation.

Module 4 develops content-based and collaborative filtering recommendation approaches and generates the required model artifacts.

The generated vectorizers, feature matrices, recommendation catalog, similarity models, and reports provide the foundation for Module 5 model evaluation and comparison in Milestone 3.

## Milestone 2: Modules 3 and 4

### Module 3: Feature Engineering

Transforms cleaned TED Talk text and tags into numerical representations using TF-IDF and computes content similarity.

### Module 4: Recommendation Engine

Implements content-based recommendation and collaborative filtering using TED Talk features and user-item interaction data.

### Model artifacts and reports

Saves vectorizers, sparse matrices, similarity models, recommendation catalog, evaluation reports, and visualizations.

These modules complete Milestone 2 and prepare the recommendation system for the next stage of model evaluation.

# TED Talks Recommendation — Milestone 3: Module 5 — Model Evaluation 

This package implements Module 5 for the **Personalized TED Talks Recommendation System Using Machine Learning**. It evaluates and compares the content-based, collaborative filtering, and hybrid recommendation models developed in the previous milestone. It includes recommendation performance metrics, model comparison reports, evaluation visualizations, and a summary of the experimental results.

## Contents

- `module5_evaluation.py` — evaluates recommendation models using held-out user interactions.
- `module5_evaluation_backup.py` — backup copy of the evaluation script.
- `data/interactions/demo_interactions.csv` — synthetic demonstration user interaction data.
- `data/interactions/user_interactions.csv` — file for recording real user interactions.
- `models/` — saved recommendation models and supporting artifacts.
- `reports/module5_model_comparison.csv` — comparison of recommendation model performance.
- `reports/module5_model_comparison.json` — evaluation results in JSON format.
- `reports/module5_per_user_metrics.csv` — per-user evaluation metrics.
- `reports/MILESTONE_3_EVALUATION_REPORT.md` — detailed evaluation report.
- `reports/module5_precision_at_10.png` — Precision@10 comparison plot.
- `reports/module5_recall_at_10.png` — Recall@10 comparison plot.
- `reports/module5_ndcg_at_10.png` — NDCG@10 comparison plot.
- `reports/module5_map_at_10.png` — MAP@10 comparison plot.
- `reports/module5_all_metrics.png` — combined model performance visualization.

## Requirements

Python 3.10 or newer is recommended.

Required Python libraries include Pandas, NumPy, Scikit-learn, SciPy, Matplotlib, and Joblib.

## Run the project

From the project directory:

Create a virtual environment if one does not already exist:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the evaluation script:

```bash
python module5_evaluation.py
```

## Evaluation methodology

The evaluation uses a per-user positive-interaction holdout approach.

- Random seed: 42.
- Evaluation cutoff: Top 10 recommendations.
- Positive interactions: Views, likes, and saves.
- Negative interactions: Dislikes.
- Previously interacted talks and disliked talks are excluded from recommendations.
- User interaction history is divided into training and testing data.
- Three recommendation approaches are evaluated using the same evaluation framework.

## Recommendation models evaluated

### 1. Content-based filtering

Uses TED Talk content features to recommend talks related to a user's positive interaction history.

### 2. Collaborative filtering

Uses user-item interaction patterns and item-item similarity to recommend talks based on interaction behavior.

### 3. Hybrid recommendation

Combines content-based and collaborative recommendation scores using a 50:50 weighting.

## Evaluation metrics

- **Precision@10:** Measures the proportion of recommended talks that are relevant.
- **Recall@10:** Measures the proportion of relevant talks successfully recommended.
- **NDCG@10:** Measures recommendation relevance while considering ranking positions.
- **MAP@10:** Measures average precision across users at the top 10 recommendation positions.

## Expected outputs

- `reports/module5_model_comparison.csv`
- `reports/module5_model_comparison.json`
- `reports/module5_per_user_metrics.csv`
- `reports/MILESTONE_3_EVALUATION_REPORT.md`
- `reports/module5_precision_at_10.png`
- `reports/module5_recall_at_10.png`
- `reports/module5_ndcg_at_10.png`
- `reports/module5_map_at_10.png`
- `reports/module5_all_metrics.png`

## Experimental results

The final evaluation using 80 synthetic demonstration users produced the following results:

| Metric | Content-based | Collaborative | Hybrid |
|---|---:|---:|---:|
| Precision@10 | 0.0000 | 0.0038 | 0.0038 |
| Recall@10 | 0.0000 | 0.0125 | 0.0125 |
| NDCG@10 | 0.0000 | 0.0101 | 0.0136 |
| MAP@10 | 0.0000 | 0.0056 | 0.0089 |

The Hybrid model achieved the best average performance across the four evaluation metrics.

## Notes and limitations

- The evaluation currently uses synthetic demonstration interactions from 80 users.
- The dataset contains 998 synthetic interaction events.
- Real user interaction data is currently unavailable.
- Synthetic demonstration results should not be presented as genuine real-user recommendation performance.
- The content-based model produced zero scores under the current interaction holdout evaluation.
- Collaborative and hybrid models produced low recommendation scores, indicating that recommendation quality requires further improvement.
- Results depend on the available user interactions, training data, and evaluation methodology.

## Milestone 3 handoff

Module 5 completes the model evaluation and comparison stage of the Personalized TED Talks Recommendation System.

It evaluates three recommendation approaches using Precision@10, Recall@10, NDCG@10, and MAP@10.

The evaluation reports and visualizations provide a basis for comparing model performance and selecting the hybrid recommendation approach for further application integration.

The evaluation also documents the limitations of synthetic interaction data and identifies the need for genuine user feedback to validate recommendation quality.

## Module 5: Evaluation

### Performance evaluation

The evaluation script measures recommendation performance using held-out positive user interactions.

### Model comparison

Content-based, collaborative, and hybrid recommendation approaches are compared using four ranking metrics.

### Visualization and reporting

The generated CSV, JSON, Markdown, and PNG files summarize the evaluation results and make model performance easier to interpret.

These outputs complete Module 5 and provide the evaluation foundation for the next stage of the TED Talks Recommendation System.
# Milestone 4 — Modules 6 and 7

This is an **add-on package** for the existing `ted_talks_recommender_package` from Milestone 3. It is designed to be copied into that existing package so the trained models, data, and Module 4 recommender code remain in place.

## Included
- `app.py` — Streamlit application (Module 6)
- `requirements-milestone4.txt` — additional/runtime dependencies
- `docs/DEPLOYMENT_GUIDE.md` — local and hosted deployment instructions
- `docs/PROJECT_DOCUMENTATION.md` — consolidated documentation template for Modules 1–7
- `docs/PRESENTATION_OUTLINE.md` — slide-by-slide presentation content
- `docs/screenshots/README.md` — required screenshot capture checklist
- `presentation/Milestone4_Project_Presentation.pptx` — editable presentation starter

## Install into your existing project
1. Extract this ZIP.
2. Copy the contents of `ted_talks_recommender_package` into your existing folder with the same name. Allow `app.py`, `docs`, `presentation`, and `.streamlit` to be added. Do not overwrite your existing Module 3/4 Python files or model artifacts.
3. Open a terminal in the existing `ted_talks_recommender_package` folder.
4. Install dependencies: `python -m pip install -r requirements-milestone4.txt`
5. Start the app: `python -m streamlit run app.py`

The app expects the existing Module 4 APIs:
- `module4_recommender.recommend_talks(talk_title, top_n=10)`
- `module4_collaborative.recommend_for_user(user_id, top_n=10, include_demo=True)`

It also uses `models/tags_tfidf_matrix.npz`, `models/tags_tfidf_vectorizer.joblib`, and `models/recommendation_catalog.csv` for tag-driven recommendations. If your Milestone 3 filenames differ, adjust the paths at the top of `app.py`.

**Important:** the app is an integration layer, not a replacement for your Milestone 3 model files. The collaborative demo interactions described in the project are synthetic; clearly label them in your report and presentation.
