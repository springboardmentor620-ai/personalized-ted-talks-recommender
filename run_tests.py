"""
run_tests.py - testing stage for TED Discover

Run from the project root (same folder as app.py):

    python run_tests.py

It runs every test case below and writes:
    testing/test_results.csv   (one row per test case)
    testing/TEST_REPORT.md     (report in the format your mentor asked for)

Test groups (same as the mentor's email):
    A. Dataset testing
    B. Data preprocessing and vectorization testing
    C. Recommendation engine testing
    D. Streamlit application testing
    E. Authentication testing (extra)
"""

import os
import random
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

DATA_DIR = ROOT / "data"
INTERACTIONS_FILE = DATA_DIR / "user_interactions.csv"
METADATA_FILE = DATA_DIR / "milestone2" / "talks_metadata.csv"
CLEANED_FILE = DATA_DIR / "ted_talks_cleaned.csv"
SBERT_FILE = DATA_DIR / "milestone2" / "sbert_embeddings.npy"

RESULTS = []


class Skip(Exception):
    pass


def case(tid, category, scenario, steps, expected):
    """Decorator: runs the test immediately and records the result."""

    def decorator(fn):
        try:
            actual, ok = fn()
            status = "PASS" if ok else "FAIL"
        except Skip as skipped:
            actual, status = str(skipped), "SKIP"
        except Exception as error:
            actual, status = f"{type(error).__name__}: {error}", "FAIL"

        RESULTS.append({
            "ID": tid,
            "Category": category,
            "Scenario": scenario,
            "Steps": steps,
            "Expected": expected,
            "Actual": str(actual),
            "Status": status,
        })
        print(f"[{status}] {tid}  {scenario}")
        return fn

    return decorator


# ============================================================
# LOAD DATA AND MODEL ONCE
# ============================================================

def safe_read(path):
    try:
        return pd.read_csv(path)
    except Exception:
        return None


interactions_raw = safe_read(INTERACTIONS_FILE)
metadata_raw = safe_read(METADATA_FILE)
cleaned_raw = safe_read(CLEANED_FILE)

model = None
LOAD_ERROR = None

try:
    from sbert_backend import load_recommender, recommend_for_user
    import search_engine
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.feature_extraction.text import TfidfVectorizer

    model = load_recommender()
except Exception as error:
    LOAD_ERROR = f"{type(error).__name__}: {error}"


def need_model():
    if model is None:
        raise RuntimeError(f"Model could not be loaded: {LOAD_ERROR}")
    return model


def need(df, name):
    if df is None:
        raise RuntimeError(f"{name} could not be read")
    return df


def sample_positions(k=20, seed=42):
    n = len(need_model()["metadata"])
    return random.Random(seed).sample(range(n), min(k, n))


def sample_users(k=5):
    return need_model()["user_item_matrix"].index.tolist()[:k]


# ============================================================
# A. DATASET TESTING
# ============================================================

@case("A1", "A. Dataset", "Required data files exist",
      "Check that each data/model file exists on disk",
      "Interactions, metadata, cleaned dataset and SBERT embeddings all found")
def _():
    files = [INTERACTIONS_FILE, METADATA_FILE, CLEANED_FILE, SBERT_FILE]
    missing = [f.name for f in files if not f.exists()]
    return ("All 4 files found" if not missing else f"Missing: {missing}"), not missing


@case("A2", "A. Dataset", "Dataset structure and column names",
      "Compare columns of each file with the required columns",
      "interactions: user_id, talk_id, rating; metadata: talk_id, title, speaker_1")
def _():
    inter = need(interactions_raw, "interactions")
    meta = need(metadata_raw, "metadata")
    miss_i = {"user_id", "talk_id", "rating"} - set(inter.columns)
    miss_m = {"talk_id", "title", "speaker_1"} - set(meta.columns)
    ok = not miss_i and not miss_m
    return (f"Columns OK (interactions {len(inter.columns)}, metadata {len(meta.columns)})"
            if ok else f"Missing interactions {miss_i}, metadata {miss_m}"), ok


