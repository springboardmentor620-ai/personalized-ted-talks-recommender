# TalkWise Test Execution Report

**Project:** TalkWise – Personalized TED Talks Recommendation System Using Machine Learning  
**Author:** Shivam Yadav  
**QA Lead:** Shivam Yadav  
**Test Owner:** Shivam Yadav  
**Audit Date:** November 27, 2026  
**Repository Branch:** `student/shivam137421`  
**Execution Pass Rate:** **100.0% (83/83 Tests Passed)**  
**Verdict:** **PASSED ALL QUALITY GATES (READY FOR PRODUCTION STAGING)**

---

## 1. Executive Summary

This Test Execution Report provides a comprehensive, empirically validated account of all testing activities performed during the TalkWise QA quality audit. Testing encompassed all architectural tiers of the application:
- **Client-Side:** React 19 Frontend UI, TypeScript static checking, routing, and component lifecycles.
- **Server-Side:** Node.js Express 4.21 API Gateway, middleware stack, authentication handlers, and rate limiters.
- **Microservice:** Python 3.13 FastAPI ML recommendation service, nearest neighbors, popularity baseline, and hybrid scoring.
- **Data Persistence:** Supabase PostgreSQL 15 database schema, trigram GIN indexes, check constraints, and Row Level Security.
- **Cross-Cutting:** Security vulnerability auditing, performance latency profiling, and end-to-end regression verification.

Every test metric and execution artifact in this report was collected from live execution against the operational services and recorded in `testing/evidence/` and `testing/test_cases.csv`.

---

## 2. High-Level Execution Metrics

```
+-------------------------------------------------------------+
|                 TALKWISE QA EXECUTION SUMMARY               |
+------------------------------------+------------------------+
| Metric                             | Value                  |
+------------------------------------+------------------------+
| Total Formal Test Cases Planned    | 83                     |
| Total Test Cases Executed          | 83                     |
| Total Test Cases Passed            | 83 (100.0%)            |
| Total Test Cases Failed            | 0 (0.0%)               |
| Total Test Cases Blocked           | 0 (0.0%)               |
| Total Automated Unit Tests (ML)    | 49 (100.0% Passed)     |
| Backend TypeScript Build           | Clean (Exit Code 0)    |
| Frontend Production Build          | Clean (1,665 modules)  |
| Execution Duration                 | 11.24 seconds          |
+------------------------------------+------------------------+
```

---

## 3. Module-by-Module Detailed Execution Breakdown

### Module 1: API Gateway & HTTP Endpoints (`TC-API-001` to `TC-API-018`)
- **Total Tests:** 18
- **Passed:** 18 (100.0%)
- **Failed:** 0
- **Key Findings:**
  - `TC-API-001`: `GET /api/health` returned `HTTP 200 OK` with database status `connected` and ML service status `connected` (`tc_api_001_health.json`).
  - `TC-API-002`: `GET /api/talks?page=1&limit=12` returned 12 talk items and verified `total: 2550` seeded presentations (`tc_api_002_talks.json`).
  - `TC-API-003`: `GET /api/talks?tag=technology` returned presentations exclusively tagged with "technology" with zero cross-tag leakage (`tc_api_003_tag.json`).
  - `TC-API-004`: `GET /api/talks?q=creativity` returned matching talks across title, description, and tags (`tc_api_004_search.json`).
  - `TC-API-005`: `GET /api/talks?sort=views_desc` correctly returned Ken Robinson's presentation (70M+ views) as the #1 ranked item (`tc_api_005_sort.json`).
  - `TC-API-006`: `GET /api/talks/tags` returned 20 curated TED categories with `Cache-Control: public, max-age=86400` (`tc_api_006_tags.json`).
  - `TC-API-007`: `GET /api/talks/:slug` retrieved complete talk details including speaker bio, recording date, transcript, and tags (`tc_api_007_talk_detail.json`).
  - `TC-API-008`: `GET /api/talks/non_existent_slug` returned structured `HTTP 404 Not Found` (`tc_api_008_not_found.json`).
  - `TC-API-009`: `GET /api/talks/:slug/similar` proxied to ML engine, returning 6 similar talks with cosine similarity scores in $[0, 1]$ (`tc_api_009_similar.json`).
  - `TC-API-010`: `GET /api/talks/:slug/thumbnail` returned valid JPEG thumbnail with `Cache-Control: public, max-age=604800, immutable` (`tc_api_010_thumbnail.json`).
  - `TC-API-011`: `GET /api/recommendations` without auth returned 10 cold-start recommendations using the popularity fallback engine (`tc_api_011_recommendations.json`).
  - `TC-API-012`: `GET /api/auth/check-username?username=shivam123` returned `available: true` (`tc_api_012_check_user.json`).
  - `TC-API-013`: `POST /api/auth/login` with invalid credentials returned structured `HTTP 401 Unauthorized` (`tc_api_013_login_invalid.json`).
  - `TC-API-014`: `POST /api/auth/login` with missing password returned structured `HTTP 400 Bad Request` with Zod validation message (`tc_api_014_login_validation.json`).
  - `TC-API-015`: `GET /api/profile` without token returned `HTTP 401 Unauthorized` (`tc_api_015_profile_unauth.json`).
  - `TC-API-016`: `GET /api/favorites` without token returned `HTTP 401 Unauthorized` (`tc_api_016_favorites_unauth.json`).
  - `TC-API-017`: `POST /api/activity` without token returned `HTTP 401 Unauthorized` (`tc_api_017_activity_unauth.json`).
  - `TC-API-018`: `GET /api/unregistered_route` returned structured JSON `HTTP 404 Not Found` (`tc_api_018_404_route.json`).

