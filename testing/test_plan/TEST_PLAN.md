# TalkWise — Master Test Plan

**Document ID:** TP-TALKWISE-001  
**Version:** 1.0.0  
**Project:** TalkWise — Personalized TED Talks Recommendation System  
**Repository:** `D:\Desktop\personalized-ted-talks-recommender`  
**Branch:** `student/shivam137421`  
**Author:** Shivam Yadav  
**QA Lead:** Shivam Yadav  
**Test Owner:** Shivam Yadav  
**Date:** 2026-11-27  
**Status:** Approved / Active  

---

## 1. Introduction

### 1.1. Purpose
This document provides the formal Test Plan for **TalkWise**, an intelligent personalized recommendation system built on 2,550 TED presentations and 129,557 authentic implicit user interactions. The test plan defines the testing strategy, scope, environment, tools, methodologies, pass/fail criteria, risks, and execution schedule to ensure production quality, mathematical rigor, and architectural robustness.

### 1.2. Scope of Testing

#### In-Scope:
- **Frontend Layer**: React 19 SPA, Tailwind CSS 4, routing, component rendering, form validation, state management, and responsive layout.
- **Backend API Gateway**: Node.js Express REST API, Zod request validation, JWT authentication, tiered rate limiting, Helmet headers, CORS policies, and centralized error handling.
- **Machine Learning Microservice**: Python 3.13 FastAPI microservice, weighted TF-IDF vectorizer, Item-Item Cosine collaborative filtering, adaptive hybrid scoring, candidate exclusion, and fold-in latency.
- **Database Layer**: Supabase PostgreSQL 15, schema constraints, GIN trigram and full-text indexes, and Row Level Security (RLS) policies.
- **Integration**: Frontend-to-Backend proxy, Backend-to-ML communication, Backend-to-Supabase PostgREST queries, and database popularity fallback mechanisms.
- **Security**: Secret isolation, brute-force protection, SQL injection prevention, XSS prevention, and non-disclosure of private credentials.
- **Performance**: Service startup times, inference latency, API response times, and bundle sizes.

#### Out-of-Scope:
- Third-party infrastructure stress testing (e.g. attempting DDoS on Supabase Cloud or Brevo SMTP servers).
- Modifying production user accounts or altering production database migrations.
- Commercial payment gateway testing (not applicable to this academic/educational platform).

---

## 2. System Architecture & Component Mapping

```text
+-------------------------------------------------------------+
|                      Client Web Browser                     |
|         (React 19 + TypeScript + Vite + Tailwind CSS 4)     |
+-------------------------------------------------------------+
                              |
                     HTTPS / REST API / JWT
                              v
+-------------------------------------------------------------+
|                  Express API Gateway (Port 5000)            |
|       (Zod Validation + Rate Limiters + Supabase Auth)      |
+-------------------------------------------------------------+
        |                                             |
   PostgreSQL RLS                                X-Internal-Key
        v                                             v
+-----------------------+             +-------------------------------+
|   Supabase Postgres   |             |   FastAPI ML Service (8000)   |
| (5 Relational Tables) |             |  (TF-IDF + Cosine CF + Hybrid)|
+-----------------------+             +-------------------------------+
```

---

## 3. Test Strategy & Methodologies

### 3.1. Testing Types
1. **Static Analysis & Type Checking**: TypeScript compilation (`tsc`) on backend and frontend to catch type mismatches before runtime.
2. **Unit Testing**: Isolated verification of data cleaning, text normalization, mathematical formulas, and ranking metrics.
3. **Integration Testing**: Verifying end-to-end communication across microservice boundaries, authentication handshakes, and database queries.
4. **API Testing**: Functional validation of HTTP verbs, status codes, payload contracts, validation schemas, and unauthorized request behavior.
5. **Security Testing**: Verification of secret isolation, brute-force rate-limiting thresholds, and token requirements.
6. **Performance Benchmarking**: Response time and latency measurements across critical user paths.
7. **Regression Testing**: Re-running all pre-existing and newly developed tests to prevent regressions.
8. **End-to-End User Journey Verification**: Validating realistic user workflows from initial landing to talk discovery.

### 3.2. Test Case Identifier Taxonomy
Every test case is uniquely identified using industry-standard prefixes:
- `TC-FE-xxx`: Frontend Single-Page Application
- `TC-BE-xxx`: Backend API Gateway & Middleware
- `TC-API-xxx`: REST API Endpoints
- `TC-ML-xxx`: Machine Learning & Recommendation Engine
- `TC-DB-xxx`: Database Schema, Constraints & RLS
- `TC-INT-xxx`: Inter-service Integration & Fallbacks
- `TC-E2E-xxx`: End-to-End User Journeys
- `TC-SEC-xxx`: Security, Authentication & Secret Protection
- `TC-PERF-xxx`: Performance, Latency & Bundle Size
- `TC-REG-xxx`: Regression Verification
- `TC-UAT-xxx`: User Acceptance & Domain Fidelity

---

## 4. Test Environment & Prerequisites

| Environment Component | Specification |
| :--- | :--- |
| **Operating System** | Windows 11 Home (64-bit) |
| **Python Runtime** | Python 3.13.6 (64-bit) in isolated `.venv` |
| **Node.js Runtime** | Node.js v20+ / v26.10.0 |
| **Package Managers** | npm 10+, pip |
| **Database** | Supabase PostgreSQL 15 (`https://lnrhliamfervhrbxzaxj.supabase.co`) |
| **ML Microservice** | FastAPI / Uvicorn listening on `127.0.0.1:8000` |
| **Backend API Gateway** | Express / Node.js listening on `127.0.0.1:5000` |
| **Frontend Web App** | React 19 / Vite listening on `127.0.0.1:5173` |

---

## 5. Pass / Fail Criteria

### 5.1. Test Case Pass Criteria
A test case is marked **PASS** if and only if:
1. The execution procedure is completed in full.
2. The actual result matches all criteria defined in the expected result.
3. No unhandled exceptions, server crashes, or data corruption occurred.
4. Output evidence is logged and saved in `testing/evidence/`.

### 5.2. Test Case Fail Criteria
A test case is marked **FAIL** if:
1. The actual response, status code, or data schema diverges from specification.
2. A defect is identified (logged immediately in `testing/DEFECT_REGISTER.md`).

### 5.3. Blocked / Not Run Criteria
- **BLOCKED**: External dependency is offline or inaccessible without user interaction.
- **NOT RUN**: Safe test conditions could not be established without violating project safety constraints.

---

## 6. Roles & Responsibilities

- **Shivam Yadav (QA Lead & Test Owner)**: Test plan design, test case authoring, automated execution, evidence preservation, and report compilation.
- **Shivam Yadav (Full-Stack & ML Engineering Lead)**: Defect review, architectural consultation, and root cause analysis.
- **Project Stakeholder / Mentor**: Final review and sign-off on release readiness.