@case("A3", "A. Dataset", "Missing values in key columns",
      "Count null values in the key columns of metadata and interactions",
      "0 missing values in key columns")
def _():
    inter = need(interactions_raw, "interactions")
    meta = need(metadata_raw, "metadata")
    counts = {c: int(meta[c].isna().sum()) for c in ["talk_id", "title", "speaker_1"] if c in meta}
    counts.update({f"interactions.{c}": int(inter[c].isna().sum())
                   for c in ["user_id", "talk_id", "rating"] if c in inter})
    total = sum(counts.values())
    return f"Missing values: {counts}", total == 0


@case("A4", "A. Dataset", "Duplicate records",
      "Check duplicate talk_id in metadata and cleaned data; duplicate (user, talk) pairs in interactions",
      "0 duplicate talk IDs (duplicate interaction pairs are averaged by the model)")
def _():
    meta = need(metadata_raw, "metadata")
    cleaned = need(cleaned_raw, "cleaned data")
    inter = need(interactions_raw, "interactions")
    d_meta = int(meta["talk_id"].duplicated().sum())
    d_clean = int(cleaned["talk_id"].duplicated().sum())
    d_inter = int(inter.duplicated(["user_id", "talk_id"]).sum())
    return (f"Duplicate talk_id: metadata={d_meta}, cleaned={d_clean}; "
            f"duplicate interaction pairs={d_inter}"), d_meta == 0 and d_clean == 0


@case("A5", "A. Dataset", "Cleaned dataset is valid and aligned with embeddings",
      "Compare cleaned row count with embedding count; check all metadata talk IDs exist in cleaned data",
      "Same row count and every metadata talk found in cleaned data")
def _():
    meta = need(metadata_raw, "metadata")
    cleaned = need(cleaned_raw, "cleaned data")
    embeddings = np.load(SBERT_FILE)
    same = len(embeddings) == len(cleaned)
    missing = len(set(meta["talk_id"].astype(str)) - set(cleaned["talk_id"].astype(str)))
    return (f"cleaned rows={len(cleaned)}, embeddings={len(embeddings)}, "
            f"metadata talks missing in cleaned={missing}"), same and missing == 0


@case("A6", "A. Dataset", "Required features are available",
      "Check metadata has title, speaker_1, topics, description and url",
      "All 5 feature columns present")
def _():
    meta = need(metadata_raw, "metadata")
    wanted = ["title", "speaker_1", "topics", "description", "url"]
    missing = [c for c in wanted if c not in meta.columns]
    return ("All features present" if not missing else f"Missing: {missing}"), not missing


# ============================================================
# B. PREPROCESSING AND VECTORIZATION TESTING
# ============================================================

@case("B1", "B. Preprocessing", "Cleaned dataset text fields and derived features are consistent",
      "Check empty transcripts/descriptions; duration_minutes = duration / 60; "
      "transcript_word_count matches the transcript",
      "At most 1% empty transcripts; derived columns consistent for >= 95% of talks")
def _():
    cleaned = need(cleaned_raw, "cleaned data")
    for col in ("transcript", "description"):
        if col not in cleaned.columns:
            raise Skip(f"Column '{col}' not found in cleaned data")

    n = len(cleaned)
    notes = []
    ok = True

    empty_t = int((cleaned["transcript"].fillna("").astype(str).str.strip() == "").sum())
    empty_d = int((cleaned["description"].fillna("").astype(str).str.strip() == "").sum())
    notes.append(f"empty transcripts={empty_t}, empty descriptions={empty_d} (of {n})")
    ok = ok and empty_t <= 0.01 * n

    if {"duration", "duration_minutes"} <= set(cleaned.columns):
        diff = (pd.to_numeric(cleaned["duration"], errors="coerce") / 60
                - pd.to_numeric(cleaned["duration_minutes"], errors="coerce")).abs()
        share = float((diff <= 0.1).mean())
        notes.append(f"duration_minutes consistent for {share:.1%}")
        ok = ok and share >= 0.95

    if "transcript_word_count" in cleaned.columns:
        actual = cleaned["transcript"].fillna("").astype(str).str.split().str.len()
        reported = pd.to_numeric(cleaned["transcript_word_count"], errors="coerce")
        rel = (actual - reported).abs() / reported.clip(lower=1)
        share = float((rel <= 0.10).mean())
        notes.append(f"transcript_word_count matches for {share:.1%}")
        ok = ok and share >= 0.95

    return "; ".join(notes), ok


