# TalkWise — Personalized TED Talks Recommendation System

> A production-grade, full-stack recommendation engine combining TF-IDF content modeling, implicit collaborative filtering, and adaptive hybrid blending across 2,550 TED talks.

---

## 1. Project Title & Description

**TalkWise** is a personalized recommendation platform built to help lifelong learners navigate TED presentations through machine learning. It integrates a React 19 single-page application, a Node.js Express API gateway, a Python FastAPI microservice, and a Supabase PostgreSQL database to provide transparent, real-time talk recommendations tailored to each user's unique interests and interaction history.

---

## 2. Project Overview

TalkWise addresses the challenge of information overload in open educational video catalogs. Rather than relying solely on popularity rankings or basic keyword tags, TalkWise implements a three-tier recommendation pipeline:

1. **Content-Based Filtering**: Analyzes lexical and semantic similarities across titles, descriptions, speaker themes, and complete spoken transcripts using weighted TF-IDF vectorization.
2. **Collaborative Filtering**: Discovers latent cross-user preference patterns from 129,557 authentic user favorite records using Item-Item Cosine collaborative filtering.
3. **Adaptive Hybrid Blending**: Dynamically weights content and collaborative signals based on each user's interaction maturity, resolving both user and item cold-start problems.

---

## 3. Problem Statement

With thousands of recorded TED presentations covering science, technology, design, humanities, and global challenges, users frequently encounter choice paralysis:

- **Lexical Limitations**: Simple keyword search cannot identify conceptual commonalities across speeches that use distinct vocabularies to discuss related themes.
- **Popularity Bias**: Top-viewed talks dominate standard discovery feeds, suppressing high-quality niche talks (popularity baselines cover less than 2% of the catalog).
- **Cold-Start Vulnerability**: Pure collaborative filtering models fail completely on newly released talks that lack historical favorites (achieving 0.0000 recall on cold-start talks).
- **Latency & Explainability**: Users require instantaneous recommendations (< 50ms) along with clear explanations of why a particular presentation was suggested.

---

## 4. Project Objectives

- **Production-Ready Implementation**: Deliver a fully functioning, end-to-end application (React frontend, Express API gateway, FastAPI ML microservice, Supabase PostgreSQL, and Supabase Auth) rather than an isolated ML notebook or static mockup.
- **Empirically Evaluated Machine Learning**: Train, tune, and evaluate multiple recommendation strategies across five independent random seeds using industry-standard ranking metrics (Precision@K, Recall@K, NDCG@K, MAP@K, and Catalog Coverage).
- **Dual Cold-Start Resilience**: Solve the user cold-start dilemma via an onboarding topic selection flow and solve the item cold-start dilemma via automated fallback to content similarity vectors.
- **System Fault Tolerance**: Ensure zero broken interfaces by implementing an automated PostgreSQL popularity fallback if the machine learning microservice is temporarily offline.
- **Strict Data Integrity**: Reject all data fabrication. Treat unobserved user feedback strictly as missing implicit signal without inventing artificial ratings or interaction records.

---

## 5. Main Features

- **Adaptive Hybrid Scoring**: Modulates collaborative and content weights based on user interaction volume:
  - $\alpha = 0.00$ for cold-start users (100% topic-preference content vectors).
  - $\alpha = 0.25$ for users with 1–2 favorite talks.
  - $\alpha = 0.50$ for users with 3–4 favorite talks.
  - $\alpha = 0.65$ for users with 5+ favorite talks.
