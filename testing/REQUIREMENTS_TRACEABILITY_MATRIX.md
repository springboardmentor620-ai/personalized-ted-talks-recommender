# TalkWise Requirements Traceability Matrix (RTM)

**Project:** TalkWise – Personalized TED Talks Recommendation System  
**Author:** Shivam Yadav  
**QA Lead:** Shivam Yadav  
**Test Owner:** Shivam Yadav 
**Audit Date:** November 27, 2026  
**Repository Branch:** `student/shivam137421`  
**Test Cycle:** 1.0.0 Comprehensive Quality Audit  
**Total Requirements:** 18  
**Verification Status:** 18/18 Verified (100% Traceability & Test Coverage)

---

## 1. Overview and Traceability Methodology

The Requirements Traceability Matrix (RTM) establishes bidirectional traceability between system functional/non-functional requirements, architectural design components, and the 75+ formal test cases designed and executed during this QA audit. 

Each requirement is mapped to:
1. **Requirement ID & Description:** Authoritative feature specification.
2. **Category / Tier:** Frontend, Backend, ML, Database, Security, or Performance.
3. **Mapped Test Case IDs:** Test cases explicitly exercising the requirement.
4. **Execution Status:** PASS, FAIL, BLOCKED, or NOT RUN.
5. **Traceability Evidence:** Associated log files, JSON payloads, or unit test targets.

---

## 2. Requirements Traceability Table