@case("B2", "B. Vectorization", "TF-IDF generates the expected numerical representation",
      "Fit TF-IDF on title+topics+description; check shape, non-negative values, NaN, empty rows",
      "Rows = number of talks, no negative or NaN values, almost no all-zero rows")
def _():
    meta = need_model()["metadata"]
    text = (meta["title"].fillna("").astype(str) + " "
            + (meta["topics"].fillna("").astype(str) if "topics" in meta else "") + " "
            + (meta["description"].fillna("").astype(str) if "description" in meta else ""))
    matrix = TfidfVectorizer(stop_words="english", max_features=20000).fit_transform(text)
    empty = int((matrix.getnnz(axis=1) == 0).sum())
    ok = (matrix.shape[0] == len(meta) and matrix.min() >= 0
          and not np.isnan(matrix.data).any() and empty <= 0.01 * len(meta))
    return f"shape={matrix.shape}, empty rows={empty}", ok


@case("B3", "B. Vectorization", "SBERT embedding matrix dimensions and normalization",
      "Check content_matrix shape, NaN values and unit length of each row",
      "(n_talks, 384), no NaN, all row norms about 1")
def _():
    m = need_model()
    cm = m["content_matrix"]
    norms = np.linalg.norm(cm, axis=1)
    ok = (cm.shape == (len(m["metadata"]), 384) and not np.isnan(cm).any()
          and np.allclose(norms, 1.0, atol=1e-4))
    return f"shape={cm.shape}, norm min={norms.min():.4f}, max={norms.max():.4f}", ok


@case("B4", "B. Vectorization", "Tags are represented correctly",
      "Parse the topics column into tag sets; measure how many talks have at least one tag",
      ">= 90% of talks have at least one tag")
def _():
    meta = need_model()["metadata"]
    if "topics" not in meta.columns:
        raise Skip("No topics column")
    sets = [search_engine._topic_set(v) for v in meta["topics"]]
    share = float(np.mean([len(s) > 0 for s in sets]))
    avg = float(np.mean([len(s) for s in sets]))
    return f"{share:.1%} of talks have tags; average {avg:.1f} tags per talk", share >= 0.90


@case("B5", "B. Vectorization", "User-item interaction matrix is built correctly",
      "Check matrix shape, rating range and that talk columns match metadata",
      "(n_users, n_talks), ratings within the observed range, columns = metadata talk IDs")
def _():
    m = need_model()
    uim = m["user_item_matrix"]
    same_cols = list(uim.columns) == m["metadata"]["talk_id"].tolist()
    ok = uim.shape == (len(uim.index), len(m["metadata"])) and same_cols and uim.values.min() >= 0
    return (f"shape={uim.shape}, rating range={uim.values.min():.1f} to "
            f"{uim.values.max():.1f}, columns match metadata={same_cols}"), ok


@case("B6", "B. Preprocessing", "Text normalization: lowercase, punctuation and stop-word removal",
      "Run the TF-IDF text analyzer on a sample sentence; build a vocabulary from 1,000 transcripts and inspect it",
      "'Hello, World! This IS a Test.' becomes ['hello', 'world', 'test']; "
      "vocabulary has no uppercase, punctuation or stop words")