- **Sub-2ms Fold-in Latency**: Item-Item cosine similarity matrices are truncated to top-50 nearest neighbors and stored in compact CSR format, enabling instant personalized recommendations without retraining.
- **Explainable Recommendations**: Every recommended talk includes an honest, signal-derived explanation badge (e.g., *"Similar to 'Do schools kill creativity?' (topics: education, creativity)"*).
- **Dual-Identifier Authentication**: Users can register and sign in using either a custom unique username or an email address, with secure 8-digit email OTP verification via Brevo SMTP and Google OAuth 2.0 support.
- **Interactive Catalog Browsing**: Search across all 2,550 talks with full-text matching, topic chips, sorting options (most viewed, recently published, title, duration), and pagination.
- **Tiered Rate Limiting & Media Caching**: Sensitive authentication endpoints are protected by strict rate limits (30 attempts / 15 min), while catalog browsing supports high throughput (1,500 req / 15 min) with HTTP `Cache-Control` headers and client-side thumbnail deduplication.
- **Non-Hosting External Forwarding**: Respects TED licensing by linking out to official `ted.com` video pages in new tabs (`rel="noopener noreferrer"`) while logging user interaction events asynchronously.

---

## 6. Technology Stack

| Tier | Technologies | Purpose |
| :--- | :--- | :--- |
| **Frontend SPA** | React 19, TypeScript, Vite, Tailwind CSS 4, Lucide React, `@supabase/supabase-js` | Single-page application, responsive user interface, and client auth state |
| **API Gateway** | Node.js, Express, TypeScript, Zod, Helmet, `express-rate-limit`, CORS | Request validation, rate limiting, Supabase JWT verification, and ML proxying |
| **ML Microservice** | Python 3.13, FastAPI, Starlette, Uvicorn, scikit-learn, SciPy, NumPy, Joblib | TF-IDF vectorization, sparse cosine neighbor tables, and hybrid ranking engine |
| **Database & Auth** | Supabase Cloud (PostgreSQL 15), Supabase GoTrue Auth, Brevo SMTP | Relational data persistence, Row Level Security (RLS), and email OTP delivery |
| **DevOps & Containers** | Docker (multi-stage builds), Render (`render.yaml`), Vercel (`vercel.json`) | Infrastructure blueprints for cloud deployment and proxy routing |

---

## 7. System Architecture

```mermaid
flowchart TD
    User([Client Browser])

    subgraph Tier1["Frontend Client (Port 5173 / Vercel)"]
        ReactApp["React 19 + TypeScript + Vite"]
        Tailwind["Tailwind CSS 4 Responsive UI"]
        AuthClient["@supabase/supabase-js Client"]
    end

    subgraph Tier2["API Gateway (Port 5000 / Render)"]
        Express["Node.js Express + TypeScript"]
        ZodValidator["Zod Schema Validation"]
        RateLimiter["Tiered Rate Limiters & Helmet"]
        FallbackEngine["PostgreSQL Popularity Fallback Engine"]
    end

    subgraph Tier3["ML Microservice (Port 8000 / Render)"]
        FastAPI["FastAPI / Starlette ASGI Service"]
        HybridScorer["Adaptive Hybrid Scoring Engine"]
        ContentVec["Weighted TF-IDF Engine (2,550 Talks)"]
        CollabCF["Item-Item Cosine CF (129,557 Interactions)"]
    end

    subgraph Tier4["Persistence Layer (Supabase Cloud)"]
        Postgres[(PostgreSQL 15 Database)]
        RLS["Row Level Security Policies"]
        AuthService["Supabase Auth (Email OTP, Google OAuth)"]
    end

    User -->|HTTPS| ReactApp
    ReactApp -->|REST API Requests| Express
    ReactApp -->|Auth Lifecycle| AuthService
    Express -->|X-Internal-Key Auth| FastAPI
    Express -->|Authenticated User JWT / RLS| Postgres
    FallbackEngine -.->|On ML Outage| Postgres
    FastAPI --> HybridScorer
    HybridScorer --> ContentVec
    HybridScorer --> CollabCF
```

---

## 8. How the Recommendation System Works

### Content-Based Model
The content pipeline extracts a rich representation of each presentation by weighting distinct metadata fields:
- **Title** ($3.0\times$ weight): Captures central thematic focus.
- **Tags** ($2.5\times$ weight): Captures curated topic categories.
- **Description** ($1.5\times$ weight): Captures contextual summaries.
- **Transcript** ($1.0\times$ weight): Captures complete spoken vocabulary.

