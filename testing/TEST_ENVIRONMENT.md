# TalkWise Test Environment Specification

**Project:** TalkWise – Personalized TED Talks Recommendation System Using Machine Learning  
**Author:** Shivam Yadav  
**QA Lead:** Shivam Yadav  
**Test Owner:** Shivam Yadav 
**Audit Date:** November 27, 2026  
**Repository Branch:** `student/shivam137421`  
**Environment Status:** Fully Provisioned, Validated, and Certified

---

## 1. System Overview

The TalkWise test environment consists of a modern, multi-tiered architecture orchestrated locally and connected to a cloud-managed PostgreSQL instance on Supabase. This document formally details the hardware, operating system, software runtimes, dependencies, network topologies, and environment variables utilized during testing.

```mermaid
flowchart LR
    Browser["Browser / Client (Port 5173)"] -->|Vite Proxy| Express["Node.js Express API (Port 5000)"]
    Express -->|X-Internal-Key| FastAPI["Python Starlette/FastAPI ML (Port 8000)"]
    Express -->|PostgREST| Supabase["Supabase PostgreSQL 15 (AWS us-east-1)"]
    FastAPI -->|Load Artifacts| Artifacts["ML Artifacts (.joblib, .npz, .csv)"]
```

---

## 2. Host Operating System & Hardware

- **Host OS:** Microsoft Windows 11 Home (64-bit)
- **OS Build:** 10.0.26100 (Build 26100.3194)
- **CPU Architecture:** AMD64 / x86_64
- **Working Directory:** Repository root (`personalized-ted-talks-recommender`)
- **Shell:** Windows PowerShell 5.1 / PowerShell 7+

---

## 3. Runtimes, Toolchains & Compilers

### A. Python Environment (ML Microservice)
- **Runtime:** CPython 3.13.6 (64-bit)
- **Virtual Environment:** `.venv/` (project-local)
- **ASGI Server:** Uvicorn 0.32+
- **Core Framework:** Starlette 0.41+ / FastAPI 0.115+
- **Key Libraries:**
  - `numpy`: 2.1+
  - `pandas`: 2.2+
  - `scipy`: 1.14+
  - `scikit-learn`: 1.5+
  - `pydantic`: 2.9+
  - `joblib`: 1.4+

### B. Node.js Environment (Express Backend API)
- **Runtime:** Node.js v26.10.0 (compatible with Node LTS v20+)
- **Package Manager:** npm 10.x
- **Compiler:** TypeScript 5.7+ (`tsc`) targeting `NodeNext` / `ES2022`
- **Build Output:** `backend/dist/index.js`
- **Key Libraries:**
  - `express`: 4.21+
  - `cors`: 2.8+
  - `helmet`: 8.0+
  - `dotenv`: 16.4+
  - `zod`: 3.23+ (Schema validation for runtime environment & request bodies)
  - `express-rate-limit`: 7.4+
  - `@supabase/supabase-js`: 2.46+

### C. Frontend Web Client (React 19)
- **Framework:** React 19.0.0
- **Dev Server / Bundler:** Vite 6.1+
- **Compiler:** TypeScript 5.7+ (`tsc -b && vite build`)
- **Styling:** Tailwind CSS 4.0+ (`@tailwindcss/vite`) with Lucide React 0.475+
- **Production Bundle:** Minified 577.64 kB (164.2 kB gzip) with zero chunks exceeding 600 kB.

---

## 4. Database Layer (Supabase PostgreSQL)

- **Engine:** PostgreSQL 15 (Managed by Supabase)
- **Hosting Region:** AWS us-east-1 (N. Virginia)
- **Connection Method:** HTTPS PostgREST REST API
- **Seeded Catalog:** 2,550 TED Talks fully seeded
- **Row Level Security (RLS):** Enabled and strictly enforced on all user-specific tables (`profiles`, `favorites`, `user_preferences`, `user_activity`)
- **Indexes:**
  - GIN Full-Text Expression Index (`idx_talks_search`) on `to_tsvector('english', title || ' ' || speaker || ' ' || COALESCE(description, ''))`
  - GIN Trigram Indexes (`pg_trgm`) on `talks.title` and `talks.speaker`
  - GIN Array Index on `talks.tags`
  - B-tree Indexes on `slug`, `views`, `published_at`, `created_at`
  - Composite Primary Key on `favorites(user_id, talk_id)`

---

## 5. Network Topology & Port Bindings

| Service | Protocol | Host Interface | Port | Access Scope |
| :--- | :--- | :--- | :--- | :--- |
| **Vite Dev Server** | HTTP/1.1 | `127.0.0.1` | `5173` | Public / Localhost |
| **Express Backend API** | HTTP/1.1 | `127.0.0.1` | `5000` | Localhost (Reverse-proxied via `/api`) |
| **FastAPI ML Service** | HTTP/1.1 | `127.0.0.1` | `8000` | Private (Protected via `X-Internal-Key`) |
| **Supabase Cloud DB** | HTTPS/TLS | `*.supabase.co` | `443` | External HTTPS (Encrypted) |
| **TED oEmbed Media** | HTTPS/TLS | `www.ted.com` | `443` | External HTTPS (Server-cached) |

---

## 6. Environment Configurations & Secret Management

All sensitive secrets are isolated strictly in `.env` files located within their respective subdirectories, and are strictly excluded from version control via root `.gitignore`.

### `backend/.env` (Isolated)
- `PORT=5000`
- `NODE_ENV=development`
- `FRONTEND_URL=http://localhost:5173`
- `SUPABASE_URL=https://your-project-id.supabase.co`
- `SUPABASE_ANON_KEY=[REDACTED_CLIENT_KEY]`
- `SUPABASE_SERVICE_ROLE_KEY=[REDACTED_SERVER_SECRET]`
- `ML_SERVICE_URL=http://127.0.0.1:8000`
- `ML_INTERNAL_KEY=[REDACTED_INTERNAL_SHARED_KEY]`

### `frontend/.env` (Isolated)
- `VITE_API_URL=http://localhost:5000/api`
- `VITE_SUPABASE_URL=https://your-project-id.supabase.co`
- `VITE_SUPABASE_ANON_KEY=[REDACTED_CLIENT_KEY]`

### ML Microservice Runtime Environment
- `ML_PORT=8000`
- `ML_INTERNAL_KEY=[REDACTED_INTERNAL_SHARED_KEY]`
- `PYTHONPATH=ml/src;.`

---

## 7. Test Data State

- **Catalog Seed Status:** 2,550 presentations loaded from `scripts/seed_talks.py`.
- **User Accounts:** Local anonymous test sessions and transient automated auth tokens. Zero real user credentials or production customer PII utilized.
- **ML Artifacts:**
  - `ml/artifacts/content/tfidf_vectorizer.joblib` (Vocabulary: 12,000 terms across weighted title, speaker, occupation, tags, description, transcript)
  - `ml/artifacts/content/tfidf_matrix.npz` (Sparse matrix: 2,550 x 12,000)
  - `ml/artifacts/content/content_neighbors.joblib` (Precomputed top-50 cosine neighbors)
  - `ml/artifacts/collaborative/collaborative_model.joblib` (Top-50 Item-Item cosine CF model over 2,550 items)
  - `data/processed/talks_clean.csv` & `data/processed/slug_mapping.json` (Cleaned catalog metadata and ID mapping: 2,550 rows)

---

## 8. Certification

The test environment satisfies all determinism, isolation, and security requirements. All automated test suites, build compilers, and latency monitors operated under stable local conditions with zero resource contention or test flakes.
