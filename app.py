import html as _html

import pandas as pd
import streamlit as st

from ui import (
    apply_theme,
    render_sidebar,
    render_html,
    render_hero,
    section_heading,
    stat_card,
)
from auth import auth_gate, logout_button, get_current_user, add_like, get_likes
from sbert_backend import load_recommender
from search_engine import search_talks


st.set_page_config(
    page_title="TED Discover | Home",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()
render_sidebar()


# -----------------------------------------
# LOAD PROJECT DATA (cached)
# -----------------------------------------

try:
    model = load_recommender()
except Exception as error:
    st.error(f"Unable to load project data: {error}")
    st.stop()

metadata = model["metadata"]
interactions = model["interactions"]
user_ids = model["user_item_matrix"].index.tolist()


# -----------------------------------------
# LOGIN FIRST
# -----------------------------------------

if get_current_user() is None:
    render_hero(
        title="Ideas Worth Discovering.\nTalks Worth Remembering.",
        description=(
            "Log in or create an account to search TED Talks by topic "
            "and get recommendations built around your interests."
        ),
        label="YOUR PERSONALIZED DISCOVERY ENGINE",
    )

user = auth_gate(valid_user_ids=user_ids)     # stops here until logged in
logout_button()

username = user["username"]


# =========================================================
# EVERYTHING BELOW IS ONLY SHOWN AFTER LOGIN
# =========================================================

render_hero(
    title="What do you want to learn today?",
    description=(
        "Search any topic to find related TED Talks, or open "
        "Recommendations for talks picked just for you."
    ),
    label=f"WELCOME BACK, {username}".upper(),
)


# -----------------------------------------
# TOPIC SEARCH
# -----------------------------------------

def set_query(topic):
    st.session_state["search_query"] = topic


def get_popular_topics(n=6):
    if "topics" not in metadata.columns:
        return []

    topics = (
        metadata["topics"]
        .dropna()
        .astype(str)
        .str.replace(r"[\[\]'\"]", "", regex=True)
        .str.split(",")
        .explode()
        .str.strip()
    )

    topics = topics[topics.ne("")]
    return topics.value_counts().head(n).index.tolist()


def talk_result_card(row, number):

    title = _html.escape(str(row["title"]))
    speaker = _html.escape(str(row.get("speaker_1", "Speaker unavailable")))

    render_html(f"""
        <div style="color:#F87180; font-size:11px; letter-spacing:2px; font-weight:800;">
            RESULT #{number}
        </div>
        <div style="font-size:21px; font-weight:800; margin:6px 0 4px 0;">
            {title}
        </div>
        <div style="color:#94A3B8; font-size:14px; margin-bottom:6px;">
            🎤 {speaker}
        </div>
    """)

    if "topics" in row.index and pd.notna(row["topics"]):
        st.caption(f"Topics: {row['topics']}")

    if "description" in row.index and pd.notna(row["description"]):
        description = str(row["description"])
        st.write(description[:400] + ("..." if len(description) > 400 else ""))

    a1, a2 = st.columns([1, 1])

    with a1:
        talk_id = str(row["talk_id"])
        if talk_id in saved_likes:
            st.caption("✅ In your liked talks")
        else:
            st.button(
                "❤ Save to my liked talks",
                key=f"home_like_{talk_id}",
                on_click=add_like,
                args=(username, talk_id)
            )

    with a2:
        if "url" in row.index:
            url = row["url"]
            if isinstance(url, str) and url.startswith("http"):
                st.link_button("▶ Watch TED Talk", url)


saved_likes = set(get_likes(username))

section_heading("Search TED Talks by topic")

c1, c2 = st.columns([4, 1])

with c1:
    query = st.text_input(
        "🔍 Search any topic",
        key="search_query",
        placeholder="e.g. climate change, creativity, artificial intelligence..."
    )

with c2:
    top_n = st.selectbox(
        "Results",
        options=[5, 10, 15, 20],
        index=1
    )

chips = get_popular_topics()

if chips:
    st.caption("Popular topics:")
    chip_columns = st.columns(len(chips))

    for column, topic in zip(chip_columns, chips):
        column.button(
            topic,
            key=f"chip_{topic}",
            on_click=set_query,
            args=(topic,),
            width="stretch"
        )

query = (query or "").strip()

if query:

    with st.spinner(f"Searching TED Talks about “{query}”..."):
        results, method = search_talks(model, query, top_n=top_n)

    st.divider()

    if results.empty:

        st.info("No talks found. Try a different topic.")

    else:

        st.markdown(f"### Talks related to “{query}”")
        st.caption(f"{len(results)} results · {method}")

        for _, row in results.iterrows():
            with st.container(border=True):
                talk_result_card(row, int(row["rank"]))

else:

    # -----------------------------------------
    # PROJECT OVERVIEW (shown until the user searches)
    # -----------------------------------------

    st.write("")
    st.divider()

    section_heading("Your discovery universe")

    s1, s2, s3, s4 = st.columns(4)

    with s1:
        stat_card("TED TALKS", f"{len(metadata):,}", "Talks in the dataset")

    with s2:
        stat_card("USER PROFILES", f"{len(user_ids):,}", "Available user profiles")

    with s3:
        stat_card("INTERACTIONS", f"{len(interactions):,}", "Recorded user preferences")

    with s4:
        stat_card("AI MODELS", "05", "Compared during evaluation")

    st.write("")
    st.caption(
        "Use the sidebar to open Recommendations (personalized for you), "
        "Model Insights, and Evaluation."
    )


st.write("")
st.divider()

render_html("""
    <p style="text-align:center; color:#8490A3; font-size:13px; padding:15px;">
        TED DISCOVER · Turning curiosity into discovery
    </p>
""")
