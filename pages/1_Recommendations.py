import html as _html

import pandas as pd
import streamlit as st

from ui import apply_theme, render_sidebar, render_html
from auth import auth_gate, logout_button, add_like, remove_like, get_likes
from sbert_backend import load_recommender, recommend_for_user
from search_engine import (
    search_talks,
    recommend_similar,
    recommend_by_tags,
    get_all_tags,
)


st.set_page_config(
    page_title="TED Discover | Recommendations",
    page_icon="✨",
    layout="wide"
)

apply_theme()
render_sidebar()


# -----------------------------------------
# HEADER
# -----------------------------------------

st.title("✨ Discover Your Next TED Talk")

st.write(
    "Get recommendations from your profile, talks you liked, "
    "topic tags, or a description of what you want to learn."
)

st.divider()


# -----------------------------------------
# LOAD RECOMMENDER
# -----------------------------------------

try:
    model = load_recommender()
except Exception as error:
    st.error(f"Unable to load recommendation engine: {error}")
    st.stop()

metadata = model["metadata"].reset_index(drop=True)
user_ids = model["user_item_matrix"].index.tolist()


# -----------------------------------------
# LOGIN (stops the page until the user is logged in)
# -----------------------------------------

user = auth_gate(valid_user_ids=user_ids)
logout_button()

username = user["username"]
user_id = user["user_id"]      # int for the existing users, None for new sign-ups


# -----------------------------------------
# HELPERS
# -----------------------------------------

id_to_pos = {str(v): i for i, v in enumerate(metadata["talk_id"])}


def talk_label(i):
    speaker = metadata.loc[i, "speaker_1"] if "speaker_1" in metadata.columns else ""
    title = str(metadata.loc[i, "title"])
    return f"{title} — {speaker}" if speaker else title


def save_selected(positions, owner):
    for p in positions:
        add_like(owner, metadata.loc[p, "talk_id"])
    st.toast(f"Saved {len(positions)} talk(s) to your liked talks ❤")


# -----------------------------------------
# HOW DO YOU WANT TO DISCOVER?
# -----------------------------------------

PROFILE = "👤 My profile"
LIKED = "❤ My liked talks"
SIMILAR = "🎬 Similar to a talk"
TAGS = "🏷️ Select tags"
TEXT = "✍️ Describe interests"

mode_options = ([PROFILE] if user_id is not None else []) + [LIKED, SIMILAR, TAGS, TEXT]

st.markdown("### Personalize your discovery")

mode = st.radio(
    "How would you like to find talks?",
    options=mode_options,
    horizontal=True
)

top_n = st.selectbox(
    "Number of recommendations",
    options=[5, 10, 15, 20],
    index=1
)

results = None
kind = "similar"


# ---------- Mode 1: user profile (existing users) ----------

if mode == PROFILE:

    st.caption(
        f"Welcome back, **{username}**. Showing recommendations "
        f"for User {user_id} from the SBERT Hybrid model."
    )

    try:
        with st.spinner("Analyzing preferences and discovering TED Talks..."):
            results = recommend_for_user(model, user_id, top_n=top_n)
            kind = "hybrid"
    except Exception as error:
        st.error(f"Recommendation error: {error}")


# ---------- Mode 2: previously liked talks (saved) ----------

elif mode == LIKED:

    liked_pos = [id_to_pos[t] for t in get_likes(username) if t in id_to_pos]

    if not liked_pos:

        st.info(
            "You have not liked any talks yet. Tap ❤ on any recommendation "
            "or search result to save it, or pick talks in "
            "“Similar to a talk”."
        )

    else:

        st.caption(
            f"Recommendations based on your {len(liked_pos)} saved liked talk(s)."
        )

        with st.expander(f"Manage my liked talks ({len(liked_pos)})"):
            for pos in liked_pos:
                c1, c2 = st.columns([9, 1])
                c1.write(talk_label(pos))
                c2.button(
                    "✖",
                    key=f"unlike_{pos}",
                    on_click=remove_like,
                    args=(username, metadata.loc[pos, "talk_id"])
                )

        with st.spinner("Finding similar talks..."):
            results = recommend_similar(model, liked_pos, top_n=top_n)
            kind = "similar"


# ---------- Mode 3: enter a previously liked talk ----------

elif mode == SIMILAR:

    selected_pos = st.multiselect(
        "Pick one or more talks you liked (type to search)",
        options=list(range(len(metadata))),
        format_func=talk_label,
        key="similar_select"
    )

    if selected_pos:

        st.button(
            "❤ Save these to my liked talks",
            on_click=save_selected,
            args=(list(selected_pos), username)
        )

        with st.spinner("Finding similar talks..."):
            results = recommend_similar(model, selected_pos, top_n=top_n)
            kind = "similar"

    else:
        st.info("Pick at least one talk to see similar recommendations.")


# ---------- Mode 4: select tags ----------