def _():
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

    cleaned = need(cleaned_raw, "cleaned data")
    if "transcript" not in cleaned.columns:
        raise Skip("No transcript column")

    sentence = "Hello, World! This IS a Test."
    tokens = TfidfVectorizer(stop_words="english").build_analyzer()(sentence)
    sentence_ok = tokens == ["hello", "world", "test"]

    texts = cleaned["transcript"].fillna("").astype(str).head(1000)
    vocab = list(TfidfVectorizer(stop_words="english", max_features=5000).fit(texts).vocabulary_)

    upper = [w for w in vocab if w != w.lower()]
    punct = [w for w in vocab if re.search(r"[^\w\s]", w)]
    stop = [w for w in vocab if w in ENGLISH_STOP_WORDS]
    stored_lower = float((texts == texts.str.lower()).mean())

    ok = sentence_ok and not upper and not punct and not stop
    return (f"sample sentence -> {tokens}; vocabulary of {len(vocab)} terms: "
            f"{len(upper)} uppercase, {len(punct)} with punctuation, {len(stop)} stop words "
            f"(stored transcript already lowercase: {stored_lower:.0%})"), ok


# ============================================================
# C. RECOMMENDATION ENGINE TESTING
# ============================================================

@case("C1", "C. Engine", "Hybrid model recommends relevant talks for existing users",
      "Call recommend_for_user for 5 users with top_n=10",
      "10 rows each with title, speaker, scores and rank")
def _():
    m = need_model()
    need_cols = {"title", "speaker_1", "hybrid_score", "content_score", "collaborative_score", "rank"}
    problems = []
    for uid in sample_users():
        res = recommend_for_user(m, uid, top_n=10)
        if len(res) != 10 or not need_cols.issubset(res.columns):
            problems.append(uid)
    return ("All 5 users returned 10 complete rows" if not problems
            else f"Problem users: {problems}"), not problems


@case("C2", "C. Engine", "Recommendations are properly ranked",
      "Check hybrid scores are in descending order and ranks are 1..N",
      "Scores never increase down the list; ranks sequential")
def _():
    m = need_model()
    bad = []
    for uid in sample_users():
        res = recommend_for_user(m, uid, top_n=10)
        desc = bool((np.diff(res["hybrid_score"].to_numpy()) <= 1e-12).all())
        seq = res["rank"].tolist() == list(range(1, len(res) + 1))
        if not (desc and seq):
            bad.append(uid)
    return ("Ranking correct for 5 users" if not bad else f"Bad ranking for users {bad}"), not bad


@case("C3", "C. Engine", "Already rated talks are excluded",
      "Compare recommended talk IDs with each user's rated talks",
      "No overlap")
def _():
    m = need_model()
    uim = m["user_item_matrix"]
    overlaps = {}
    for uid in sample_users():
        rated = set(uim.columns[uim.loc[uid].to_numpy() > 0])
        res = recommend_for_user(m, uid, top_n=20)
        n = len(rated & set(res["talk_id"]))
        if n:
            overlaps[uid] = n
    return ("No rated talk was recommended" if not overlaps else f"Overlaps: {overlaps}"), not overlaps


@case("C4", "C. Engine", "Hybrid score follows the 60/40 weighting",
      "Recompute 0.6*collaborative + 0.4*content for the top result of 5 users",
      "Recomputed value equals hybrid_score (tolerance 1e-6)")
def _():
    m = need_model()
    worst = 0.0
    for uid in sample_users():
        row = recommend_for_user(m, uid, top_n=5).iloc[0]
        expected = 0.6 * row["collaborative_score"] + 0.4 * row["content_score"]
        worst = max(worst, abs(expected - row["hybrid_score"]))
    return f"Largest difference = {worst:.2e}", worst < 1e-6


@case("C5", "C. Engine", "Cosine similarity calculation is correct",
      "Compare the matrix product used by the model with sklearn cosine_similarity; check self-similarity",
      "Values match and a talk's similarity with itself is 1")
def _():
    cm = need_model()["content_matrix"]
    pos = sample_positions(1)[0]
    manual = cm @ cm[pos]
    reference = cosine_similarity(cm[[pos]], cm)[0]
    match = bool(np.allclose(manual, reference, atol=1e-5))
    self_sim = float(manual[pos])
    in_range = bool(manual.min() >= -1.0001 and manual.max() <= 1.0001)
    return (f"match sklearn={match}, self-similarity={self_sim:.4f}, "
            f"range ok={in_range}"), match and abs(self_sim - 1) < 1e-4 and in_range


