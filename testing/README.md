# TalkWise Quality Assurance & Testing Suite

Welcome to the official Quality Assurance and Testing directory for **TalkWise – Personalized TED Talks Recommendation System Using Machine Learning**, authored and led by **Shivam Yadav (Author, QA Lead & Test Owner)**.

This directory contains the complete, industry-standard QA artifacts, master test plans, structured test registers, requirements traceability matrices, defect logs, automated verification scripts, and raw execution evidence produced during the technical quality audit.

---

## 1. Directory Structure

```
testing/
├── README.md                              <- Directory index and execution guide (this file)
├── FINAL_QA_REPORT.md                     <- Comprehensive 19-section formal QA report
├── TEST_PLAN.md                           <- Master Test Plan (Scope, strategy, risks, schedule)
├── TEST_CASES.md                          <- 75+ Detailed formal test specifications
├── test_cases.csv                         <- Tabular machine-readable test cases register
├── TEST_INVENTORY.md                      <- Component, API, ML, and database test asset inventory
├── TEST_EXECUTION_REPORT.md               <- Empirical results, logs, and performance benchmarks
├── DEFECT_REGISTER.md                     <- Bug tracking log, root cause analysis, verification
├── REQUIREMENTS_TRACEABILITY_MATRIX.md    <- End-to-end requirement-to-test mapping matrix
├── TEST_ENVIRONMENT.md                   <- Hardware, runtime, network, and secret configuration
├── TEST_SUMMARY.md                       <- Executive dashboard, pass rates, and sign-off
├── run_comprehensive_qa.py                <- Master automated live test execution harness
│
├── evidence/                              <- Raw verification outputs and logs
│   ├── api_responses/                     <- Formatted JSON payloads from live API endpoints
│   ├── build_outputs/                     <- Compiler logs (frontend Vite build & backend tsc)
│   ├── logs/                              <- Automated test suite logs (ML 49 unit tests)
│   └── screenshots/                       <- Verified visual and browser artifacts
│
├── summary/
│   └── execution_summary.json             <- Machine-readable execution metrics and latencies
│
├── test_plan/                             <- Subfolder mirrors for modular navigation
├── test_cases/
├── test_inventory/
├── execution_results/
├── defect_register/
├── traceability/
└── environment/
```

---

## 2. Document Quick Links

| Document | Purpose & Description | Status |
| :--- | :--- | :--- |
| **[FINAL_QA_REPORT.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/FINAL_QA_REPORT.md)** | The definitive 19-section QA sign-off document for engineering stakeholders. | Certified |
| **[TEST_PLAN.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/TEST_PLAN.md)** | Strategy, scope, test tools, entrance/exit criteria, and resource allocation. | Baseline |
| **[TEST_CASES.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/TEST_CASES.md)** | Granular test cases across FE, BE, API, ML, DB, Security, and Regression. | 83 Checks |
| **[test_cases.csv](file:///d:/Desktop/personalized-ted-talks-recommender/testing/test_cases.csv)** | CSV export of all test cases, objectives, procedures, and pass/fail states. | Machine-Readable |
| **[TEST_INVENTORY.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/TEST_INVENTORY.md)** | Catalog of tested modules, endpoints, ML algorithms, and database objects. | Inventory |
| **[TEST_EXECUTION_REPORT.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/TEST_EXECUTION_REPORT.md)** | Empirical test execution logs, latency measurements, and quality gate results. | 100% Passed |
| **[DEFECT_REGISTER.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/DEFECT_REGISTER.md)** | Catalog of closed defects (`BUG-001`, `BUG-002`, `BUG-003`) and architectural notes. | 0 Open Bugs |
| **[REQUIREMENTS_TRACEABILITY_MATRIX.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/REQUIREMENTS_TRACEABILITY_MATRIX.md)** | Bidirectional matrix mapping REQ-001 through REQ-018 to formal test cases. | 100% Traced |
| **[TEST_ENVIRONMENT.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/TEST_ENVIRONMENT.md)** | Complete runtime specification (Node 26, Python 3.13, Vite 6, Supabase PG 15). | Certified |
| **[TEST_SUMMARY.md](file:///d:/Desktop/personalized-ted-talks-recommender/testing/TEST_SUMMARY.md)** | Executive summary dashboard and high-level distribution breakdown. | Executive Summary |

---

## 3. How to Run the Automated QA Harness

To execute the automated end-to-end verification suite across all operational services:

### Pre-requisites
Ensure the three background services are running:
1. **ML Service:**
   ```powershell
   $env:PYTHONPATH="ml/src;."
   .venv\Scripts\uvicorn.exe ml.service.main:app --host 127.0.0.1 --port 8000
   ```
2. **Express Backend API:**
   ```powershell
   cd backend
   node dist/index.js
   ```
3. **Frontend Vite Dev Server:**
   ```powershell
   cd frontend
   npm run dev -- --host 127.0.0.1 --port 5173
   ```

### Execute Test Harness
From the repository root, run:
```powershell
.venv\Scripts\python.exe -u testing\run_comprehensive_qa.py
```

### Outputs Produced
- Terminal test progression with pass/fail badges.
- Formatted response payloads in `testing/evidence/api_responses/`.
- Updated test registry in `testing/test_cases.csv`.
- Machine-readable execution summary in `testing/summary/execution_summary.json`.

---

## 4. Key QA Verification Highlights

- **83 / 83 Tests Passed (100.0% Pass Rate)**
- **49 / 49 Python ML Unit Tests Passed (in 6.52 seconds)**
- **2,550 TED Talks Catalog fully verified seeded in Supabase PostgreSQL**
- **Catalog Browsing Rate Limiting Bug (`BUG-001`) conclusively validated as resolved**
- **Password Reset Flow (`BUG-002`) and Login JSON Error (`BUG-003`) verified as fixed**
- **Mean API Latency:** Health probe ~50ms, Catalog query ~50ms, ML inference ~58ms
- **Zero Secrets or Credentials Tracked in Git**
