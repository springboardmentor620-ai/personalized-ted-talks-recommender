"""Streamlit demo for the same recommendation engine used by React."""
import json
import os
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import streamlit as st

api_url = os.getenv("TED_API_URL", "http://127.0.0.1:8001").rstrip("/")

st.title("TED Talks Recommender")
with st.form("search"):
    query = st.text_input("Topic or talk title")
    limit = st.slider("Results", min_value=1, max_value=20, value=5)
    submitted = st.form_submit_button("Search")

if submitted:
    if not query.strip():
        st.warning("Enter a topic or talk title.")
        st.stop()

    params = urlencode({"query": query.strip(), "n": limit})
    try:
        with urlopen(f"{api_url}/search?{params}", timeout=30) as response:
            recommendations = json.load(response).get("recommendations", [])
    except (URLError, TimeoutError, ValueError):
        st.error("Could not load recommendations. Check that the FastAPI server is running.")
        st.stop()

    if not recommendations:
        st.info("No talks matched your search.")
    for talk in recommendations:
        st.subheader(talk["title"])
        st.write(talk.get("speaker_name") or "")
        st.write(talk.get("about_talk") or "")
        link = talk.get("link") or talk.get("Link")
        if link and link.startswith("https://www.ted.com/"):
            st.link_button("Watch on TED", link)