@case("C6", "C. Engine", "Selected talk is not recommended as its own result",
      "Run recommend_similar for 20 random talks; look for the selected talk in its results",
      "The selected talk never appears")
def _():
    m = need_model()
    meta = m["metadata"].reset_index(drop=True)
    failures = []
    for pos in sample_positions(20):
        res = search_engine.recommend_similar(m, [pos], top_n=10)
        if meta.loc[pos, "talk_id"] in set(res["talk_id"]):
            failures.append(pos)
    return ("0 of 20 talks recommended themselves" if not failures
            else f"Self-recommendation for positions {failures}"), not failures


@case("C7", "C. Engine", "Different talk selections give different recommendations",
      "Compare the top-10 lists of 10 pairs of different random talks",
      "No identical lists and average overlap below 50%")
def _():
    m = need_model()
    pos = sample_positions(20, seed=7)
    overlaps = []
    for a, b in zip(pos[0::2], pos[1::2]):
        ra = set(search_engine.recommend_similar(m, [a], 10)["talk_id"])
        rb = set(search_engine.recommend_similar(m, [b], 10)["talk_id"])
        overlaps.append(len(ra & rb) / 10)
    return (f"average overlap={np.mean(overlaps):.0%}, max={max(overlaps):.0%}"), \
        max(overlaps) < 1.0 and np.mean(overlaps) < 0.5


@case("C8", "C. Engine", "Recommended talks are relevant (shared tags)",
      "For 20 random talks, count how many of the top-10 share at least one tag with the selected talk",
      "On average at least 50% of recommendations share a tag")
def _():
    m = need_model()
    if "topics" not in m["metadata"].columns:
        raise Skip("No topics column")
    shares = []
    for pos in sample_positions(20, seed=3):
        res = search_engine.recommend_similar(m, [pos], 10)
        shares.append(float((res["shared_topics"].astype(str).str.len() > 0).mean()))
    avg = float(np.mean(shares))
    return f"average share of recommendations with a shared tag = {avg:.0%}", avg >= 0.5


@case("C9", "C. Engine", "Top-N returns the requested number of talks",
      "Call recommend_for_user with top_n = 5, 10, 20",
      "Exactly 5, 10 and 20 rows")
def _():
    m = need_model()
    uid = sample_users(1)[0]
    sizes = {n: len(recommend_for_user(m, uid, top_n=n)) for n in (5, 10, 20)}
    return f"returned sizes: {sizes}", all(k == v for k, v in sizes.items())


@case("C10", "C. Engine", "Missing or invalid inputs are handled",
      "Unknown user ID, empty search, blank search, nonsense search, unknown tag",
      "Unknown user raises a clear error; the others return without crashing")
def _():
    m = need_model()
    notes = []

    try:
        recommend_for_user(m, "999999", top_n=5)
        notes.append("unknown user: NO ERROR")
    except ValueError:
        notes.append("unknown user: ValueError (expected)")

    empty1 = search_engine.search_talks(m, "", 5)[0]
    empty2 = search_engine.search_talks(m, "   ", 5)[0]
    nonsense = search_engine.search_talks(m, "zzxqv qwpl", 5)[0]
    tags = search_engine.recommend_by_tags(m, ["nonexistent-tag-xyz"], 5)

    ok = (notes[0].endswith("(expected)") and empty1.empty and empty2.empty
          and len(nonsense) == 5 and len(tags) == 5)
    notes.append(f"empty search rows={len(empty1)}, blank={len(empty2)}, "
                 f"nonsense rows={len(nonsense)}, unknown tag rows={len(tags)}")
    return "; ".join(notes), ok


# ============================================================
# D. STREAMLIT APPLICATION TESTING
# ============================================================

try:
    from streamlit.testing.v1 import AppTest
except Exception:
    AppTest = None


