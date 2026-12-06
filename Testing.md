# Milestone evidence and verification

| Project area | Implementation | Verification |
| --- | --- | --- |
| Dataset preparation | Categorized and raw TED CSVs, categorization script, and notebooks | Docker startup loaded 2,160 rows and restored 2,160 links. The categorized CSV audit found zero duplicate title-and-speaker pairs and zero missing links. |
| Feature engineering | Trained Hybrid V2 model and preprocessing code | The model loaded in Docker. Record vector shapes and show a TF-IDF example during the demo. |
| Recommendation engine | Hybrid ranking, search, category endpoints, and evaluation script | Live Docker search for machine learning with a limit of 3 returned HTTP 200 and 3 recommendations. Human relevance scores are pending. |
| Application and testing | React interface, Streamlit search demo, and FastAPI backend | Live categories returned 11 categories and popular talks returned 3 talks. All 7 isolated backend regression tests passed. Verify Streamlit in a browser and capture output screenshots before the demo. |

Run `python backend/test_backend_update.py` with the backend dependencies and HTTP test client installed. The suite checks search, categories, dashboard, progress persistence, interactions, metrics, chat memory, and the optional auth guard. It uses fixtures.

For the live demo, try a valid and blank search, inspect recommendation order, and open a TED link. For React, sign in, save learning progress, refresh, and verify it persists. If Ollama is running, try chat and confirm the response finishes. Keep a screenshot of a successful search and a signed-in progress check for mentor review. SQLite data currently belongs to the Compose volume on the local machine.