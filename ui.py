"""
ui.py - shared UI helpers for TED Discover (Streamlit)

KEY RULE: never call st.markdown(..., unsafe_allow_html=True) directly
with indented or multi-line HTML. Always use render_html(), which strips
indentation and blank lines so Markdown never turns the HTML into a
code block.
"""

import html as _html
import streamlit as st


# ============================================================
# CORE HELPERS
# ============================================================

def render_html(content: str) -> None:
    """
    Render HTML safely in Streamlit.

    - Strips leading/trailing whitespace on EVERY line
    - Removes blank lines (a blank line ends an HTML block in Markdown)
    So the HTML can never be mistaken for an indented code block.
    """
    lines = (line.strip() for line in str(content).splitlines())
    clean = "\n".join(line for line in lines if line)
    st.markdown(clean, unsafe_allow_html=True)


def safe_text(value, allow_html: bool = False) -> str:
    """
    Prepare text for insertion into HTML.

    - allow_html=False: escape everything, then turn newlines into <br>
      (so multi-line text works and never creates blank lines).
    - allow_html=True : trust the text (use only for text you wrote,
      e.g. descriptions containing <br> or <b>), only collapse blank lines.
    """
    text = "" if value is None else str(value)

    if allow_html:
        parts = [line.strip() for line in text.splitlines() if line.strip()]
        return " ".join(parts)

    parts = [_html.escape(line.strip()) for line in text.splitlines() if line.strip()]
    return "<br>".join(parts)


# ============================================================
# CUSTOM THEME AND CSS  (call apply_theme() at the top of EVERY page)
# ============================================================

def apply_theme() -> None:

    css = """
    <style>

    /* Main application */
    .stApp {
        background-color: #0B1120;
        color: #F8FAFC;
        font-family: 'Segoe UI', sans-serif;
    }

    /* Top header bar (was white) */
    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stHeader"] * {
        color: #CBD5E1;
    }

    /* Main content spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1250px;
    }

    /* Native headings / text on dark background */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp label, .stApp p {
        color: #F8FAFC;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263247;
    }

    [data-testid="stSidebar"] * {
        color: #F8FAFC;
    }

    /* TED logo */
    .ted-logo {
        color: #D92338 !important;
        font-size: 34px;
        font-weight: 900;
        letter-spacing: 2px;
    }

    /* Hero section */
    .hero {
        background: linear-gradient(135deg, #1E293B, #111827);
        padding: 38px;
        border-radius: 18px;
        border: 1px solid #334155;
        margin-bottom: 28px;
    }

    .hero-label {
        color: #F87180;
        font-size: 12px;
        letter-spacing: 2px;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .hero h1 {
        color: #FFFFFF;
        font-size: 38px;
        font-weight: 800;
        margin-bottom: 12px;
        line-height: 1.2;
    }

    .hero p {
        color: #CBD5E1;
        font-size: 17px;
        line-height: 1.6;
    }

    .hero-highlight {
        color: #F04455;
    }

    /* Section heading */
    .section-heading {
        color: #FFFFFF;
        font-size: 25px;
        font-weight: 700;
        margin-top: 28px;
        margin-bottom: 16px;
    }

    /* Statistics cards */
    .stat-card {
        background: #172033;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 22px;
        min-height: 125px;
    }

    .stat-title {
        color: #94A3B8;
        font-size: 14px;
        margin-bottom: 10px;
    }

    .stat-value {
        color: #FFFFFF;
        font-size: 29px;
        font-weight: 800;
    }

    .stat-caption {
        color: #94A3B8;
        font-size: 12px;
        margin-top: 7px;
    }

    /* Feature cards */
    .feature-card {
        background: #172033;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 23px;
        min-height: 165px;
        transition: 0.2s ease;
    }

    .feature-card:hover {
        border-color: #D92338;
        transform: translateY(-3px);
    }

    .feature-icon {
        font-size: 30px;
        margin-bottom: 12px;
    }

    .feature-title {
        color: #FFFFFF;
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 9px;
    }

    .feature-description {
        color: #CBD5E1;
        font-size: 14px;
        line-height: 1.6;
    }

    .feature-description b {
        color: #FFFFFF;
    }

    /* Talk recommendation cards */
    .talk-card {
        background: #172033;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 22px;
        margin-bottom: 15px;
    }

    .talk-card h3 {
        color: #FFFFFF;
        font-size: 19px;
    }

    .talk-card p {
        color: #CBD5E1;
        font-size: 14px;
        line-height: 1.6;
    }

    .talk-tag {
        display: inline-block;
        background: #3B1D2A;
        color: #FF8A98;
        padding: 5px 11px;
        border-radius: 20px;
        font-size: 12px;
        margin: 4px;
    }

    /* st.metric (was nearly invisible) */
    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] * {
        color: #94A3B8 !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        color: #F8FAFC !important;
    }

    /* Buttons */
    .stButton > button {
        background-color: #D92338;
        color: white;
        border: none;
        border-radius: 9px;
        padding: 10px 22px;
        font-weight: 700;
    }

    .stButton > button:hover {
        background-color: #B91C32;
        color: white;
        border: none;
    }

    /* Input fields */
    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] {
        background-color: #172033;
        color: white;
        border-radius: 8px;
    }

    /* Dataframes */
    [data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 10px;
    }

    /* Links */
    a {
        color: #FF6575 !important;
    }

    /* Divider */
    hr {
        border-color: #334155;
    }

    /* Hide Streamlit footer */
    footer {
        visibility: hidden;
    }

    </style>
    """

    render_html(css)


