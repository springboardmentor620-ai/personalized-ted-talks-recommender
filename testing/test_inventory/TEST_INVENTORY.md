# TalkWise — Test Inventory

**Document ID:** TI-TALKWISE-001  
**Project:** TalkWise — Personalized TED Talks Recommendation System  
**Repository:** `D:\Desktop\personalized-ted-talks-recommender`  
**Branch:** `student/shivam137421`  
**Generated Date:** 2026-11-27  
**Author:** Shivam Yadav  
**QA Lead:** Shivam Yadav  
**Test Owner:** Shivam Yadav  

---

## 1. Inventory Summary

This document catalogues all existing automated test suites, evaluation scripts, build checks, and verification tools present in the TalkWise codebase. Only actual test files and verification scripts are listed; application source files are strictly excluded.

| Category | File Count | Test Cases Count | Status | Framework / Tool |
| :--- | :---: | :---: | :---: | :--- |
| **Machine Learning Unit & Integration** | 4 files | 49 tests | 100% Passing (49/49) | Python `unittest` |
| **Model Evaluation Benchmark** | 1 file | 5 models × 5 seeds | Available / Executable | Python / SciPy / NumPy |
| **Backend Static Type & Build Check** | 1 command | 1 suite (TypeScript) | Passing (Exit Code 0) | `tsc` (TypeScript 5.7.3) |
| **Frontend Static Type & Production Build** | 1 command | 1 suite (Vite + TS) | Passing (Exit Code 0) | `tsc -b && vite build` |
| **Backend Integration Unit Tests** | 0 files | 0 tests | Not Implemented | `node --test` (package script placeholder) |
| **Frontend Component Unit Tests** | 0 files | 0 tests | Not Implemented | None configured in package.json |

---

## 2. Detailed Test File Catalog

### 2.1. Machine Learning Test Suite (`ml/tests/`)

