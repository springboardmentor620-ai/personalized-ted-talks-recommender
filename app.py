
import streamlit as st
import pandas as pd
import numpy as np
from scipy.sparse import load_npz
import joblib
import re

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="TED Talks | Discover Ideas",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# 2. WEBSITE DESIGN
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #101010;
    color: #FFFFFF;
}

header[data-testid="stHeader"] {
    background: #101010;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

.brand {
    display: inline-block;
    max-width: 100%;
    white-space: nowrap;
    font-size: clamp(27px, 3vw, 36px);
    font-weight: 900;
    line-height: 1.5;
    letter-spacing: -1.5px;
    color: #EB0028;
    padding: 8px 0 12px;
    overflow: visible;
}

div[data-testid="stMarkdownContainer"]:has(.brand) {
    overflow: visible;
}

.brand span {
    color: white;
}

.top-caption {
    display: block;
    width: 100%;
    max-width: 100%;
    box-sizing: border-box;
    color: #999999;
    font-size: clamp(9px, 0.8vw, 11px);
    letter-spacing: 1.4px;
    line-height: 1.5;
    font-weight: 600;
    white-space: normal;
    overflow-wrap: anywhere;
    text-align: right;
}

.hero-box {
    background: linear-gradient(120deg, #302020, #171717);
    border: 1px solid #493333;
    border-radius: 20px;
    padding: 42px;
    margin: 25px 0 30px;
}

.hero-tag {
    color: #FF526A;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 3px;
}

.hero-title {
    font-size: clamp(36px, 5vw, 58px);
    font-weight: 900;
    line-height: 1.15;
    color: white;
}

.hero-description {
    color: #C8C8C8;
    font-size: 16px;
    line-height: 1.8;
}

.section-subtitle {
    color: #999999;
    font-size: 14px;
}

.speaker {
    color: #FF526A;
    font-size: 13px;
    font-weight: 700;
}

div[data-testid="stTextInput"] input {
    background: #1D1D1D;
    color: white;
    border: 1px solid #555555;
    border-radius: 10px;
    min-height: 48px;
}

div[data-testid="stSelectbox"] > div {
    background: #1D1D1D;
}

div.stButton > button {
    background: #EB0028;
    color: white;
    border: 1px solid #EB0028;
    border-radius: 8px;
    font-weight: 700;
    min-height: 42px;
}

div.stButton > button:hover {
    background: #C90024;
    color: white;
    border-color: #C90024;
}

div.stButton > button[kind="secondary"] {
    background: #1D1D1D;
    color: white;
    border: 1px solid #444444;
}

div.stButton > button[kind="secondary"]:hover {
    background: #302020;
    border-color: #EB0028;
}

div[data-testid="stMetric"] {
    background: #1D1D1D;
    border: 1px solid #383838;
    padding: 18px;
    border-radius: 12px;
}

.footer {
    border-top: 1px solid #383838;
    margin-top: 65px;
    padding-top: 25px;
    color: #999999;
    font-size: 13px;
    text-align: center;
}

@media(max-width: 700px) {
    .hero-box {
        padding: 25px 20px;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. LOAD DATA AND TRAINED MODELS
# =========================================================

@st.cache_data
def load_talks():

    app_data = pd.read_csv(
        "data/processed/ted_talks_app.csv"
    )

    mapping = pd.read_csv(
        "data/processed/complete_talk_mapping.csv"
    )

    # Align talk metadata with the exact model index.
    app_data["id"] = app_data["id"].astype(str)
    mapping["talk_id"] = mapping["talk_id"].astype(str)

    talks = mapping.merge(
        app_data,
        left_on="talk_id",
        right_on="id",
        how="left",
        validate="one_to_one",
        suffixes=("_mapping", "")
    )

    talks = talks.sort_values(
        "talk_index"
    ).reset_index(drop=True)

    if talks["title"].isna().any():
        raise ValueError(
            "Some talk titles could not be matched to the model mapping."
        )

    return talks


@st.cache_resource
def load_models():

    similarity = load_npz(
        "data/processed/ted_similarity_matrix.npz"
    )

    train_matrix = load_npz(
        "data/processed/train_matrix.npz"
    )

    transcript_matrix = load_npz(
        "data/processed/transcript_tfidf_matrix.npz"
    )

    transcript_vectorizer = joblib.load(
        "models/transcript_tfidf_vectorizer.pkl"
    )

    # Existing tag TF-IDF assets for interest-based recommendations.
    tag_matrix = load_npz(
        "data/processed/tag_tfidf_matrix.npz"
    )

    tag_vectorizer = joblib.load(
        "models/tag_tfidf_vectorizer.pkl"
    )

    user_factors = np.load(
        "models/user_factors.npy"
    )

    item_factors = np.load(
        "models/item_factors.npy"
    )

    user_mapping = pd.read_csv(
        "data/processed/user_index_mapping.csv"
    )

    return (
        similarity,
        train_matrix,
        transcript_matrix,
        transcript_vectorizer,
        tag_matrix,
        tag_vectorizer,
        user_factors,
        item_factors,
        user_mapping
    )


try:
    talks = load_talks()

    (
        similarity,
        train_matrix,
        transcript_matrix,
        transcript_vectorizer,
        tag_matrix,
        tag_vectorizer,
        user_factors,
        item_factors,
        user_mapping
    ) = load_models()

except Exception as error:
    st.error(f"Unable to load project data: {error}")
    st.stop()


# =========================================================
# 4. CHECK MODEL DIMENSIONS
# =========================================================

talk_count = len(talks)

if not (
    talk_count
    == similarity.shape[0]
    == similarity.shape[1]
    == transcript_matrix.shape[0]
    == tag_matrix.shape[0]
    == item_factors.shape[0]
    == train_matrix.shape[1]
):
    st.error(
        "Talk dataset and trained model dimensions do not match. "
        "Please verify the processed files."
    )
    st.stop()

if train_matrix.shape[0] != user_factors.shape[0]:
    st.error("User model dimensions do not match.")
    st.stop()

if tag_matrix.shape[1] != len(tag_vectorizer.get_feature_names_out()):
    st.error("Tag TF-IDF matrix and vectorizer feature dimensions do not match.")
    st.stop()


# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def normalize_scores(scores):

    minimum = scores.min()
    maximum = scores.max()

    if maximum == minimum:
        return np.zeros_like(scores)

    return (scores - minimum) / (maximum - minimum)


def get_talk(index):

    return talks.iloc[int(index)]


def get_tag_recommendations(selected_interests, number_to_return):
    """Rank talks using the saved tag vectorizer and tag TF-IDF matrix."""
    if not selected_interests:
        return []

    # Transform each selected interest separately so unrelated selections
    # do not accidentally create additional bigrams between one another.
    interest_vectors = tag_vectorizer.transform(selected_interests)
    query_vector = interest_vectors.mean(axis=0)
    query_vector = np.asarray(query_vector)

    query_norm = np.linalg.norm(query_vector)
    if query_norm == 0:
        return []

    query_vector = query_vector / query_norm
    scores = np.asarray(tag_matrix @ query_vector.T).ravel()

    # Stable descending order; remove zero-score talks because they have no
    # overlap with the selected interests.
    ranked = np.argsort(-scores, kind="stable")
    ranked = [int(i) for i in ranked if scores[i] > 0][:number_to_return]
    return [(i, float(scores[i])) for i in ranked]


def show_talk_card(talk, rank=None, score=None, explanation=None):

    title = talk.get("title", "Untitled TED Talk")
    speaker = talk.get("speaker", "Unknown speaker")
    description = talk.get("clean_description", "")
    tags = talk.get("clean_tags", "")
    url = talk.get("url", "")

    with st.container(border=True):

        if rank is not None:
            st.markdown(f"### {rank}. {title}")
        else:
            st.markdown(f"### {title}")

        st.markdown(
            f'<div class="speaker">🎤 {speaker}</div>',
            unsafe_allow_html=True
        )

        if pd.notna(description) and str(description).strip():
            st.write(str(description)[:450])

        if pd.notna(tags) and str(tags).strip():
            st.caption("🏷️ " + str(tags)[:250])

        if score is not None:
            st.caption(
                f"Recommendation score: {score:.4f}"
            )

        if explanation:
            st.info(explanation)

        if isinstance(url, str) and url.startswith("http"):
            st.link_button(
                "▶ Watch TED Talk",
                url
            )


# =========================================================
# 6. HEADER
# =========================================================

left, right = st.columns([1, 1.35], gap="large")

with left:
    st.markdown(
        '<div class="brand">TED<span> TALKS</span></div>',
        unsafe_allow_html=True
    )

with right:
    st.markdown(
        '<div style="text-align:right;padding-top:15px" '
        'class="top-caption">DISCOVER IDEAS WORTH SPREADING</div>',
        unsafe_allow_html=True
    )

st.markdown("---")


# =========================================================
# 7. TOP NAVIGATION
# =========================================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "search_query" not in st.session_state:
    st.session_state.search_query = ""

# Keep the Explore page's editable input separate from the last submitted query.
# This prevents a previous Home/Explore search from being reused accidentally.
if "explore_search_input" not in st.session_state:
    st.session_state.explore_search_input = st.session_state.search_query

if "explore_submitted_query" not in st.session_state:
    st.session_state.explore_submitted_query = st.session_state.search_query

if "recommendations" not in st.session_state:
    st.session_state.recommendations = None

nav_items = [
    "Home",
    "Explore Talks",
    "Recommendations",
    "About"
]

nav_columns = st.columns([1, 1.5, 1.7, 1])

for i, item in enumerate(nav_items):

    with nav_columns[i]:

        if st.button(
            item,
            key=f"navigation_{i}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.page == item
                else "secondary"
            )
        ):

            st.session_state.page = item
            st.rerun()


page = st.session_state.page


# =========================================================
# 8. HOMEPAGE
# =========================================================

if page == "Home":

    st.markdown(
        '<div class="hero-box">'
        '<div class="hero-tag">IDEAS CHANGE EVERYTHING</div>'
        '<div class="hero-title">'
        'Discover ideas.<br>Expand your world.'
        '</div>'
        '<div class="hero-description">'
        'Explore inspiring TED Talks from brilliant thinkers, '
        'innovators and creators. Search for topics that interest '
        'you and discover ideas that can change your perspective.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("## What do you want to discover?")

    st.markdown(
        '<div class="section-subtitle">'
        'Search by keyword, speaker, topic or idea.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.form("home_search_form"):

        query = st.text_input(
            "Search TED Talks",
            key="home_search_input",
            placeholder=(
                "Try artificial intelligence, motivation, "
                "science, technology..."
            )
        )

        search_clicked = st.form_submit_button(
            "🔍 Search TED Talks",
            use_container_width=True
        )

    if search_clicked:

        if query.strip():

            clean_query = query.strip()
            st.session_state.search_query = clean_query
            st.session_state.explore_search_input = clean_query
            st.session_state.explore_submitted_query = clean_query
            st.session_state.page = "Explore Talks"
            st.rerun()

        else:
            st.warning("Please enter a keyword.")

    st.markdown("### Explore popular topics")

    topics = [
        "Technology",
        "Science",
        "Artificial Intelligence",
        "Psychology",
        "Motivation",
        "Environment"
    ]

    topic_columns = st.columns(3)

    for i, topic in enumerate(topics):

        with topic_columns[i % 3]:

            if st.button(
                f"✦ {topic}",
                key=f"topic_{i}",
                use_container_width=True
            ):

                st.session_state.search_query = topic
                st.session_state.explore_search_input = topic
                st.session_state.explore_submitted_query = topic
                st.session_state.page = "Explore Talks"
                st.rerun()

    st.markdown("---")

    st.markdown("## Featured TED Talks")

    featured = talks.head(6)

    columns = st.columns(2)

    for i, (_, talk) in enumerate(featured.iterrows()):

        with columns[i % 2]:
            show_talk_card(talk)

    st.markdown("---")

    c1, c2, c3 = st.columns(3)

    c1.metric("TED Talks", f"{len(talks):,}")
    c2.metric("User Profiles", f"{len(user_mapping):,}")
    c3.metric("Recommendation Methods", "4")


# =========================================================
# 9. SEARCH PAGE
# =========================================================

elif page == "Explore Talks":

    st.markdown("## Explore TED Talks")

    st.write(
        "Search the TED Talks collection by title, speaker, "
        "tags, description or transcript."
    )

    with st.form("explore_search_form", clear_on_submit=False):

        search_query = st.text_input(
            "Search TED Talks",
            key="explore_search_input",
            placeholder=(
                "Search AI, leadership, climate, motivation..."
            )
        )

        submitted = st.form_submit_button(
            "🔍 Search",
            use_container_width=True
        )

    # Only update displayed results when the user presses Search.
    # The input and submitted query are deliberately separate state values.
    if submitted:
        clean_query = search_query.strip()
        st.session_state.explore_submitted_query = clean_query
        st.session_state.search_query = clean_query

    query = st.session_state.explore_submitted_query.strip()

    if query:

        searchable = (
            talks["title"].fillna("").astype(str) + " " +
            talks["speaker"].fillna("").astype(str) + " " +
            talks["clean_tags"].fillna("").astype(str) + " " +
            talks["clean_description"].fillna("").astype(str) + " " +
            talks["ted_event"].fillna("").astype(str)
        ).str.lower()

        metadata_matches = searchable.str.contains(
            re.escape(query.lower()),
            regex=True,
            na=False
        )

        query_vector = transcript_vectorizer.transform(
            [query]
        )

        transcript_scores = (
            query_vector @ transcript_matrix.T
        ).toarray().ravel()

        matching_indices = np.where(
            metadata_matches.to_numpy()
            | (transcript_scores > 0)
        )[0]

        ranked_indices = sorted(
            matching_indices,
            key=lambda i: (
                bool(metadata_matches.iloc[i]),
                transcript_scores[i]
            ),
            reverse=True
        )

        st.markdown(
            f"### Results for: **{query}**"
        )

        st.caption(
            f"{len(ranked_indices)} matching TED Talks found"
        )

        if len(ranked_indices) == 0:

            st.info(
                "No matching talks found. "
                "Try another keyword."
            )

        for index in ranked_indices[:40]:

            show_talk_card(
                get_talk(index),
                score=float(transcript_scores[index])
            )

        if len(ranked_indices) > 40:
            st.caption(
                "Showing the first 40 results. "
                "Refine your search for more specific talks."
            )

    else:

        st.info(
            "Enter a keyword above to discover TED Talks."
        )


# =========================================================
# 10. RECOMMENDATIONS PAGE
# =========================================================

elif page == "Recommendations":

    st.markdown("## Personalized TED Talk Recommendations")

    st.write(
        "Discover relevant TED Talks using content, selected interests, "
        "historical user preferences or a combination of methods."
    )

    methods = [
        "Content-Based Filtering",
        "Interest-Based Recommendations",
        "Collaborative Filtering",
        "Hybrid Recommendation"
    ]

    method = st.selectbox(
        "Choose recommendation method",
        methods
    )

    top_n = st.slider(
        "Number of recommendations",
        min_value=3,
        max_value=15,
        value=5
    )

    if method == "Content-Based Filtering":

        st.markdown("### Find talks similar to your favourite")

        selected_title = st.selectbox(
            "Select a TED Talk",
            talks["title"].fillna("Untitled TED Talk").tolist()
        )

        if st.button("Discover Similar Talks", use_container_width=True):
            selected_matches = talks.index[
                talks["title"].fillna("Untitled TED Talk") == selected_title
            ].tolist()

            if not selected_matches:
                st.error("The selected TED Talk could not be found.")
            else:
                selected_index = int(selected_matches[0])
                scores = similarity.getrow(selected_index).toarray().ravel()
                scores[selected_index] = -np.inf
                indices = np.argsort(-scores, kind="stable")
                indices = [int(i) for i in indices if np.isfinite(scores[i])][:top_n]

                st.session_state.recommendations = [
                    (i, float(scores[i])) for i in indices
                ]
                st.session_state.result_method = method
                st.session_state.result_explanation = (
                    f"Recommended because this talk is similar to your selected favourite: {selected_title}."
                )

    elif method == "Interest-Based Recommendations":

        st.markdown("### Choose topics that interest you")
        st.caption(
            "Choose one or more available terms from the saved TED tag vocabulary. "
            "Recommendations are ranked using TF-IDF cosine similarity."
        )

        # Use the actual saved vocabulary. Single-word vocabulary entries make
        # a manageable topic selector; the saved vectorizer still applies its
        # trained unigram/bigram analysis to each selected interest.
        vocabulary_terms = [
            term for term in tag_vectorizer.get_feature_names_out().tolist()
            if " " not in term
        ]
        vocabulary_terms = sorted(set(vocabulary_terms))

        selected_interests = st.multiselect(
            "Select your interests",
            options=vocabulary_terms,
            placeholder="For example: technology, science, creativity..."
        )

        if st.button("Find Talks Based on My Interests", use_container_width=True):
            if not selected_interests:
                st.warning("Please select at least one interest.")
                st.session_state.recommendations = None
            else:
                results = get_tag_recommendations(selected_interests, top_n)
                if not results:
                    st.warning(
                        "No talks matched those interests. Try selecting different topics."
                    )
                    st.session_state.recommendations = None
                else:
                    st.session_state.recommendations = results
                    st.session_state.result_method = method
                    readable_interests = ", ".join(selected_interests)
                    st.session_state.result_explanation = (
                        "Recommended because the talk's TED tags match your selected interests: "
                        f"{readable_interests}."
                    )

    elif method == "Collaborative Filtering":

        st.markdown("### Discover based on historical user preferences")
        st.caption(
            "These are anonymized historical profiles from the dataset, not personal or authenticated accounts."
        )

        eligible_users = [
            i for i in range(train_matrix.shape[0])
            if train_matrix[i].nnz > 0
        ]

        if not eligible_users:
            st.warning("No historical user profiles with interactions are available.")
        else:
            selected_user = st.selectbox(
                "Select a sample historical user profile",
                eligible_users,
                format_func=lambda i: f"Historical User Profile {i + 1}"
            )

            if st.button("Generate Recommendations", use_container_width=True):
                scores = (user_factors[selected_user] @ item_factors.T).ravel()
                liked = train_matrix[selected_user].toarray().ravel()
                scores = scores.copy()
                scores[liked > 0] = -np.inf
                indices = np.argsort(-scores, kind="stable")
                indices = [int(i) for i in indices if np.isfinite(scores[i])][:top_n]

                st.session_state.recommendations = [
                    (i, float(scores[i])) for i in indices
                ]
                st.session_state.result_method = method
                st.session_state.result_explanation = (
                    "Recommended based on historical preference patterns from the selected anonymized user profile."
                )

    else:

        st.markdown("### Combine content and historical preference signals")
        st.caption(
            "Select an anonymized historical profile. Previously liked talks are excluded."
        )

        eligible_users = [
            i for i in range(train_matrix.shape[0])
            if train_matrix[i].nnz > 0
        ]

        if not eligible_users:
            st.warning("No historical user profiles with interactions are available.")
        else:
            selected_user = st.selectbox(
                "Select a sample historical user profile",
                eligible_users,
                format_func=lambda i: f"Historical User Profile {i + 1}"
            )

            alpha = st.slider(
                "Content-based weight",
                min_value=0.0,
                max_value=1.0,
                value=0.5,
                step=0.05
            )

            if st.button("Generate Hybrid Recommendations", use_container_width=True):
                liked_indices = train_matrix[selected_user].indices
                if len(liked_indices) == 0:
                    st.warning("This profile has no liked talks available for hybrid recommendations.")
                    st.session_state.recommendations = None
                else:
                    content_scores = np.asarray(
                        similarity[liked_indices].mean(axis=0)
                    ).ravel()
                    collab_scores = (
                        user_factors[selected_user] @ item_factors.T
                    ).ravel()

                    hybrid_scores = (
                        alpha * normalize_scores(content_scores)
                        + (1 - alpha) * normalize_scores(collab_scores)
                    )
                    hybrid_scores[liked_indices] = -np.inf
                    indices = np.argsort(-hybrid_scores, kind="stable")
                    indices = [int(i) for i in indices if np.isfinite(hybrid_scores[i])][:top_n]

                    st.session_state.recommendations = [
                        (i, float(hybrid_scores[i])) for i in indices
                    ]
                    st.session_state.result_method = method
                    st.session_state.result_explanation = (
                        "Recommended by combining content similarity and collaborative preference signals."
                    )

    if (
        st.session_state.recommendations is not None
        and st.session_state.get("result_method") == method
    ):

        st.markdown("---")
        st.markdown("### Your Recommended TED Talks")

        explanation = st.session_state.get("result_explanation")
        if explanation:
            st.caption(explanation)

        results = st.session_state.recommendations
        if not results:
            st.info("No recommendations are available for this selection.")
        else:
            for rank, (index, score) in enumerate(results, start=1):
                if 0 <= index < len(talks):
                    show_talk_card(
                        get_talk(index),
                        rank=rank,
                        score=score,
                        explanation=explanation
                    )


# =========================================================
# 11. ABOUT PAGE
# =========================================================

elif page == "About":

    st.markdown("## About This Project")

    st.markdown(
        '<div class="hero-box">'
        '<div class="hero-tag">MACHINE LEARNING PROJECT</div>'
        '<div class="hero-title">'
        'Personalized TED Talks<br>Recommendation System'
        '</div>'
        '<div class="hero-description">'
        'An intelligent discovery platform that uses talk content '
        'and user preference patterns to recommend relevant ideas.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Recommendation Techniques")

    st.markdown("""
    **Content-Based Filtering**

    Uses TF-IDF representations and cosine similarity
    to discover talks with related content.

    **Interest-Based Recommendations**

    Uses the saved tag TF-IDF vectorizer and cosine similarity
    to recommend talks matching selected topics.

    **Collaborative Filtering**

    Uses anonymized historical user-item interactions and matrix factorization
    to predict user preferences.

    **Hybrid Recommendation**

    Combines content-based and collaborative signals
    to generate personalized recommendations.
    """)

    st.markdown("### Project Dataset")

    st.write(f"Total TED Talks: {len(talks):,}")
    st.write(f"Total User Profiles: {len(user_mapping):,}")


# =========================================================
# 12. WEBSITE FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    """
    <div class="footer">
        <div style="color:#EB0028;font-size:24px;font-weight:900">
            TED TALKS
        </div>
        Discover ideas. Expand your world.
        <br><br>
        Personalized TED Talks Recommendation System
        <br>
        Powered by Machine Learning
    </div>
    """,
    unsafe_allow_html=True
)