def find_page(keyword):
    for p in sorted((ROOT / "pages").glob("*.py")):
        if keyword.lower() in p.name.lower():
            return p
    return None


def run_app(path, user=None, timeout=240):
    if AppTest is None:
        raise Skip("streamlit.testing not available (upgrade Streamlit to 1.28 or newer)")
    if path is None:
        raise Skip("Page file not found in pages/")
    at = AppTest.from_file(str(path), default_timeout=timeout)
    if user is not None:
        at.session_state["auth_user"] = user
    at.run()
    return at


def texts(at):
    return [m.value for m in at.markdown]


DEMO_USER = {"username": "user_1", "user_id": 1}
NEW_USER = {"username": "newuser", "user_id": None}


@case("D1", "D. Streamlit", "Application launches and shows the login page",
      "Run app.py without a logged-in user",
      "No exception; 'Welcome to TED Discover' login page shown")
def _():
    at = run_app(ROOT / "app.py")
    shown = any("Welcome to TED Discover" in t for t in texts(at))
    return f"exceptions={len(at.exception)}, login shown={shown}", len(at.exception) == 0 and shown


@case("D2", "D. Streamlit", "Home page loads after login with the search bar",
      "Run app.py as user_1",
      "No exception; search box present")
def _():
    at = run_app(ROOT / "app.py", DEMO_USER)
    has_search = len([t for t in at.text_input if t.key == "search_query"]) == 1
    return f"exceptions={len(at.exception)}, search box={has_search}", len(at.exception) == 0 and has_search


@case("D3", "D. Streamlit", "Topic search returns talks",
      "Log in as user_1, type 'climate change' in the search bar",
      "Results heading 'Talks related to' appears, no exception")
def _():
    at = run_app(ROOT / "app.py", DEMO_USER)
    at.text_input(key="search_query").set_value("climate change").run()
    found = any("Talks related to" in t for t in texts(at))
    return f"exceptions={len(at.exception)}, results shown={found}", len(at.exception) == 0 and found


@case("D4", "D. Streamlit", "Recommendations page shows profile recommendations",
      "Open Recommendations as user_1",
      "'Your recommended talks' shown, no exception")
def _():
    at = run_app(find_page("recommend"), DEMO_USER)
    found = any("Your recommended talks" in t for t in texts(at))
    return f"exceptions={len(at.exception)}, recommendations shown={found}", len(at.exception) == 0 and found


@case("D5", "D. Streamlit", "Every recommendation mode works without crashing",
      "Select each mode in turn (profile, liked, similar, tags, describe) with no input",
      "No exception in any mode; empty inputs show a hint")
def _():
    at = run_app(find_page("recommend"), DEMO_USER)
    options = list(at.radio[0].options)
    failures = []
    for option in options:
        at.radio[0].set_value(option).run()
        if len(at.exception) > 0:
            failures.append(option)
    return (f"{len(options)} modes tested" if not failures else f"Failed modes: {failures}"), not failures


@case("D6", "D. Streamlit", "New user (no history) gets cold-start options",
      "Open Recommendations as a new user with user_id None",
      "No 'My profile' option; no exception")
def _():
    at = run_app(find_page("recommend"), NEW_USER)
    options = list(at.radio[0].options)
    ok = not any("My profile" in o for o in options) and len(at.exception) == 0
    return f"modes shown={options}, exceptions={len(at.exception)}", ok


@case("D7", "D. Streamlit", "Model Insights and Evaluation pages load",
      "Open both pages",
      "No exceptions")
def _():
    results = {}
    for key in ("insight", "evaluation"):
        at = run_app(find_page(key))
        results[key] = len(at.exception)
    return f"exceptions: {results}", all(v == 0 for v in results.values())


@case("D8", "D. Streamlit", "Recommendations page is protected by login",
      "Open Recommendations without logging in",
      "Login form shown; recommendations not shown")
def _():
    at = run_app(find_page("recommend"))
    t = texts(at)
    ok = any("Welcome to TED Discover" in x for x in t) and not any("Your recommended talks" in x for x in t)
    return f"login shown and results hidden={ok}, exceptions={len(at.exception)}", ok and len(at.exception) == 0


