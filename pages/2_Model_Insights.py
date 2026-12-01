import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from ui import apply_theme, render_sidebar, stat_card, feature_card
from sbert_backend import load_recommender


st.set_page_config(
    page_title="TED Discover | AI Insights",
    page_icon="🧠",
    layout="wide"
)

apply_theme()
render_sidebar()


# Shared chart styling so charts match the dark theme
def style_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#F8FAFC",
    )
    return fig


# -----------------------------------------
# HEADER
# -----------------------------------------

st.title("🧠 Inside the Recommendation Engine")

st.write(
    "Explore how machine learning understands TED Talks "
    "and generates personalized recommendations."
)

st.divider()


# -----------------------------------------
# LOAD DATA
# -----------------------------------------

try:

    model = load_recommender()

    metadata = model["metadata"]
    interactions = model["interactions"]
    user_item_matrix = model["user_item_matrix"]
    content_matrix = model["content_matrix"]
    n_components = model["n_components"]

except Exception as error:

    st.error(f"Unable to load model information: {error}")
    st.stop()


# -----------------------------------------
# DATASET OVERVIEW
# -----------------------------------------

st.markdown("### 📚 Dataset overview")

c1, c2, c3, c4 = st.columns(4)

with c1:
    stat_card("TED TALKS", f"{len(metadata):,}", "Available talk records")

with c2:
    stat_card("USERS", f"{user_item_matrix.shape[0]:,}", "Unique user profiles")

with c3:
    stat_card("INTERACTIONS", f"{len(interactions):,}", "User-talk rating records")

with c4:
    stat_card(
        "SBERT DIMENSIONS",
        f"{content_matrix.shape[1]:,}",
        "Features per talk embedding"
    )


st.write("")
st.divider()


# -----------------------------------------
# RECOMMENDATION ARCHITECTURE
# -----------------------------------------

st.markdown("### ⚙️ How the recommendation engine works")

c1, c2 = st.columns(2)

with c1:
    feature_card(
        title="SBERT Content-Based Filtering",
        description=(
            "SBERT converts TED Talk content into numerical embeddings. "
            "The system creates a user preference profile from positively "
            "rated talks and compares it with the embeddings of other talks."
            "<br><br><b>Contribution: 40%</b>"
        ),
        icon="🧠",
        allow_html=True,
    )

with c2:
    feature_card(
        title="Collaborative Filtering",
        description=(
            "Truncated SVD analyzes the user-item interaction matrix to "
            "identify latent patterns in user preferences and predict "
            "talk relevance."
            "<br><br><b>Contribution: 60%</b>"
        ),
        icon="👥",
        allow_html=True,
    )


st.write("")

st.markdown("### 🔗 Hybrid score calculation")

st.latex(
    r"HybridScore = 0.60(CF) + 0.40(SBERT)"
)

st.caption(
    "Both component scores are normalized before the "
    "weighted combination. Previously rated talks are excluded."
)

st.divider()


# -----------------------------------------
# MODEL TECHNICAL DETAILS
# -----------------------------------------

st.markdown("### 🔬 Model technical information")

c1, c2, c3 = st.columns(3)

c1.metric("SBERT Embedding Dimensions", content_matrix.shape[1])
c2.metric("SVD Components", n_components)
c3.metric("Collaborative Weight", "60%")

st.write("")

st.info(
    "The project uses the all-MiniLM-L6-v2 SBERT embedding "
    "representation generated during the earlier milestone. "
    "The application loads the saved embeddings rather than "
    "generating them again for every request."
)


# -----------------------------------------
# INTERACTION DISTRIBUTION
# -----------------------------------------

st.divider()

st.markdown("### 📊 User interaction analysis")

if "rating" in interactions.columns:

    rating_counts = (
        interactions["rating"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    rating_counts.columns = ["Rating", "Number of Interactions"]

    fig = px.bar(
        rating_counts,
        x="Rating",
        y="Number of Interactions",
        text="Number of Interactions",
        title="Distribution of User Ratings",
        color_discrete_sequence=["#D92338"]
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(style_chart(fig), width="stretch")

else:

    st.info("Rating information is unavailable.")


# -----------------------------------------
# TOPIC DISTRIBUTION
# -----------------------------------------

st.divider()

st.markdown("### 🌍 Explore popular TED Talk topics")

if "topics" in metadata.columns:

    topic_data = (
        metadata["topics"]
        .dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )

    topic_data = topic_data[topic_data.ne("")]

    top_topics = topic_data.value_counts().head(12)

    if not top_topics.empty:

        fig = px.bar(
            x=top_topics.values,
            y=top_topics.index,
            orientation="h",
            labels={"x": "Number of Talks", "y": "Topic"},
            title="Most Common TED Talk Topics",
            color_discrete_sequence=["#D92338"]
        )

        fig.update_layout(yaxis={"categoryorder": "total ascending"})

        st.plotly_chart(style_chart(fig), width="stretch")

else:

    st.info("Topic information is unavailable.")


# -----------------------------------------
# SAMPLE DATASET
# -----------------------------------------

st.divider()

st.markdown("### 📖 Explore the TED Talks dataset")

display_columns = [
    column for column in ["title", "speaker_1", "topics", "views", "duration"]
    if column in metadata.columns
]

st.dataframe(
    metadata[display_columns].head(15),
    width="stretch",
    hide_index=True
)

st.caption("TED Discover | SBERT + Truncated SVD")