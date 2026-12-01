# TED Discover - Testing Report

Generated: 2026-11-23 17:41

## 1. Testing approach

The system was tested in four stages, followed by login checks. Every test case below is run by `run_tests.py`, so the results can be reproduced.

- **A. Dataset testing:** structure, missing values, duplicates, cleaned data, required features.
- **B. Preprocessing and vectorization:** text cleaning, TF-IDF, SBERT embeddings, tags, user-item matrix.
- **C. Recommendation engine:** relevance, ranking, cosine similarity, self-recommendation, different inputs, invalid inputs.
- **D. Streamlit application:** launch, UI, every recommendation mode, protected pages, workflow from login to recommendations.
- **E. Authentication:** sign-up rules, login, pre-registered users, saved liked talks.

## 2. Summary

| Total | Passed | Failed | Skipped |
|---|---|---|---|
| 34 | 34 | 0 | 0 |

## 3. Test cases and results

| ID | Scenario | Steps | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| A1 | Required data files exist | Check that each data/model file exists on disk | Interactions, metadata, cleaned dataset and SBERT embeddings all found | All 4 files found | **PASS** |
| A2 | Dataset structure and column names | Compare columns of each file with the required columns | interactions: user_id, talk_id, rating; metadata: talk_id, title, speaker_1 | Columns OK (interactions 4, metadata 21) | **PASS** |
| A3 | Missing values in key columns | Count null values in the key columns of metadata and interactions | 0 missing values in key columns | Missing values: {'talk_id': 0, 'title': 0, 'speaker_1': 0, 'interactions.user_id': 0, 'interactions.talk_id': 0, 'interactions.rating': 0} | **PASS** |
| A4 | Duplicate records | Check duplicate talk_id in metadata and cleaned data; duplicate (user, talk) pairs in interactions | 0 duplicate talk IDs (duplicate interaction pairs are averaged by the model) | Duplicate talk_id: metadata=0, cleaned=0; duplicate interaction pairs=0 | **PASS** |
| A5 | Cleaned dataset is valid and aligned with embeddings | Compare cleaned row count with embedding count; check all metadata talk IDs exist in cleaned data | Same row count and every metadata talk found in cleaned data | cleaned rows=4005, embeddings=4005, metadata talks missing in cleaned=0 | **PASS** |
| A6 | Required features are available | Check metadata has title, speaker_1, topics, description and url | All 5 feature columns present | All features present | **PASS** |
| B1 | Cleaned dataset text fields and derived features are consistent | Check empty transcripts/descriptions; duration_minutes = duration / 60; transcript_word_count matches the transcript | At most 1% empty transcripts; derived columns consistent for >= 95% of talks | empty transcripts=0, empty descriptions=0 (of 4005); duration_minutes consistent for 100.0%; transcript_word_count matches for 100.0% | **PASS** |
| B2 | TF-IDF generates the expected numerical representation | Fit TF-IDF on title+topics+description; check shape, non-negative values, NaN, empty rows | Rows = number of talks, no negative or NaN values, almost no all-zero rows | shape=(4005, 20000), empty rows=0 | **PASS** |
| B3 | SBERT embedding matrix dimensions and normalization | Check content_matrix shape, NaN values and unit length of each row | (n_talks, 384), no NaN, all row norms about 1 | shape=(4005, 384), norm min=1.0000, max=1.0000 | **PASS** |
| B4 | Tags are represented correctly | Parse the topics column into tag sets; measure how many talks have at least one tag | >= 90% of talks have at least one tag | 100.0% of talks have tags; average 7.9 tags per talk | **PASS** |
| B5 | User-item interaction matrix is built correctly | Check matrix shape, rating range and that talk columns match metadata | (n_users, n_talks), ratings within the observed range, columns = metadata talk IDs | shape=(100, 4005), rating range=0.0 to 5.0, columns match metadata=True | **PASS** |
| B6 | Text normalization: lowercase, punctuation and stop-word removal | Run the TF-IDF text analyzer on a sample sentence; build a vocabulary from 1,000 transcripts and inspect it | 'Hello, World! This IS a Test.' becomes ['hello', 'world', 'test']; vocabulary has no uppercase, punctuation or stop words | sample sentence -> ['hello', 'world', 'test']; vocabulary of 5000 terms: 0 uppercase, 0 with punctuation, 0 stop words (stored transcript already lowercase: 0%) | **PASS** |
| C1 | Hybrid model recommends relevant talks for existing users | Call recommend_for_user for 5 users with top_n=10 | 10 rows each with title, speaker, scores and rank | All 5 users returned 10 complete rows | **PASS** |
| C2 | Recommendations are properly ranked | Check hybrid scores are in descending order and ranks are 1..N | Scores never increase down the list; ranks sequential | Ranking correct for 5 users | **PASS** |
| C3 | Already rated talks are excluded | Compare recommended talk IDs with each user's rated talks | No overlap | No rated talk was recommended | **PASS** |
| C4 | Hybrid score follows the 60/40 weighting | Recompute 0.6*collaborative + 0.4*content for the top result of 5 users | Recomputed value equals hybrid_score (tolerance 1e-6) | Largest difference = 0.00e+00 | **PASS** |
| C5 | Cosine similarity calculation is correct | Compare the matrix product used by the model with sklearn cosine_similarity; check self-similarity | Values match and a talk's similarity with itself is 1 | match sklearn=True, self-similarity=1.0000, range ok=True | **PASS** |
| C6 | Selected talk is not recommended as its own result | Run recommend_similar for 20 random talks; look for the selected talk in its results | The selected talk never appears | 0 of 20 talks recommended themselves | **PASS** |
| C7 | Different talk selections give different recommendations | Compare the top-10 lists of 10 pairs of different random talks | No identical lists and average overlap below 50% | average overlap=0%, max=0% | **PASS** |
| C8 | Recommended talks are relevant (shared tags) | For 20 random talks, count how many of the top-10 share at least one tag with the selected talk | On average at least 50% of recommendations share a tag | average share of recommendations with a shared tag = 92% | **PASS** |
| C9 | Top-N returns the requested number of talks | Call recommend_for_user with top_n = 5, 10, 20 | Exactly 5, 10 and 20 rows | returned sizes: {5: 5, 10: 10, 20: 20} | **PASS** |
| C10 | Missing or invalid inputs are handled | Unknown user ID, empty search, blank search, nonsense search, unknown tag | Unknown user raises a clear error; the others return without crashing | unknown user: ValueError (expected); empty search rows=0, blank=0, nonsense rows=5, unknown tag rows=5 | **PASS** |
| D1 | Application launches and shows the login page | Run app.py without a logged-in user | No exception; 'Welcome to TED Discover' login page shown | exceptions=0, login shown=True | **PASS** |
| D2 | Home page loads after login with the search bar | Run app.py as user_1 | No exception; search box present | exceptions=0, search box=True | **PASS** |
| D3 | Topic search returns talks | Log in as user_1, type 'climate change' in the search bar | Results heading 'Talks related to' appears, no exception | exceptions=0, results shown=True | **PASS** |
| D4 | Recommendations page shows profile recommendations | Open Recommendations as user_1 | 'Your recommended talks' shown, no exception | exceptions=0, recommendations shown=True | **PASS** |
| D5 | Every recommendation mode works without crashing | Select each mode in turn (profile, liked, similar, tags, describe) with no input | No exception in any mode; empty inputs show a hint | 5 modes tested | **PASS** |
| D6 | New user (no history) gets cold-start options | Open Recommendations as a new user with user_id None | No 'My profile' option; no exception | modes shown=['❤ My liked talks', '🎬 Similar to a talk', '🏷️ Select tags', '✍️ Describe interests'], exceptions=0 | **PASS** |
| D7 | Model Insights and Evaluation pages load | Open both pages | No exceptions | exceptions: {'insight': 0, 'evaluation': 0} | **PASS** |
| D8 | Recommendations page is protected by login | Open Recommendations without logging in | Login form shown; recommendations not shown | login shown and results hidden=True, exceptions=0 | **PASS** |
| E1 | Sign-up rules are enforced | Create a valid user, a duplicate, a short username and a short password | Valid accepted; the other three rejected | valid=True, duplicate=False, short name=False, short password=False | **PASS** |
| E2 | Login accepts correct and rejects wrong credentials | Log in with the right password, a wrong password and an unknown user | Only the correct login succeeds | correct=ok, wrong password=None, unknown=None | **PASS** |
| E3 | Existing users are pre-registered (user_<id>, ted@123) | Seed users 1-3 and log in as user_1 with the default password | Login succeeds and returns user_id 1 | result={'username': 'user_1', 'user_id': 1} | **PASS** |
| E4 | Liked talks are saved and removed per user | Add two likes, read them, remove one | Likes persist and removal works | before=['101', '102'], after=['102'] | **PASS** |