# ============================================================
# E. AUTHENTICATION TESTING (uses a temporary database)
# ============================================================

try:
    import auth
    ORIGINAL_DB = auth.DB_PATH
    auth.DB_PATH = Path(tempfile.mkdtemp()) / "test_users.db"
    auth.init_db()
    AUTH_ERROR = None
except Exception as error:
    auth = None
    AUTH_ERROR = f"{type(error).__name__}: {error}"


def need_auth():
    if auth is None:
        raise RuntimeError(f"auth.py could not be imported: {AUTH_ERROR}")


@case("E1", "E. Authentication", "Sign-up rules are enforced",
      "Create a valid user, a duplicate, a short username and a short password",
      "Valid accepted; the other three rejected")
def _():
    need_auth()
    ok1, _m = auth.create_user("tester1", "secret123")
    ok2, _m = auth.create_user("tester1", "secret123")
    ok3, _m = auth.create_user("ab", "secret123")
    ok4, _m = auth.create_user("tester2", "123")
    return f"valid={ok1}, duplicate={ok2}, short name={ok3}, short password={ok4}", \
        ok1 and not ok2 and not ok3 and not ok4


@case("E2", "E. Authentication", "Login accepts correct and rejects wrong credentials",
      "Log in with the right password, a wrong password and an unknown user",
      "Only the correct login succeeds")
def _():
    need_auth()
    good = auth.authenticate("tester1", "secret123")
    bad = auth.authenticate("tester1", "wrongpass")
    unknown = auth.authenticate("nobody", "secret123")
    return f"correct={'ok' if good else 'rejected'}, wrong password={bad}, unknown={unknown}", \
        good is not None and bad is None and unknown is None


@case("E3", "E. Authentication", "Existing users are pre-registered (user_<id>, ted@123)",
      "Seed users 1-3 and log in as user_1 with the default password",
      "Login succeeds and returns user_id 1")
def _():
    need_auth()
    auth.seed_existing_users([1, 2, 3])
    user = auth.authenticate("user_1", auth.DEFAULT_PASSWORD)
    return f"result={user}", user is not None and user["user_id"] == 1


@case("E4", "E. Authentication", "Liked talks are saved and removed per user",
      "Add two likes, read them, remove one",
      "Likes persist and removal works")
def _():
    need_auth()
    auth.add_like("tester1", "101")
    auth.add_like("tester1", "102")
    before = sorted(auth.get_likes("tester1"))
    auth.remove_like("tester1", "101")
    after = sorted(auth.get_likes("tester1"))
    return f"before={before}, after={after}", before == ["101", "102"] and after == ["102"]


if auth is not None:
    auth.DB_PATH = ORIGINAL_DB


# ============================================================
# REPORT
# ============================================================

def clean_cell(value, limit=260):
    text = str(value).replace("|", "/").replace("\n", " ")
    return text if len(text) <= limit else text[: limit - 3] + "..."