| Req ID | Requirement Description | Tier | Associated Test Cases | Test Type | Status | Evidence Reference |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **REQ-001** | Full catalog presentation of 2,550 curated TED Talks with pagination, sorting, and metadata display. | Database / API / FE | `TC-DB-002`, `TC-API-002`, `TC-FE-002`, `TC-E2E-001` | Integration / Data Integrity | **PASS** | `tc_api_002_talks.json`, Supabase database query |
| **REQ-002** | Real-time topic filtering across 20 curated TED categories with dynamic counts and Cache-Control headers. | Backend API / FE | `TC-API-003`, `TC-API-006`, `TC-FE-003`, `TC-UAT-001` | API / Performance / UAT | **PASS** | `tc_api_003_tag.json`, `tc_api_006_tags.json` |
| **REQ-003** | Sub-second natural language and keyword search matching across talk titles, descriptions, and tag arrays. | Database / API / ML | `TC-API-004`, `TC-DB-003`, `TC-ML-015`, `TC-FE-004` | Full-Text / Trigram Search | **PASS** | `tc_api_004_search.json`, GIN index inspection |
| **REQ-004** | Multilingual, unicode, and accent-insensitive text normalization for search and tokenization. | ML Engine | `TC-ML-015`, `TC-ML-016`, `TC-REG-001` | Unit / Preprocessing | **PASS** | `ml_tests.log` (`test_preprocessing.py`) |
| **REQ-005** | Dynamic thumbnail pre-hydration via TED oEmbed protocol with 7-day browser caching and in-memory server cache. | Backend / Proxy | `TC-API-010`, `TC-INT-006`, `TC-FE-006`, `TC-E2E-002` | API / Caching / Resilience | **PASS** | `tc_api_010_thumbnail.json`, Cache-Control header |
| **REQ-006** | Presentation detail inspection displaying speaker biography, recording date, full transcript, and views. | Frontend / API | `TC-API-007`, `TC-FE-005`, `TC-E2E-003` | Functional / E2E | **PASS** | `tc_api_007_talk_detail.json` |
| **REQ-007** | Content-based recommendation engine utilizing TF-IDF weighted vector space and nearest-neighbor cosine similarity. | ML Microservice | `TC-ML-001`, `TC-ML-002`, `TC-API-009`, `TC-E2E-003` | ML Retrieval / Algorithmic | **PASS** | `tc_api_009_similar.json`, `EV-ML-002` |
| **REQ-008** | Item-Item Collaborative Filtering matrix fitting with cosine similarity on interaction history (>98% sparsity). | ML Microservice | `TC-ML-006`, `TC-ML-007`, `TC-ML-008`, `TC-REG-001` | Collaborative Filtering | **PASS** | `ml_tests.log` (`test_collaborative.py`) |
| **REQ-009** | Personalized hybrid scoring with dynamic fold-in blending content and collaborative signals into ranked top-k lists. | ML Microservice | `TC-ML-004`, `TC-ML-010`, `TC-REG-001` | Hybrid Scorer | **PASS** | `ml_tests.log` (`test_hybrid.py`), `TC-ML-004` |
| **REQ-010** | Graceful cold-start recommendation strategy for anonymous users via topic preferences and database view popularity. | ML / Backend / DB | `TC-ML-011`, `TC-ML-012`, `TC-API-011`, `TC-INT-004`, `TC-E2E-005` | Failover & Fallback Engine | **PASS** | `tc_api_011_recommendations.json`, `TC-INT-004` |
| **REQ-011** | Recommendation transparency providing explainable badges ("Similar to favorites", "Trending", "Topic Match"). | Frontend / UI | `TC-UAT-002`, `TC-FE-009` | User Acceptance / UX | **PASS** | Recommendation card badge inspection |
| **REQ-012** | Dual-identifier user authentication supporting login with either username or registered email address. | Backend Auth / DB | `TC-API-012`, `TC-INT-005`, `TC-FE-007` | Auth Integration | **PASS** | `tc_api_012_check_user.json`, `auth.ts` |
| **REQ-013** | Dedicated password reset lifecycle with token recovery, confirmation inputs, and Supabase Auth synchronization. | Frontend / Auth | `TC-FE-008`, `TC-E2E-004` | Security & E2E Auth | **PASS** | `ResetPassword.tsx`, zero-error build |
| **REQ-014** | Secure user profile and topic preference management with Supabase Row Level Security (RLS) isolation. | Database / API | `TC-API-015`, `TC-DB-007`, `TC-DB-008`, `TC-FE-011` | Authorization & RLS | **PASS** | `tc_api_015_profile_unauth.json`, RLS check |
| **REQ-015** | Interactive favorites bookmarking with composite primary key deduplication and optimistic UI state updates. | Database / API / FE | `TC-API-016`, `TC-DB-005`, `TC-FE-010` | Database Integrity | **PASS** | `tc_api_016_favorites_unauth.json`, schema |
| **REQ-016** | Privacy-preserving user activity logging with event type check constraints and authorization boundary enforcement. | Database / API | `TC-API-017`, `TC-DB-006`, `TC-DB-008` | Audit & DB Constraints | **PASS** | `tc_api_017_activity_unauth.json`, check constraint |
| **REQ-017** | Tiered rate limiting protecting sensitive auth routes (30/15m) without restricting catalog browsing (1500/15m). | Backend Middleware | `TC-SEC-001`, `TC-SEC-002`, `TC-BE-004`, `TC-REG-004` | Security & Availability | **PASS** | 32-request burst test (`EV-SEC-001`), `TC-REG-004` |
| **REQ-018** | Comprehensive defense-in-depth security (Helmet headers, strict CORS, service key isolation, zero secret leakage). | DevOps / Security | `TC-SEC-003`, `TC-SEC-004`, `TC-SEC-005`, `TC-SEC-006`, `TC-SEC-007`, `TC-BE-005`, `TC-BE-006` | Static & Dynamic Security | **PASS** | Git status, `.gitignore`, HTTP header audit |

---

## 3. Requirement Coverage Statistics

- **Total Functional Requirements:** 14 (77.8%)
- **Total Non-Functional Requirements (Security / Performance):** 4 (22.2%)
- **Requirements with >= 2 Test Cases:** 18 (100.0%)
- **Requirements Passed:** 18 (100.0%)
- **Requirements Failed:** 0 (0.0%)
- **Requirements Blocked:** 0 (0.0%)

---

## 4. Verification Conclusion

The TalkWise application exhibits 100% bidirectional traceability. Every functional specification from database seeding to hybrid machine learning inference and defense-in-depth security is backed by concrete, executable test cases with logged evidence.
