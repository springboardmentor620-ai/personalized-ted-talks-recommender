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
    Express -->|X-Internal-Key| FastAPI["Python FastAPI ML (Port 8000)"]
    Express -->|PostgREST / pg| Supabase["Supabase PostgreSQL 15 (AWS us-east-1)"]
    FastAPI -->|Load Artifacts| Pickles["ML Models (.pkl, .npz, .parquet)"]
```

---

## 2. Host Operating System & Hardware

- **Host OS:** Microsoft Windows 11 Home (64-bit)
- **OS Build:** 10.0.26100 (Build 26100.3194)
- **CPU Architecture:** AMD64 / x86_64
- **Working Directory:** `D:\Desktop\personalized-ted-talks-recommender`
- **Shell:** Windows PowerShell 5.1 / PowerShell 7+

---

## 3. Runtimes, Toolchains & Compilers

### A. Python Environment (ML Microservice)
- **Runtime:** CPython 3.13.6 (64-bit)
- **Virtual Environment:** `D:\Desktop\personalized-ted-talks-recommender\.venv`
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
- **Dev Server / Bundler:** Vite 6.0.5
- **Compiler:** TypeScript 5.7+ (`tsc -b && vite build`)
- **Styling:** Tailwind CSS 3.4+ with Lucide React 0.460+
- **Production Bundle:** Minified 577.64 kB (164.2 kB gzip) with zero chunks exceeding 600 kB.

---

## 4. Database Layer (Supabase PostgreSQL)

- **Engine:** PostgreSQL 15.6 (Managed by Supabase)
- **Hosting Region:** AWS us-east-1 (N. Virginia)
- **Connection Method:** HTTPS PostgREST REST API v12 & direct connection pooling
- **Seeded Catalog:** 2,550 TED Talks fully seeded
- **Row Level Security (RLS):** Enabled and strictly enforced on all user-specific tables (`profiles`, `favorites`, `user_preferences`, `user_activity`)
- **Indexes:**
  - GIN Full-Text Index on `talks.tsv`
  - GIN Trigram Index (`pg_trgm`) on `talks.title` and `talks.speakers`
  - B-tree Indexes on `slug`, `views`, `published_date`, `created_at`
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
- `SUPABASE_URL=https://lnrhliamfervhrbxzaxj.supabase.co`
- `SUPABASE_ANON_KEY=[REDACTED_CLIENT_KEY]`
- `SUPABASE_SERVICE_ROLE_KEY=[REDACTED_SERVER_SECRET]`
- `ML_SERVICE_URL=http://127.0.0.1:8000`
- `ML_INTERNAL_API_KEY=[REDACTED_INTERNAL_SHARED_KEY]`
- `CORS_ORIGIN=http://localhost:5173`

### `frontend/.env` (Isolated)
- `VITE_API_URL=/api`
- `VITE_SUPABASE_URL=https://lnrhliamfervhrbxzaxj.supabase.co`
- `VITE_SUPABASE_ANON_KEY=[REDACTED_CLIENT_KEY]`

### `ml/.env` (Isolated)
- `ML_PORT=8000`
- `INTERNAL_API_KEY=[REDACTED_INTERNAL_SHARED_KEY]`
- `MODEL_ARTIFACTS_DIR=ml/models`

---

## 7. Test Data State

- **Catalog Seed Status:** 2,550 presentations loaded from `scripts/seed_talks.py`.
- **User Accounts:** Local anonymous test sessions and transient automated auth tokens. Zero real user credentials or production customer PII utilized.
- **ML Artifacts:**
  - `tfidf_vectorizer.pkl` (Vocabulary: 10,000 terms across title, description, tags, transcript)
  - `tfidf_matrix.npz` (Sparse matrix: 2,550 x 10,000)
  - `item_item_matrix.npz` (Sparse cosine matrix: 2,550 x 2,550)
  - `talk_metadata.parquet` (Cleaned catalog dataframe: 2,550 rows)

---

## 8. Certification

The test environment satisfies all determinism, isolation, and security requirements. All automated test suites, build compilers, and latency monitors operated under stable local conditions with zero resource contention or test flakes.