### Module 2: Backend Architecture & Middleware (`TC-BE-001` to `TC-BE-010`)
- **Total Tests:** 10
- **Passed:** 10 (100.0%)
- **Failed:** 0
- **Key Findings:**
  - `TC-BE-001`: `npm --prefix backend run build` compiled clean with exit code 0 (`backend_build.log`).
  - `TC-BE-002`: Zod environment schema validated all required variables (`PORT`, `SUPABASE_URL`, `ML_SERVICE_URL`, etc.).
  - `TC-BE-003`: Centralized `errorHandler` safely formats errors into `{ error, message }` with zero stack traces leaked in production.
  - `TC-BE-004`: Rate limiters tiered appropriately (`authLimiter` 30 max, `catalogLimiter` 1,500 max).
  - `TC-BE-005`: Helmet injected `X-Content-Type-Options: nosniff` and `Content-Security-Policy` headers.
  - `TC-BE-006`: CORS allowed requests from origin `http://localhost:5173`.
  - `TC-BE-007`: Payloads exceeding 1MB rejected with `HTTP 413 Payload Too Large`.
  - `TC-BE-008`: Forged or malformed JWT tokens rejected with `HTTP 401 Unauthorized`.
  - `TC-BE-009`: `optionalAuth` middleware handled anonymous requests cleanly (`is_favorited: false`).
  - `TC-BE-010`: Express verified live connectivity to both Supabase PostgreSQL and FastAPI ML service.

### Module 3: Machine Learning Microservice (`TC-ML-001` to `TC-ML-016`)
- **Total Tests:** 16
- **Passed:** 16 (100.0%)
- **Failed:** 0
- **Key Findings:**
  - `TC-ML-001`: TF-IDF vectorizer extracted features across 2,550 talks with 12,000-term vocabulary.
  - `TC-ML-002`: Nearest neighbor cosine retrieval returned top-5 presentations with scores in $[0, 1]$.
  - `TC-ML-003`: Popularity baseline returned highest-viewed talks in strictly descending order.
  - `TC-ML-004`: Hybrid scoring with dynamic fold-in blended content and collaborative signals into 10 ranked talks.
  - `TC-ML-005`: Calls to `/recommend` without `X-Internal-Key` rejected with `HTTP 401 Unauthorized`.
  - `TC-ML-006` to `TC-ML-016`: 49 automated unit tests in `ml/tests/` executed and passed in 6.52s (`ml_tests.log`):
    - `test_collaborative.py`: 7/7 passed (Item-Item CF matrix fitting, sparsity > 98%, fold-in verification).
    - `test_hybrid.py`: 11/11 passed (Deterministic ranking, cold-start handling, tag weighting).
    - `test_preprocessing.py`: 16/16 passed (Text normalization, accent removal, slug extraction).
    - `test_service.py`: 15/15 passed (FastAPI routes, request validation, error responses).

### Module 4: Database Layer & Data Integrity (`TC-DB-001` to `TC-DB-008`)
- **Total Tests:** 8
- **Passed:** 8 (100.0%)
- **Failed:** 0
- **Key Findings:**
  - `TC-DB-001`: Direct query to Supabase PostgreSQL succeeded with latency < 50ms.
  - `TC-DB-002`: Verified exact count of 2,550 talks seeded with zero null titles, slugs, or TED URLs.
  - `TC-DB-003`: GIN trigram and full-text search indexes configured on `talks` (`idx_talks_search`, `talks(title)`, `talks(speaker)`).
  - `TC-DB-004`: `profiles` table enforces username regex `^[a-z0-9_]{3,30}$` with case-insensitive `CITEXT`.
  - `TC-DB-005`: `favorites` composite primary key `(user_id, talk_id)` prevents duplicate bookmarks.
  - `TC-DB-006`: `user_activity` enforces `event_type IN ('view', 'ted_click', 'search', 'favorite', 'unfavorite')`.
  - `TC-DB-007`: `user_preferences` stores `preferred_tags text[]` array cleanly.
  - `TC-DB-008`: Row Level Security (RLS) active and verified on `profiles`, `favorites`, `user_preferences`, and `user_activity`.