# ============================================================
# SIDEBAR
# ============================================================

def render_sidebar() -> None:

    with st.sidebar:

        render_html("""
            <div style="text-align:center; padding:15px 5px;">
                <div class="ted-logo">TED</div>
                <div style="color:#CBD5E1; font-size:13px;">TALK DISCOVERY</div>
            </div>
        """)

        st.divider()

        st.markdown("### Discover")
        st.caption("Explore ideas worth spreading.")

        st.divider()

        render_html("""
            <div style="text-align:center; color:#94A3B8; font-size:12px; padding:12px 0;">
                Personalized TED Talks<br>
                Recommendation System<br><br>
                Powered by Machine Learning
            </div>
        """)


# ============================================================
# HERO SECTION
# ============================================================

def render_hero(title, description, label="", allow_html=False) -> None:
    """
    title / description: plain text by default (escaped; newlines -> <br>).
    Set allow_html=True if you pass your own <br> or <b> tags.
    label: optional small caps line above the title.
    """
    safe_title = safe_text(title, allow_html)
    safe_description = safe_text(description, allow_html)
    label_html = (
        f'<div class="hero-label">{_html.escape(str(label))}</div>' if label else ""
    )

    render_html(f"""
        <div class="hero">
            {label_html}
            <h1>{safe_title}</h1>
            <p>{safe_description}</p>
        </div>
    """)


# ============================================================
# SECTION HEADING
# ============================================================

def section_heading(title) -> None:

    render_html(f"""
        <div class="section-heading">{_html.escape(str(title))}</div>
    """)


# ============================================================
# STATISTICS CARD
# ============================================================

def stat_card(title, value, caption="", icon="") -> None:

    safe_title = _html.escape(str(title))
    safe_value = _html.escape(str(value))
    safe_caption = _html.escape(str(caption))
    safe_icon = _html.escape(str(icon))

    render_html(f"""
        <div class="stat-card">
            <div class="stat-title">{safe_icon} {safe_title}</div>
            <div class="stat-value">{safe_value}</div>
            <div class="stat-caption">{safe_caption}</div>
        </div>
    """)


# ============================================================
# FEATURE CARD
# ============================================================

def feature_card(title, description, icon="✨", allow_html=False) -> None:
    """
    description: plain text by default. Newlines become <br>, so you can
    write multi-line text safely.
    Pass allow_html=True if the description contains your own <br> / <b>.
    """
    safe_title = _html.escape(str(title))
    safe_description = safe_text(description, allow_html)
    safe_icon = _html.escape(str(icon))

    render_html(f"""
        <div class="feature-card">
            <div class="feature-icon">{safe_icon}</div>
            <div class="feature-title">{safe_title}</div>
            <div class="feature-description">{safe_description}</div>
        </div>
    """)


# ============================================================
# INFO CARD (title + description, no icon) e.g. "SBERT Hybrid Model"
# ============================================================

def info_card(title, description, allow_html=False) -> None:

    safe_title = _html.escape(str(title))
    safe_description = safe_text(description, allow_html)

    render_html(f"""
        <div class="feature-card">
            <div class="feature-title">{safe_title}</div>
            <div class="feature-description">{safe_description}</div>
        </div>
    """)


# ============================================================
# TED TALK CARD
# ============================================================

def talk_card(title, speaker, description, tags="", url="") -> None:

    safe_title = _html.escape(str(title))
    safe_speaker = _html.escape(str(speaker))
    safe_description = safe_text(description)

    if isinstance(tags, (list, tuple)):
        tag_html = "".join(
            f'<span class="talk-tag">{_html.escape(str(tag))}</span>'
            for tag in tags
        )
    else:
        tag_html = (
            f'<span class="talk-tag">{_html.escape(str(tags))}</span>'
            if tags else ""
        )

    safe_url = _html.escape(str(url), quote=True)
    link_html = ""

    if safe_url.startswith(("https://", "http://")):
        link_html = f'<a href="{safe_url}" target="_blank">Watch TED Talk ↗</a>'

    render_html(f"""
        <div class="talk-card">
            <h3>{safe_title}</h3>
            <p><strong>Speaker:</strong> {safe_speaker}</p>
            <p>{safe_description}</p>
            <div>{tag_html}</div>
            <p>{link_html}</p>
        </div>
    """)