#### 1. `ml/tests/test_collaborative.py`
- **File Path:** [ml/tests/test_collaborative.py](file:///d:/Desktop/personalized-ted-talks-recommender/ml/tests/test_collaborative.py)
- **Size:** 5,544 bytes
- **Test Type:** Unit & Integration (Machine Learning)
- **Framework:** Python `unittest`
- **Execution Command:** `.venv\Scripts\python.exe -m unittest ml/tests/test_collaborative.py -v`
- **Purpose:** Verifies Item-Item Cosine collaborative filtering, interaction matrix sparsity, CSR representation, neighbor table truncation (top-50), fold-in latency on unknown profiles, and holdout split leakage prevention.
- **Test Cases Included (7):**
  1. `TestCollaborativeModels.test_artifact_loads_in_fresh_process`: Confirms saved Joblib artifact loads in fresh process without training dependencies.
  2. `TestCollaborativeModels.test_exclude_slugs_enforced`: Verifies exclusion list (e.g. current talk or user history) is strictly omitted from recommendations.
  3. `TestCollaborativeModels.test_item_item_cosine_cf`: Verifies that item-item cosine similarity returns ranked neighbors with valid similarity scores $\in [0, 1]$.
  4. `TestCollaborativeModels.test_matrix_shape_and_sparsity`: Asserts CSR matrix dimensions $(2550 \times 2550)$ and verifies sparsity exceeds $98\%$.
  5. `TestCollaborativeModels.test_unknown_slugs_handled_gracefully`: Verifies system returns safe empty or popular fallback when fed non-existent talk slugs.
  6. `TestSplitLeakage.test_no_leakage_between_train_and_test`: Mathematically verifies zero intersection between user interaction train and test sets.
  7. `TestSplitLeakage.test_no_leakage_in_three_way_split`: Asserts zero interaction leakage across train/validation/test 3-way splits.
- **Current Status:** PASS (7/7 passing in ~1.2s)

#### 2. `ml/tests/test_hybrid.py`
- **File Path:** [ml/tests/test_hybrid.py](file:///d:/Desktop/personalized-ted-talks-recommender/ml/tests/test_hybrid.py)
- **Size:** 7,371 bytes
- **Test Type:** Unit (Hybrid Blending & Ranking Metrics)
- **Framework:** Python `unittest`
- **Execution Command:** `.venv\Scripts\python.exe -m unittest ml/tests/test_hybrid.py -v`
- **Purpose:** Validates the adaptive hybrid scoring equation $S(t) = \alpha S_{\text{collab}} + (1-\alpha) S_{\text{content}}$, dynamic $\alpha$ adjustments across user interaction maturity, candidate deduplication, and mathematical accuracy of ranking metrics.
- **Test Cases Included (11):**
  1. `TestHybridScorer.test_deterministic_output`: Verifies identical inputs produce bit-exact recommendation scores across repeated invocations.
  2. `TestHybridScorer.test_k_larger_than_catalog`: Boundary test ensuring $K > 2550$ clamps cleanly to available candidates without crashing.
  3. `TestHybridScorer.test_personalized_hybrid_recommendation`: Verifies hybrid blending produces distinct recommendation lists based on user favorite history.
  4. `TestHybridScorer.test_unknown_slug_handling`: Verifies unknown slugs in user history are discarded without corrupting valid slug scoring.
  5. `TestHybridScorer.test_user_cold_start_with_no_history_and_no_preferences`: Asserts zero-state fallback gracefully defaults to popularity ranking.
  6. `TestHybridScorer.test_user_cold_start_with_topic_preferences`: Asserts onboarding topic preference tags properly calibrate initial recommendations with $\alpha = 0.0$.
  7. `TestRankingMetrics.test_average_precision_at_k`: Validates mathematical computation of Average Precision at cutoff $K$.
  8. `TestRankingMetrics.test_ndcg_at_k`: Validates Normalized Discounted Cumulative Gain against known logarithmic discount tables.
  9. `TestRankingMetrics.test_precision_at_k`: Validates Precision@K calculation on deterministic binary relevance sets.
  10. `TestRankingMetrics.test_recall_at_k`: Validates Recall@K calculation against known positive targets.
  11. `TestRankingMetrics.test_zero_or_empty_handling`: Validates division-by-zero resilience on empty ground-truth cohorts.
- **Current Status:** PASS (11/11 passing in ~0.9s)

#### 3. `ml/tests/test_preprocessing.py`
- **File Path:** [ml/tests/test_preprocessing.py](file:///d:/Desktop/personalized-ted-talks-recommender/ml/tests/test_preprocessing.py)
- **Size:** 6,461 bytes
- **Test Type:** Unit & Data Integrity (NLP & Feature Pipeline)
- **Framework:** Python `unittest`
- **Execution Command:** `.venv\Scripts\python.exe -m unittest ml/tests/test_preprocessing.py -v`
- **Purpose:** Tests text normalization, Unicode cleaning, slug extraction from diverse URL patterns, tag string parsing, ISO-8601 timestamp formatting, and dataset integrity checks.
- **Test Cases Included (16):**
  1. `TestCleaningHelpers.test_parse_tags_empty_or_nan`: Verifies null or NaN tags produce safe empty lists.
  2. `TestCleaningHelpers.test_parse_tags_valid_list_repr`: Verifies stringified Python list parsing (`"['tech', 'ai']"`).
  3. `TestCleaningHelpers.test_parse_timestamp_to_iso`: Verifies Unix epoch integers convert to standard ISO-8601 strings.
  4. `TestProcessedDatasetsIntegrity.test_files_exist`: Asserts existence of `talks_clean.csv`, `interactions.csv`, and `slug_mapping.json`.
  5. `TestProcessedDatasetsIntegrity.test_idempotency`: Verifies SHA-256 data checksum stability across multiple preprocessing passes.
  6. `TestProcessedDatasetsIntegrity.test_interactions_properties`: Asserts column schema (`user_id`, `talk_id`, `slug`, `weight`) and row count integrity (> 100k).
  7. `TestProcessedDatasetsIntegrity.test_talks_clean_properties`: Asserts exact 2,550 row count and non-null required fields.
  8. `TestSlugExtraction.test_clean_https_url`: Tests slug extraction from `https://www.ted.com/talks/slug_name`.
  9. `TestSlugExtraction.test_empty_or_none`: Edge-case testing for empty/None URL inputs.
  10. `TestSlugExtraction.test_http_protocol_and_html_extension`: Tests legacy URLs with `.html` and `http://`.
  11. `TestSlugExtraction.test_query_params_and_fragments`: Verifies URL fragments (`#t-123`) and query strings (`?language=en`) are stripped.
  12. `TestSlugExtraction.test_slug_only_or_path`: Verifies bare slug inputs pass through uncorrupted.
  13. `TestSlugExtraction.test_trailing_newline_and_whitespace`: Verifies whitespace and newline trimming.
  14. `TestSlugExtraction.test_trailing_slashes_and_case`: Verifies case normalization and slash stripping.
  15. `TestTextNormalization.test_empty_string`: Verifies empty string handling in text tokenizer.
  16. `TestTextNormalization.test_punctuation_and_whitespace`: Verifies regex stripping of non-alphanumeric punctuation.
  17. `TestTextNormalization.test_quotes_and_accents`: Verifies smart quotes and accented character normalization.
- **Current Status:** PASS (16/16 passing in ~0.8s)

#### 4. `ml/tests/test_service.py`
- **File Path:** [ml/tests/test_service.py](file:///d:/Desktop/personalized-ted-talks-recommender/ml/tests/test_service.py)
- **Size:** 7,829 bytes
- **Test Type:** Integration & Security (FastAPI Microservice)
- **Framework:** Python `unittest`
- **Execution Command:** `.venv\Scripts\python.exe -m unittest ml/tests/test_service.py -v`
- **Purpose:** Verifies Starlette/FastAPI request parsing, Pydantic schema validation, `X-Internal-Key` security enforcement, and `ModelManager` operational behavior.
- **Test Cases Included (15):**
  1. `TestMLServiceSchemas.test_recommendation_item_serialization`: Verifies JSON serialization of recommendation items.
  2. `TestMLServiceSchemas.test_recommendation_request_defaults_and_clamping`: Asserts default values ($K=10$) and clamping to $[1, 100]$.
  3. `TestMLServiceSchemas.test_recommendation_request_invalid_type`: Asserts invalid payloads raise 422 Unprocessable Entity.
  4. `TestMLServiceSchemas.test_recommendation_request_valid`: Asserts valid JSON payload parses successfully.
  5. `TestMLServiceSchemas.test_similar_talk_item_serialization`: Verifies similarity endpoint response formatting.
  6. `TestMLServiceSecurity.test_verify_internal_key_success`: Asserts requests with valid `X-Internal-Key` are accepted.
  7. `TestMLServiceSecurity.test_verify_internal_key_unauthorized`: Asserts requests with missing or invalid keys return HTTP 401.
  8. `TestModelManager.test_cold_start_popularity_fallback`: Asserts empty profile returns catalog popularity ranking.
  9. `TestModelManager.test_cold_start_preferred_tags`: Asserts preferred tags return tag-matched content recommendations.
  10. `TestModelManager.test_manager_singleton_loaded`: Asserts singleton instance loads all 2,550 catalog talks.
  11. `TestModelManager.test_personalized_recommendation`: Asserts known talk favorite yields personalized recommendation list.
  12. `TestModelManager.test_popular_talks`: Asserts popular endpoint returns highest-viewed talks in descending order.
  13. `TestModelManager.test_similar_talks`: Asserts nearest neighbors are returned for valid slug.
  14. `TestModelManager.test_similar_talks_unknown_slug`: Asserts unknown slug returns empty list gracefully.
- **Current Status:** PASS (15/15 passing in ~1.5s)

---

### 2.2. Offline Model Evaluation Benchmark

#### 5. `ml/scripts/evaluate.py`
- **File Path:** [ml/scripts/evaluate.py](file:///d:/Desktop/personalized-ted-talks-recommender/ml/scripts/evaluate.py)
- **Size:** 12,850 bytes
- **Test Type:** Offline ML Benchmark / Experimental Evaluation
- **Execution Command:** `$env:PYTHONPATH="ml/src;."; .venv\Scripts\python.exe ml/scripts/evaluate.py`
- **Purpose:** Implements 5-fold cross-seed evaluation comparing Random, Popularity, Content-Based, Item-Item Collaborative, and Hybrid models on 2,550 talks and 129,557 interactions.
- **Outputs Generated:**
  - `reports/evaluation_results.json`: Raw metric distributions across seeds 42–46.
  - `reports/evaluation_report.md`: Markdown summary of benchmark findings.
  - `reports/figures/model_comparison_ndcg.png`: NDCG comparison chart.
  - `reports/figures/precision_recall_tradeoff.png`: Precision-Recall tradeoff curve.
- **Current Status:** Verified reproducible with fixed seeds 42–46.

---

### 2.3. Build, Lint & Compilation Verification Commands

| Command | Working Directory | Target | Verification Focus | Exit Code / Status |
| :--- | :--- | :--- | :--- | :---: |
| `npm --prefix backend run build` | `backend/` | `src/**/*.ts` | Express TypeScript compilation via `tsc` | 0 (Clean) |
| `npm --prefix frontend run build` | `frontend/` | `src/**/*.{ts,tsx}` | React 19 compilation & bundle generation | 0 (Clean) |
| `.venv\Scripts\python.exe -m unittest discover ml/tests -v` | Repository Root | `ml/tests/test_*.py` | Complete ML automated test suite | 0 (49/49 Pass) |

---

## 3. Test Coverage Gaps & QA Action Items

1. **Frontend Test Automation Gap:** No automated test runner (e.g. Vitest/Jest) is configured in `frontend/package.json`.
   - *QA Action:* Execute automated browser/HTTP verification covering routing, talk rendering, API proxy, and responsive layout.
2. **Backend API Test Automation Gap:** No route test files exist in `backend/` (only `"test": "node --test"` script placeholder).
   - *QA Action:* Create a dedicated integration and API test suite (`testing/run_comprehensive_qa.py`) to systematically test all 14 API endpoints, middleware, rate-limiters, error responses, and database queries.
3. **End-to-End User Journey Gap:** No automated Playwright/Cypress setup exists.
   - *QA Action:* Execute comprehensive end-to-end integration journeys programmatically and document step-by-step evidence.