elif mode == TAGS:

    selected_tags = st.multiselect(
        "Select one or more tags",
        options=get_all_tags(metadata),
        key="tag_select"
    )

    if selected_tags:

        with st.spinner("Matching talks to your tags..."):
            results = recommend_by_tags(model, selected_tags, top_n=top_n)
            kind = "tags"

    else:
        st.info("Select at least one tag to see recommendations.")


# ---------- Mode 5: describe interests ----------

else:

    description_text = st.text_input(
        "Describe what you want to learn",
        placeholder="e.g. how to build confidence and speak in public",
        key="describe_text"
    )

    if description_text.strip():

        with st.spinner("Searching TED Talks..."):
            results, _method = search_talks(model, description_text, top_n=top_n)
            kind = "text"

    else:
        st.info("Type a topic or goal to see recommendations.")


# -----------------------------------------
# DISPLAY RESULTS
# -----------------------------------------

if results is not None and not results.empty:

    saved_ids = set(get_likes(username))

    st.divider()
    st.markdown("### Your recommended talks")
    st.caption(f"{len(results)} personalized recommendations")

    search_text = st.text_input(
        "🔍 Search within recommendations",
        placeholder="Search by talk title or speaker..."
    )

    filtered = results.copy()

    if search_text:
        mask = filtered["title"].str.contains(
            search_text, case=False, na=False, regex=False
        )
        if "speaker_1" in filtered.columns:
            mask |= filtered["speaker_1"].str.contains(
                search_text, case=False, na=False, regex=False
            )
        filtered = filtered[mask]

    if filtered.empty:
        st.warning("No matching talks found.")

    for _, row in filtered.iterrows():

        talk_id = str(row["talk_id"])

        with st.container(border=True):

            title = _html.escape(str(row["title"]))
            speaker = _html.escape(str(row.get("speaker_1", "Speaker unavailable")))

            render_html(f"""
                <div style="color:#F87180; font-size:11px; letter-spacing:2px; font-weight:800;">
                    RECOMMENDATION #{int(row['rank'])}
                </div>
                <div style="font-size:21px; font-weight:800; margin:6px 0 4px 0;">
                    {title}
                </div>
                <div style="color:#94A3B8; font-size:14px; margin-bottom:6px;">
                    🎤 {speaker}
                </div>
            """)

            if "topics" in row.index and pd.notna(row["topics"]):
                st.caption(f"Tags: {row['topics']}")

            if "description" in row.index and pd.notna(row["description"]):
                description = str(row["description"])
                st.write(description[:500] + ("..." if len(description) > 500 else ""))

            # ----- scores -----
            if kind == "hybrid":

                c1, c2, c3 = st.columns(3)
                c1.metric("Hybrid Score", f"{row['hybrid_score']:.4f}")
                c2.metric("Content Score", f"{row['content_score']:.4f}")
                c3.metric("Collaborative Score", f"{row['collaborative_score']:.4f}")

            elif kind in ("similar", "tags"):

                st.metric("Match score", f"{row['similarity']:.3f}")

            # ----- explanation -----
            with st.expander("🔎 Why this talk?"):

                if kind == "hybrid":
                    st.write(
                        "This recommendation combines two signals "
                        "from the hybrid model."
                    )
                    st.write(
                        f"**SBERT Content Contribution:** "
                        f"{0.40 * row['content_score']:.4f}"
                    )
                    st.write(
                        f"**Collaborative Contribution:** "
                        f"{0.60 * row['collaborative_score']:.4f}"
                    )
                    st.write(f"**Combined Score:** {row['hybrid_score']:.4f}")

                elif kind == "similar":
                    st.write(f"Because you liked **{row['because']}**.")
                    if row.get("shared_topics"):
                        st.write(f"**Shared tags:** {row['shared_topics']}")

                elif kind == "tags":
                    if row.get("matched_tags"):
                        st.write(f"**Matches your tags:** {row['matched_tags']}")
                    else:
                        st.write(
                            "No exact tag match, but the talk is semantically "
                            "close to your selected tags."
                        )

                else:
                    st.write(
                        "This talk is semantically close to what you "
                        "described (SBERT similarity)."
                    )

            # ----- actions -----
            a1, a2 = st.columns([1, 1])

            with a1:
                if talk_id in saved_ids:
                    st.caption("✅ In your liked talks")
                else:
                    st.button(
                        "❤ Save to my liked talks",
                        key=f"like_{mode}_{talk_id}",
                        on_click=add_like,
                        args=(username, talk_id)
                    )

            with a2:
                if "url" in row.index:
                    url = row["url"]
                    if isinstance(url, str) and url.startswith("http"):
                        st.link_button("▶ Watch TED Talk", url)

    # -----------------------------------------
    # DOWNLOAD RESULTS
    # -----------------------------------------

    st.divider()

    st.download_button(
        "⬇ Download Recommendations",
        data=results.to_csv(index=False).encode("utf-8"),
        file_name=f"{username}_recommendations.csv",
        mime="text/csv"
    )

elif results is not None:

    st.info("No recommendations are available for this selection.")