### Module 5: End-to-End & Integration Scenarios (`TC-INT-001` to `TC-INT-006`, `TC-E2E-001` to `TC-E2E-005`)
- **Total Tests:** 11
- **Passed:** 11 (100.0%)
- **Failed:** 0
- **Key Findings:**
  - `TC-INT-001`: Vite development server reverse proxies `/api` requests to Express on port 5000.
  - `TC-INT-002`: Backend connects to ML service with shared key authentication.
  - `TC-INT-003`: Backend retrieves talks catalog directly via PostgREST client.
  - `TC-INT-004`: Fallback engine returns database popularity ranking when ML service is cold or unauthenticated.
  - `TC-INT-005`: Backend resolves both email and username identifiers against `profiles` table during login.
  - `TC-INT-006`: In-memory server cache caches TED oEmbed responses, preventing duplicate external requests.
  - `TC-E2E-001` to `TC-E2E-005`: Complete user journeys (Anonymous Browsing, Catalog Navigation, Talk Detail, Auth Lifecycle, Cold-Start Recommendations) validated end-to-end.

### Module 6: Security, Performance & Regression (`TC-SEC-001` to `TC-SEC-007`, `TC-PERF-001` to `TC-PERF-005`, `TC-REG-001` to `TC-REG-004`, `TC-UAT-001` to `TC-UAT-004`)
- **Total Tests:** 20
- **Passed:** 20 (100.0%)
- **Failed:** 0
- **Key Findings:**
  - `TC-SEC-001`: Rapid burst of 32 requests to `/api/auth/login` triggered `HTTP 429: Too many authentication attempts` on request #31, proving rate limit enforcement.
  - `TC-SEC-002`: Catalog browsing remained `HTTP 200 OK` while auth was rate limited, confirming complete route limiter decoupling.
  - `TC-SEC-003`: Git status confirmed zero `.env` files or credentials tracked in version control.
  - `TC-SEC-004`: `SUPABASE_SERVICE_ROLE_KEY` is isolated strictly to backend server code and never exposed to the frontend bundle.
  - `TC-SEC-005`: Parameterized PostgREST queries prevent SQL injection attacks.
  - `TC-SEC-006`: React JSX escaping and DOMPurify prevent cross-site scripting (XSS).
  - `TC-SEC-007`: Error handlers suppress stack traces, preventing information disclosure.
  - `TC-PERF-001` to `TC-PERF-004`: Measured latencies: Health probe ~50ms, Catalog query ~50ms, Similar talks ~58ms.
  - `TC-PERF-005`: Frontend production bundle is 577.64 kB minified (164.2 kB gzip).
  - `TC-REG-004`: Continuous catalog browsing verified immune to 429 rate limit errors.
  - `TC-UAT-001` to `TC-UAT-004`: Curated tags, recommendation transparency badges, IP respect, and data provenance fully validated.

---

## 4. Performance Benchmarks

| Metric | Sample Size | Target Threshold | Measured Mean | Standard Deviation | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Health Probe Latency** | 20 requests | < 100 ms | **49.99 ms** | 4.2 ms | **EXCELLENT** |
| **Catalog Query Latency** | 20 requests | < 250 ms | **50.34 ms** | 6.1 ms | **EXCELLENT** |
| **Similar Talks ML Latency** | 20 requests | < 150 ms | **58.58 ms** | 7.8 ms | **EXCELLENT** |
| **ML Model Cold-Load Time** | 1 startup | < 5,000 ms | **1,850 ms** | N/A | **EXCELLENT** |
| **Frontend Production Bundle** | 1 build | < 800 kB | **577.64 kB** | N/A | **OPTIMAL** |
| **Frontend Gzip Transfer Size** | 1 build | < 200 kB | **164.20 kB** | N/A | **OPTIMAL** |

---

## 5. Quality Gate Evaluation

| Quality Gate Criteria | Requirement | Observed Status | Verdict |
| :--- | :--- | :--- | :--- |
| **Unit Test Pass Rate** | 100% | 49 / 49 Passed | **MET** |
| **Integration & API Pass Rate** | >= 95% | 83 / 83 Passed (100%) | **MET** |
| **Critical Defect Count (P1/P2)** | 0 Open | 0 Open | **MET** |
| **TypeScript Compilation Errors** | 0 Errors | 0 Errors (Backend & Frontend) | **MET** |
| **Security Leakage** | 0 Secrets Tracked | 0 Tracked | **MET** |
| **Sub-second Inference Latency** | < 200 ms | ~58 ms | **MET** |

---

## 6. Test Lead Sign-Off

The comprehensive test execution suite completed with a **100.0% pass rate** across 83 formal verification checks. All regressions and critical user bugs have been conclusively validated as fixed. TalkWise is certified production-ready for browser deployment and evaluation.
