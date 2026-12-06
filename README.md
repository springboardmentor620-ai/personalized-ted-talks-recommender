# Personalized TED Talks Recommendation System

The Infosys Springboard project includes a FastAPI recommendation backend, a React frontend, and a Streamlit search demo. Both interfaces call the same recommendation endpoint.

## Run the backend

From the repository root with Docker Desktop running:

```powershell
docker compose up --build
```

Open http://127.0.0.1:8001/docs. The first startup downloads the sentence-transformer model. Compose uses separate volumes for its model cache and SQLite progress. The included Hybrid V2 model and CSV files are copied into the image.

For local AI chat, run Ollama on the Windows host and pull `qwen2.5:1.5b`. Search and categories run independently of Ollama.

## Run React

Use Node.js 22.12+ or a compatible newer release. From the repository root:

```powershell
npm ci
cd frontend
npm ci
Copy-Item .env.example .env.local
```

Fill in your Firebase web app configuration in `frontend/.env.local`. Enable your chosen sign-in providers in Firebase Authentication and authorize the frontend host. Then run `npm run dev` from `frontend` and open the printed URL.

## Run the Streamlit demo

With the backend running, open another terminal at the repository root:

```powershell
py -3.12 -m venv .venv-demo
.\.venv-demo\Scripts\python.exe -m pip install -r requirements-streamlit.txt
.\.venv-demo\Scripts\python.exe -m streamlit run streamlit_app.py
```

To use another HTTP endpoint for the backend, set `TED_API_URL` before running Streamlit.

## Evaluation and deployment

See [Testing.md](Testing.md) for the verified results, milestone mapping, and remaining demo checks. For a public deployment, configure the frontend origin in FastAPI CORS, enable Firebase token verification with server-side credentials for user routes, and configure durable SQLite storage or a managed database. Set the hosted frontend API URL via `VITE_API_URL` and point the backend to a reachable Ollama service if public chat is required.

MIT License. See [LICENSE](LICENSE).