Features are processed using sublinear TF scaling (`sublinear_tf=True`) and unigram/bigram n-grams, producing a 5,000-dimensional sparse feature space. Precomputed top-50 nearest neighbors are stored in a compact index (9.6 MB) for instant semantic similarity lookups.

### Collaborative Filtering Model
Trained on 129,557 implicit interaction records where users marked presentations as personal favorites. Because implicit interaction data contains no negative feedback, unobserved entries are modeled as unknown interests rather than explicit dislikes. Item-Item Cosine similarity is computed across talk interaction vectors:

$$\text{sim}(i, j) = \frac{\mathbf{r}_i \cdot \mathbf{r}_j}{\|\mathbf{r}_i\|_2 \|\mathbf{r}_j\|_2}$$

For each talk, only the top 50 most similar neighbors are retained. The resulting sparse model occupies just 0.35 MB of RAM and scores fold-in user profiles in sub-2ms time without retraining.

### Adaptive Hybrid Formula
When a user requests recommendations, candidate talks are scored by blending collaborative and content signals:

$$S(t) = \alpha \cdot S_{\text{collab}}(t) + (1 - \alpha) \cdot S_{\text{content}}(t)$$

Where the parameter $\alpha$ dynamically adapts to user profile maturity:
- **Cold-Start ($\alpha = 0.00$)**: For users with zero favorites, recommendations are computed by comparing the user's selected onboarding tags against talk TF-IDF tag vectors.
- **Nascent ($\alpha = 0.25$)**: For users with 1–2 favorites, content signals anchor the recommendations while collaborative signals introduce discovery.
- **Moderate ($\alpha = 0.50$)**: For users with 3–4 favorites, content and collaborative patterns contribute equally.
- **Mature ($\alpha = 0.65$)**: For users with 5+ favorites, collaborative signals take precedence to surface non-obvious preference patterns.

---

## 9. Dataset Information & Licensing

TalkWise uses two publicly available research datasets:

1. **Idiap TED Dataset (Zenodo)**:
   - **Source**: Collected by the Idiap Research Institute from public TED.com profiles.
   - **Contents**: 129,557 authentic user favorite interaction records across 2,550 unique talks.
   - **License**: [Creative Commons Attribution-NonCommercial-NoDerivs 3.0 Unported (CC-BY-NC-ND 3.0)](https://creativecommons.org/licenses/by-nc-nd/3.0/).
2. **Kaggle TED Talks Dataset**:
   - **Source**: Historical snapshot of TED presentation metadata and transcripts from 1972 through September 2017.
   - **Contents**: 2,550 deduplicated talks with titles, descriptions, speaker names, view counts, tags, and complete human-transcribed speeches.
   - **License**: [Creative Commons Attribution-NonCommercial 4.0 International (CC-BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/).

> **Academic Notice**: This application was developed strictly for non-commercial educational and research purposes. All presentation rights, video recordings, and trademarks belong to TED Conferences, LLC and their respective speakers.

---

## 10. Project Folder Structure

```text
personalized-ted-talks-recommender/
├── .gitattributes                  # LF line endings enforcement
├── .gitignore                      # Git exclusion rules for secrets, builds, and venv
├── Dockerfile.backend              # Production Express container
├── Dockerfile.ml                   # Production FastAPI container
├── render.yaml                     # Render infrastructure-as-code blueprint
├── vercel.json                     # Vercel SPA routing and proxy configuration
├── LICENSE                         # MIT License for application code
├── README.md                       # Main project documentation
│
├── data/
│   ├── processed/
│   │   ├── dataset_stats.json      # Dataset summary statistics
│   │   ├── interactions.csv        # 129,557 clean user favorite interactions
│   │   ├── slug_mapping.json       # Talk slug to integer ID mapping
│   │   └── talks_clean.csv         # 2,550 deduplicated, cleaned talks
│   ├── ted_main.csv                # Raw Kaggle TED metadata
│   └── transcripts.csv             # Raw Kaggle TED transcripts
│
├── ml/
│   ├── artifacts/                  # Trained model artifacts (< 11 MB total)
│   │   ├── collaborative/          # Item-Item neighbor tables (0.35 MB)
│   │   └── content/                # TF-IDF sparse matrix & vectorizer (9.6 MB)
│   ├── requirements.txt            # Python dependencies
│   ├── scripts/
│   │   ├── build_dataset.py        # Data cleaning and preparation pipeline
│   │   ├── train_collaborative.py  # Item-Item CF training script
│   │   ├── train_content_and_hybrid.py # TF-IDF feature pipeline
│   │   └── evaluate.py             # 5-seed offline evaluation benchmark
│   ├── service/
│   │   ├── main.py                 # FastAPI microservice entrypoint
│   │   ├── loader.py               # Singleton ModelManager loader
│   │   └── schemas.py              # Request and response schemas
│   ├── src/talkwise_ml/            # Core Python ML package
│   └── tests/                      # 49 unit and integration tests (100% passing)
│
├── backend/                        # Node.js Express REST API Gateway
│   ├── package.json
│   ├── tsconfig.json
│   ├── .env.example
│   └── src/
│       ├── config/                 # Environment validation via Zod
│       ├── middleware/             # JWT auth, rate limiters, error handling
│       ├── routes/                 # Talks, recommendations, favorites, activity, auth
│       ├── services/               # Supabase clients and ML proxy client
│       ├── app.ts                  # Express application setup
│       └── index.ts                # Server entrypoint
│
├── frontend/                       # React 19 Single-Page Web Application
│   ├── package.json
│   ├── vite.config.ts
│   ├── .env.example
│   └── src/
│       ├── components/             # Navbar, Footer, TalkCard, OnboardingModal
│       ├── context/                # AuthContext with session lifecycle
│       ├── pages/                  # Landing, Dashboard, Browse, TalkDetail, Profile, Auth
│       ├── services/               # Supabase client and backend API client
│       └── types/                  # TypeScript interfaces
│
├── supabase/
│   └── migrations/                 # PostgreSQL migrations (schema, RLS, triggers)
│
├── scripts/
│   ├── seed_talks.py               # Catalog seeding script for Supabase
│   └── sync_missing_profiles.py    # Profile synchronization utility
│
└── reports/                        # Evaluation reports and figures
    ├── data_validation.md
    ├── evaluation_report.md
    ├── evaluation_results.json
    └── figures/
        ├── model_comparison_ndcg.png
        └── precision_recall_tradeoff.png
```

---

## 11. Database Overview

TalkWise uses Supabase PostgreSQL 15 with five core relational tables:

1. **`talks`**: Stores metadata for all 2,550 presentations (title, speaker, description, tags array, duration, views, published date, and TED URL). Indexed with GIN trigram indexes for fast keyword search.
2. **`profiles`**: User profiles linked to `auth.users` via database triggers, storing unique usernames, full names, and avatar selections.
3. **`user_preferences`**: Stores user-selected onboarding topics (array of text tags) used to compute initial recommendations.
4. **`favorites`**: User-bookmarked talks with a composite unique constraint `(user_id, talk_id)`, providing primary interaction signal.
5. **`user_activity`**: Asynchronous audit logging of search queries, talk view clicks, and external `ted_click` navigations.

**Security & Isolation**: Row Level Security (RLS) is enabled across all tables. Public read access is permitted for catalog talks, while profile updates, preferences, and favorites are strictly restricted to the owning authenticated user (`auth.uid() = user_id`).

---

## 12. Local Installation Prerequisites

Before running TalkWise locally, ensure you have the following installed:

- **Python**: Version 3.11, 3.12, 3.13, or 3.14 (64-bit).
- **Node.js**: Version 20.x or newer (recommended: v20+ LTS).
- **Git**: For version control.
- **Supabase Account**: A free Supabase project with database migrations applied.

---

## 13. Environment Variable Setup

Both the backend and frontend require environment configuration files. Copy the provided `.env.example` templates to `.env`:

### Backend Environment Configuration
Create `backend/.env`:

```ini
PORT=5000
NODE_ENV=development
FRONTEND_URL=http://localhost:5173

# Supabase Credentials (from Supabase Dashboard -> Project Settings -> API)
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_ANON_KEY=your-supabase-publishable-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-supabase-service-role-key

# ML Microservice Communication
ML_SERVICE_URL=http://127.0.0.1:8000
ML_INTERNAL_KEY=your-shared-internal-ml-secret-key
```

### Frontend Environment Configuration
Create `frontend/.env`:

```ini
VITE_SUPABASE_URL=https://your-project-id.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-publishable-anon-key
VITE_API_URL=http://localhost:5000/api
```

---

## 14. How to Run the Frontend

Open a terminal in the repository root and run:

```powershell
cd frontend
npm install
npm run dev
```

The React application will be available at: **`http://localhost:5173`**

---

## 15. How to Run the Backend

Open a second terminal in the repository root and run:

```powershell
cd backend
npm install
npm run dev
```

The Express API gateway will listen on: **`http://localhost:5000`**  
*Health check*: Visit `http://localhost:5000/api/health`

---

## 16. How to Run the ML Service

Open a third terminal in the repository root and run:

```powershell
# 1. Activate your Python virtual environment
.venv\Scripts\Activate.ps1

# 2. Add ml/src to the Python path
$env:PYTHONPATH = "ml/src;."

# 3. Start the FastAPI microservice
uvicorn ml.service.main:app --host 127.0.0.1 --port 8000 --reload
```

The ML service will listen on: **`http://127.0.0.1:8000`**  
*Health check*: Visit `http://127.0.0.1:8000/health`

---

## 17. Testing Instructions

### Run ML Unit and Integration Tests
TalkWise includes 49 automated tests covering preprocessing, TF-IDF vectorization, Item-Item CF, hybrid scoring, and FastAPI security:

```powershell
.venv\Scripts\python.exe -m unittest discover ml/tests -v
```

*Expected output*: `Ran 49 tests in ~7.5s ... OK`

### Run Offline Model Evaluation Benchmark
To re-run the 5-seed benchmark evaluation:

```powershell
$env:PYTHONPATH = "ml/src;."
.venv\Scripts\python.exe ml/scripts/evaluate.py
```

### Verify Backend Compilation
```powershell
npm --prefix backend run build
```

### Verify Frontend Production Build
```powershell
npm --prefix frontend run build
```

---

## 18. ML Evaluation Metrics

Evaluation conducted across **5 independent fixed random seeds** (42–46) on 2,550 talks and 129,557 interactions:

| Model | Precision@10 | Recall@10 | NDCG@10 | MAP@10 | Catalog Coverage | Cold-Start Recall@10 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Random Baseline** | $0.0020 \pm 0.0004$ | $0.0062 \pm 0.0011$ | $0.0031 \pm 0.0007$ | $0.0018 \pm 0.0003$ | **100.0%** | $0.0062$ |
| **Popularity Baseline** | $0.0354 \pm 0.0018$ | $0.1128 \pm 0.0036$ | $0.0884 \pm 0.0050$ | $0.0461 \pm 0.0028$ | 1.7% | $0.0000$ (Failed) |
| **Content-Based (TF-IDF)** | $0.0141 \pm 0.0011$ | $0.0442 \pm 0.0032$ | $0.0298 \pm 0.0024$ | $0.0142 \pm 0.0015$ | 37.2% | **0.0526** |
| **Collaborative (Item-Item)** | $0.0473 \pm 0.0025$ | $0.1451 \pm 0.0046$ | $0.1121 \pm 0.0062$ | $0.0618 \pm 0.0034$ | 24.1% | $0.0000$ (Failed) |
| **Hybrid (TalkWise)** | $\mathbf{0.0483 \pm 0.0029}$ | $\mathbf{0.1490 \pm 0.0066}$ | $\mathbf{0.1156 \pm 0.0077}$ | $\mathbf{0.0634 \pm 0.0041}$ | **34.8%** | **0.0526** |

### Benchmark Observations
1. **Ranking Performance**: The Hybrid model achieves the highest NDCG@10 ($0.1156$) and MAP@10 ($0.0634$), outperforming pure Collaborative Filtering by $+2.7\%$ and Popularity by $+30.8\%$.
2. **Catalog Coverage**: The Hybrid model achieves $34.8\%$ catalog coverage—over **20 times higher** than Popularity ($1.7\%$), ensuring healthy recommendations across the entire library.
3. **Cold-Start Resilience**: Collaborative Filtering fails completely on cold-start talks ($0.0000$ recall). The Hybrid model matches the Content-Based model ($0.0526$), demonstrating seamless cold-start recovery.

---

## 19. Deployment Architecture & Vercel Preparation

TalkWise is configured for cloud deployment across two platforms:

### 1. Frontend on Vercel
- **Root Directory**: `frontend/` (configured in Vercel project settings).
- **Build Command**: `npm run build`
- **Output Directory**: `dist`
- **Configuration**: [vercel.json](file:///d:/Desktop/personalized-ted-talks-recommender/vercel.json) handles SPA client-side routing (`/(.*) -> /index.html`) and proxies API calls (`/api/:match*`) to the backend.
- **Important**: Deploying the frontend to Vercel provides static hosting for the React single-page application only. Vercel does **not** run the Node.js Express server or the Python FastAPI microservice.

### 2. Backend & ML Microservice on Render
- **Infrastructure Blueprint**: [render.yaml](file:///d:/Desktop/personalized-ted-talks-recommender/render.yaml) defines both backend and ML container services.
- **Express Backend**: Built using [Dockerfile.backend](file:///d:/Desktop/personalized-ted-talks-recommender/Dockerfile.backend) (multi-stage Node.js container).
- **FastAPI ML Service**: Built using [Dockerfile.ml](file:///d:/Desktop/personalized-ted-talks-recommender/Dockerfile.ml) (Python container with pre-packaged model artifacts).
- **Service Linkage**: Set `PORT=5000`, `NODE_ENV=production`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, and connect `ML_SERVICE_URL` to the internal host of `talkwise-ml`.

---

## 20. Limitations & Future Improvements

- **Historical Interaction Snapshot**: The Idiap user interaction dataset reflects user favorites recorded up to September 2012. While talks published up to 2017 are fully integrated via content vectors, collaborative signals represent historical user activity.
- **Email Delivery Quota**: Transactional email OTP delivery depends on an external SMTP relay (Brevo free tier allows up to 300 emails per day).
- **Session-Based Embeddings**: Current content representations use weighted TF-IDF. Future iterations could integrate compact transformer embeddings (e.g., `all-MiniLM-L6-v2`) for enhanced deep semantic matching.
- **Real-Time Implicit Tracking**: Incorporating explicit dwell-time signals and completion percentages into the fold-in scoring vector.

---

## 21. License & Acknowledgements

### Code License
All original application source code, API services, and ML pipelines are distributed under the [MIT License](file:///d:/Desktop/personalized-ted-talks-recommender/LICENSE).

### Data Acknowledgements
- **Idiap Research Institute & Zenodo**: For providing the public TED interaction dataset under [CC-BY-NC-ND 3.0](https://creativecommons.org/licenses/by-nc-nd/3.0/).
- **Kaggle & Rounak Banik**: For compiling the 1972–2017 TED metadata and transcripts dataset under [CC-BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
- **TED Conferences, LLC**: For producing and publishing high-impact presentations worldwide. All presentation media, transcripts, and speaker rights remain the exclusive property of TED Conferences, LLC and their respective speakers.