## 4. Errors or issues identified

## 4. Errors or issues identified

**Test run history:** the first full run gave 32 passed, 0 failed, 1 skipped (B1). After correcting the test, the final run gave 34 passed, 0 failed, 0 skipped.

| # | Issue | Cause | How it was fixed |
|---|---|---|---|
| 1 | Cards showed raw HTML code | Markdown treats lines indented 4+ spaces as a code block | Added a `render_html()` helper that strips indentation and blank lines |
| 2 | Evaluation page: "Missing evaluation metrics" | CSV columns were `precision_10` etc., but the code expected `Precision@10` | Column matching now ignores case and punctuation |
| 3 | Recommendations and Model Insights failed with a circular import error | `sbert_backend.py` contained page code and imported itself | Restored the file to contain only the backend code |
| 4 | New users had no interaction history, so the hybrid model could not recommend | Cold-start problem | Added liked-talks, tags and description modes using SBERT similarity |
| 5 | Streamlit deprecation warnings for `use_container_width` | Parameter is being removed | Replaced with `width="stretch"` |
| 6 | Test B1 was skipped | The test looked for a "cleaned text" column that does not exist in the dataset | Rewrote B1 to check the real columns and added B6 for text normalization |

## 5. Screenshots of important outputs

Save screenshots in `testing/screenshots/` and reference them here:

- [ ] Login and sign-up page
- [ ] Home search results
- [ ] Recommendations: My profile
- [ ] Recommendations: Similar to a talk (with 'Because you liked')
- [ ] Recommendations: Select tags
- [ ] Model Insights page
- [ ] Evaluation page
- [ ] Terminal output of `python run_tests.py`

## 6. Limitations and possible improvements

**Limitations**

- Offline evaluation uses a small interaction dataset (100 users, about 3,400 interactions), so metric values are noisy.
- Relevance in test C8 is measured by shared tags, which is a proxy and not human judgment.
- New users rely on content similarity only; their likes do not retrain the collaborative model.
- Pre-registered demo accounts share one default password, and accounts are stored in a local SQLite file, which is not suitable for a large public deployment.
- If `sentence-transformers` is not installed, free-text search falls back to keyword matching.

**Possible improvements**

- Collect more interactions and retrain the SVD model periodically using the saved likes.
- Add diversity and novelty metrics, and a small user study for relevance.
- Move the recommender behind an API and use a managed database and per-user passwords.
