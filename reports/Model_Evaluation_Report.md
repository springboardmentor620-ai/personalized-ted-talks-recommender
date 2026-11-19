# TED Talks Recommendation System
## Model Evaluation Report

### 1. Objective
The objective is to evaluate and compare Content-Based Filtering, Collaborative Filtering and Hybrid Recommendation approaches using Precision@10, Recall@10, NDCG@10 and Mean Average Precision (MAP@10).

### 2. Evaluation Methodology
- Dataset: 1,203 TED Talks and 12,605 users.
- Training/testing split: 80/20 interaction holdout, with users having only one recorded favourite retained in training.
- Collaborative filtering: TruncatedSVD with 50 components.
- Hybrid recommendation: Equal weighting of content-based and collaborative scores (alpha = 0.5).
- Recommendations already present in the training interactions were excluded.
- Evaluation was performed using held-out recorded favourites.

### 3. Performance Comparison

| Metric | Content-Based | Collaborative | Hybrid |
|---|---:|---:|---:|
| Precision@10 | 0.0164 | **0.0242** | 0.0236 |
| Recall@10 | 0.0845 | 0.1011 | **0.1149** |
| NDCG@10 | 0.0543 | 0.0686 | **0.0771** |
| MAP@10 | 0.0365 | 0.0449 | **0.0527** |

### 4. Comparative Analysis

**Content-Based Filtering**
- Uses TF-IDF representations of TED Talk transcripts and tags.
- Recommends talks based on content similarity.
- Provides interpretable recommendations.
- Achieved lower scores than the other approaches in this evaluation.

**Collaborative Filtering**
- Uses user–item interactions and matrix factorization.
- Learns preference patterns from recorded user favourites.
- Achieved the highest Precision@10.
- May be affected by sparse interaction data.

**Hybrid Recommendation**
- Combines content similarity and collaborative preference scores.
- Achieved the highest Recall@10, NDCG@10 and MAP@10.
- Balances content relevance with user preference patterns.
- Provides the strongest overall performance in this experiment.

### 5. Trade-Off Analysis

Content-based filtering is useful when talk content is important and recommendations need to be explainable. Collaborative filtering captures patterns in user preferences but depends on interaction data. The hybrid approach combines both signals and performs better on three of the four evaluation metrics.

### 6. Final Model Selection

The Hybrid Recommendation System is selected as the final candidate because it achieves the highest Recall@10, NDCG@10 and MAP@10. Collaborative filtering achieves slightly higher Precision@10.

Therefore, the hybrid approach provides the best overall balance of recommendation coverage and ranking quality in this experiment.

### 7. Limitations

- Recorded favourites represent implicit positive feedback, not explicit ratings.
- A missing favourite does not necessarily mean a user dislikes a talk.
- The evaluation is based on a historical dataset.
- The hybrid weighting parameter has not yet been systematically tuned.

### 8. Conclusion

All three recommendation approaches were implemented and evaluated. The hybrid model demonstrated the strongest overall performance across most evaluation metrics and was selected as the final candidate for deployment through the Streamlit application.