def write_reports():
    out = ROOT / "testing"
    (out / "screenshots").mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(RESULTS)
    df.to_csv(out / "test_results.csv", index=False)

    total = len(df)
    passed = int((df["Status"] == "PASS").sum())
    failed = int((df["Status"] == "FAIL").sum())
    skipped = int((df["Status"] == "SKIP").sum())

    lines = []
    add = lines.append

    add("# TED Discover - Testing Report")
    add("")
    add(f"Generated: {datetime.now():%Y-%m-%d %H:%M}")
    add("")
    add("## 1. Testing approach")
    add("")
    add("The system was tested in four stages, followed by login checks. "
        "Every test case below is run by `run_tests.py`, so the results can be reproduced.")
    add("")
    add("- **A. Dataset testing:** structure, missing values, duplicates, cleaned data, required features.")
    add("- **B. Preprocessing and vectorization:** text cleaning, TF-IDF, SBERT embeddings, tags, user-item matrix.")
    add("- **C. Recommendation engine:** relevance, ranking, cosine similarity, self-recommendation, "
        "different inputs, invalid inputs.")
    add("- **D. Streamlit application:** launch, UI, every recommendation mode, protected pages, "
        "workflow from login to recommendations.")
    add("- **E. Authentication:** sign-up rules, login, pre-registered users, saved liked talks.")
    add("")
    add("## 2. Summary")
    add("")
    add(f"| Total | Passed | Failed | Skipped |")
    add(f"|---|---|---|---|")
    add(f"| {total} | {passed} | {failed} | {skipped} |")
    add("")
    add("## 3. Test cases and results")
    add("")
    add("| ID | Scenario | Steps | Expected result | Actual result | Status |")
    add("|---|---|---|---|---|---|")
    for _, r in df.iterrows():
        add(f"| {r['ID']} | {clean_cell(r['Scenario'])} | {clean_cell(r['Steps'])} | "
            f"{clean_cell(r['Expected'])} | {clean_cell(r['Actual'])} | **{r['Status']}** |")
    add("")
    add("## 4. Errors or issues identified")
    add("")
    problems = df[df["Status"] == "FAIL"]
    if problems.empty:
        add("No failing test cases in the latest run. Write below any problems you found "
            "and fixed while testing (what happened, and how you fixed it).")
    else:
        for _, r in problems.iterrows():
            add(f"- **{r['ID']} - {r['Scenario']}:** {clean_cell(r['Actual'], 400)}")
            add("  - How it was addressed: _(fill in)_")
    add("")
    add("Issues found and fixed during development (edit this list to match your experience):")
    add("")
    add("- Recommendation cards showed raw HTML because Markdown treated indented HTML as a code block. "
        "Fixed with a `render_html()` helper that strips indentation and blank lines.")
    add("- The Evaluation page reported missing metrics because the CSV used `precision_10` instead of "
        "`Precision@10`. Fixed with column-name normalization.")
    add("- New users had no interaction history. Fixed with a cold-start mode based on liked talks, tags, "
        "or a text description.")
    add("")
    add("## 5. Screenshots of important outputs")
    add("")
    add("Save screenshots in `testing/screenshots/` and reference them here:")
    add("")
    for item in ["Login and sign-up page", "Home search results", "Recommendations: My profile",
                 "Recommendations: Similar to a talk (with 'Because you liked')",
                 "Recommendations: Select tags", "Model Insights page", "Evaluation page",
                 "Terminal output of `python run_tests.py`"]:
        add(f"- [ ] {item}")
    add("")
    add("## 6. Limitations and possible improvements")
    add("")
    add("**Limitations**")
    add("")
    add("- Offline evaluation uses a small interaction dataset (100 users, about 3,400 interactions), "
        "so metric values are noisy.")
    add("- Relevance in test C8 is measured by shared tags, which is a proxy and not human judgment.")
    add("- New users rely on content similarity only; their likes do not retrain the collaborative model.")
    add("- Pre-registered demo accounts share one default password, and accounts are stored in a local "
        "SQLite file, which is not suitable for a large public deployment.")
    add("- If `sentence-transformers` is not installed, free-text search falls back to keyword matching.")
    add("")
    add("**Possible improvements**")
    add("")
    add("- Collect more interactions and retrain the SVD model periodically using the saved likes.")
    add("- Add diversity and novelty metrics, and a small user study for relevance.")
    add("- Move the recommender behind an API and use a managed database and per-user passwords.")
    add("")

    (out / "TEST_REPORT.md").write_text("\n".join(lines), encoding="utf-8")

    print("\n" + "=" * 60)
    print(f"Total {total} | Passed {passed} | Failed {failed} | Skipped {skipped}")
    print(f"Report: {out / 'TEST_REPORT.md'}")
    print(f"CSV:    {out / 'test_results.csv'}")


if __name__ == "__main__":
    if LOAD_ERROR:
        print(f"WARNING: model could not be loaded -> {LOAD_ERROR}")
    write_reports()