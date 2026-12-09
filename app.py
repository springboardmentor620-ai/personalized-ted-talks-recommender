"""
Personalized TED Talks Recommendation System
Production Interactive Discovery Application (Streamlit)
Infosys Springboard AI/ML Internship Program
Developer: Shaheed Shaik
"""

import os
import re
import ast
import html
import json
import hmac
import pickle
import random
import hashlib
import secrets
import urllib.request
import urllib.error
import numpy as np
import pandas as pd
import streamlit as st
from scipy import sparse
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

# ==============================================================================
# 1. PAGE CONFIGURATION (Minimal Clean Tab Identity - Zero Emojis)
# ==============================================================================
st.set_page_config(
    page_title="TED Talks Discovery",
    page_icon="https://www.ted.com/favicon.ico",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# 2. MINIMAL STROKE SVG ICONS (Editorial Iconography)
# ==============================================================================
SVG_ARROW_UP_RIGHT = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/></svg>'
SVG_PLAY = '<svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><polygon points="6 3 20 12 6 21 6 3"/></svg>'


# ==============================================================================
# 3. EDITORIAL DESIGN SYSTEM (Clean Surfaces, Subtle Depth, Zero Clutter)
# ==============================================================================
def inject_design_system():
    """Injects clean editorial typography, subtle elevation, and accessible motion."""
    st.html("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    :root {
        --bg-canvas: #F8FAFC;
        --bg-sidebar: #F1F5F9;
        --bg-surface: #FFFFFF;
        --bg-muted: #F3F4F6;
        --ted-red: #E62B1E;
        --ted-red-hover: #C81E14;
        --ted-red-text: #B91C1C;
        --ted-red-tint: #FEF2F2;
        --ink-primary: #0F172A;
        --ink-secondary: #475569;
        --ink-muted: #64748B;
        --border-hairline: #E2E8F0;
        --border-control: #CBD5E1;
        --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.04);
        --shadow-card: 0 2px 6px rgba(15, 23, 42, 0.04), 0 8px 20px -10px rgba(15, 23, 42, 0.06);
        --shadow-hover: 0 14px 28px -10px rgba(15, 23, 42, 0.14), 0 4px 10px -4px rgba(15, 23, 42, 0.06);
        --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
        --ease-spring: cubic-bezier(0.34, 1.4, 0.64, 1);
        --in-oklab: ;
    }

    @supports (transition-timing-function: linear(0, 1)) {
        :root {
            --ease-spring: linear(0, 0.14 4%, 0.48 10%, 0.89 19%, 1.04 28%, 1.03 38%, 0.99 54%, 1);
        }
    }

    @supports (background: linear-gradient(in oklab, white, black)) {
        :root {
            --in-oklab: in oklab;
        }
    }

    html, body, [class*="css"], .stMarkdown {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        color: var(--ink-primary) !important;
    }

    .stApp {
        background-color: var(--bg-canvas) !important;
    }

    /* Transparent Click-Through Top Header + Minimal Sidebar Toggle */
    header[data-testid="stHeader"] {
        background: transparent !important;
        box-shadow: none !important;
        border: none !important;
        height: auto !important;
        pointer-events: none !important;
        z-index: 9999 !important;
    }
    [data-testid="stToolbar"] {
        background: transparent !important;
        pointer-events: none !important;
    }
    [data-testid="stExpandSidebarButton"] {
        display: inline-flex !important;
        visibility: visible !important;
        pointer-events: auto !important;
        background-color: var(--bg-surface) !important;
        border: 1px solid var(--border-control) !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 4px rgba(17, 24, 39, 0.08) !important;
        margin: 8px 0 0 10px !important;
        padding: 4px !important;
        transition: border-color 0.16s ease, background-color 0.16s ease !important;
    }
    [data-testid="stExpandSidebarButton"]:hover {
        background-color: var(--ted-red-tint) !important;
        border-color: var(--ted-red) !important;
    }
    [data-testid="stExpandSidebarButton"] button,
    [data-testid="stExpandSidebarButton"] svg,
    [data-testid="stExpandSidebarButton"] span {
        pointer-events: auto !important;
        color: var(--ted-red) !important;
        fill: var(--ted-red) !important;
    }
    [data-testid="stSidebarCollapseButton"] {
        display: inline-flex !important;
        visibility: visible !important;
        pointer-events: auto !important;
    }
    [data-testid="stAppDeployButton"],
    [data-testid="stMainMenu"],
    [data-testid="stMainMenuButton"],
    [data-testid="stStatusWidget"],
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }

    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 4rem !important;
        max-width: 1220px !important;
    }

    /* Sidebar Styling (Clean Editorial Rhythm, Zero Nested Boxes) */
    [data-testid="stSidebar"] {
        background-color: var(--bg-surface) !important;
        border-right: 1px solid var(--border-hairline) !important;
        overscroll-behavior: contain !important;
        scrollbar-gutter: stable !important;
    }
    [data-testid="stSidebarUserContent"] {
        display: flex !important;
        flex-direction: column !important;
        min-height: calc(100dvh - 3rem) !important;
        padding-bottom: 1.25rem !important;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    div[role="radiogroup"] label div,
    div[role="radiogroup"] label p,
    div[role="radiogroup"] label span {
        color: var(--ink-primary) !important;
        font-weight: 500 !important;
        font-size: 0.87rem !important;
    }
    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        padding-bottom: 0.9rem;
        margin-bottom: 0.85rem;
        border-bottom: 1px solid var(--border-hairline);
    }
    .sidebar-brand-badge {
        background: var(--ted-red);
        color: #FFFFFF;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 800;
        font-size: 0.98rem;
        padding: 0.18rem 0.55rem;
        border-radius: 6px;
        letter-spacing: -0.04em;
    }
    .sidebar-brand-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.96rem;
        font-weight: 700;
        color: var(--ink-primary);
        line-height: 1.2;
    }
    .sidebar-brand-sub {
        font-size: 0.72rem;
        color: var(--ink-muted);
        margin-top: 1px;
    }
    .sidebar-section-label {
        font-size: 0.71rem;
        font-weight: 700;
        color: var(--ink-muted);
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin: 0.15rem 0 0.45rem 0;
    }
    .mix-track {
        width: 100%;
        height: 5px;
        background: #E2E8F0;
        border-radius: 999px;
        overflow: clip;
        margin: 0.3rem 0 0.35rem 0;
    }
    .mix-fill {
        height: 100%;
        background: linear-gradient(90deg, var(--ted-red) 0%, #F97316 100%);
        border-radius: 999px;
        transition: width 0.25s var(--ease-out);
    }
    .mix-labels {
        display: flex;
        justify-content: space-between;
        font-size: 0.75rem;
        color: var(--ink-muted);
        font-variant-numeric: tabular-nums;
    }
    .mix-labels strong {
        color: var(--ink-primary);
    }
    .sidebar-account-anchor {
        margin-top: auto;
        padding-top: 0.85rem;
        border-top: 1px solid var(--border-hairline);
    }
    .sidebar-user-card {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.55rem;
        background: var(--bg-canvas);
        border: 1px solid var(--border-hairline);
        border-radius: 10px;
        padding: 0.5rem 0.65rem;
        margin-bottom: 0.45rem;
    }
    .sidebar-user-left {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        min-width: 0;
    }
    .sidebar-user-avatar {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.78rem;
        font-weight: 700;
        color: #FFFFFF;
        flex-shrink: 0;
    }
    .sidebar-user-name {
        font-size: 0.82rem;
        font-weight: 700;
        color: var(--ink-primary);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.2;
    }
    .sidebar-user-role {
        font-size: 0.7rem;
        color: var(--ink-muted);
        line-height: 1.2;
    }
    .sidebar-user-pill {
        font-size: 0.66rem;
        font-weight: 700;
        padding: 2px 7px;
        border-radius: 999px;
        letter-spacing: 0.02em;
        flex-shrink: 0;
    }
    .sidebar-footer {
        margin-top: 0.65rem;
        padding-top: 0.7rem;
        border-top: 1px solid var(--border-hairline);
        font-size: 0.76rem;
        color: var(--ink-muted);
        line-height: 1.45;
    }

    /* Crisp High-Contrast Form Inputs */
    input,
    textarea,
    .stTextInput input,
    .stSelectbox input,
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] input {
        color: var(--ink-primary) !important;
        background-color: var(--bg-surface) !important;
        caret-color: var(--ted-red) !important;
        font-weight: 500 !important;
        font-size: 0.92rem !important;
        -webkit-text-fill-color: var(--ink-primary) !important;
        opacity: 1 !important;
    }
    .stTextInput div[data-baseweb="input"] {
        background-color: var(--bg-surface) !important;
        border: 1px solid var(--border-control) !important;
        border-radius: 10px !important;
        padding: 0.1rem 0.5rem !important;
        box-shadow: 0 1px 2px rgba(17, 24, 39, 0.04) !important;
        transition: border-color 0.16s ease, box-shadow 0.16s ease !important;
    }
    .stTextInput div[data-baseweb="input"]:focus-within {
        border-color: var(--ted-red) !important;
        box-shadow: 0 0 0 3px rgba(217, 35, 24, 0.12) !important;
    }
    .stTextInput input::placeholder {
        color: #9CA3AF !important;
        -webkit-text-fill-color: #9CA3AF !important;
    }
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: var(--bg-surface) !important;
        border: 1px solid var(--border-control) !important;
        border-radius: 10px !important;
        color: var(--ink-primary) !important;
        font-size: 0.88rem !important;
    }
    .stSelectbox div[data-baseweb="select"] span {
        color: var(--ink-primary) !important;
        font-weight: 500 !important;
    }

    /* Clean Restrained Buttons */
    .stButton > button {
        border-radius: 9999px !important;
        font-weight: 500 !important;
        font-size: 0.84rem !important;
        min-height: 2.35rem !important;
        padding: 0.25rem 0.9rem !important;
        border: 1px solid var(--border-hairline) !important;
        background-color: var(--bg-surface) !important;
        color: var(--ink-secondary) !important;
        box-shadow: none !important;
        transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease !important;
    }
    .stButton > button:hover {
        border-color: var(--border-control) !important;
        background-color: var(--bg-muted) !important;
        color: var(--ink-primary) !important;
    }
    .stButton > button[kind="primary"] {
        border-radius: 10px !important;
        min-height: 2.55rem !important;
        background-color: var(--ink-primary) !important;
        border-color: var(--ink-primary) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #1F2937 !important;
        border-color: #1F2937 !important;
        color: #FFFFFF !important;
    }

    /* Minimal Clean Navigation Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1.25rem !important;
        border-bottom: 1px solid var(--border-hairline) !important;
        margin-bottom: 1.25rem !important;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 500 !important;
        color: var(--ink-muted) !important;
        font-size: 0.92rem !important;
        padding: 0.6rem 0.2rem !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--ink-primary) !important;
    }
    .stTabs [aria-selected="true"] {
        color: var(--ink-primary) !important;
        font-weight: 700 !important;
        border-bottom-color: var(--ted-red) !important;
    }

    /* Clean Expander */
    div[data-testid="stExpander"] {
        border: 1px solid var(--border-hairline) !important;
        border-radius: 10px !important;
        background: var(--bg-surface) !important;
    }

    /* Editorial Top Brand Header */
    .app-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.85rem;
        background: var(--bg-surface);
        border: 1px solid var(--border-hairline);
        border-radius: 16px;
        padding: 0.9rem 1.2rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow-sm);
    }
    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 0.8rem;
    }
    .ted-wordmark {
        background-color: var(--ted-red);
        color: #FFFFFF;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 800;
        font-size: 1.25rem;
        padding: 0.25rem 0.65rem;
        border-radius: 7px;
        letter-spacing: -0.04em;
        box-shadow: 0 2px 6px rgba(230, 43, 30, 0.25);
    }
    .brand-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: clamp(1.2rem, 1.05rem + 0.75vw, 1.6rem);
        font-weight: 800;
        color: var(--ink-primary);
        margin: 0;
        letter-spacing: -0.025em;
        line-height: 1.2;
        text-wrap: balance;
    }
    .brand-subtitle {
        color: var(--ink-muted);
        font-size: 0.85rem;
        font-weight: 400;
        margin: 0.12rem 0 0 0;
    }
    .header-pills {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .catalog-meta {
        font-size: 0.78rem;
        font-weight: 600;
        color: var(--ink-secondary);
        background: var(--bg-canvas);
        border: 1px solid var(--border-hairline);
        padding: 0.32rem 0.72rem;
        border-radius: 999px;
        font-variant-numeric: tabular-nums;
    }

    /* Spotlight Featured Talk Card (Clean Horizontal Editorial Split) */
    .seed-spotlight {
        position: relative;
        display: grid;
        grid-template-columns: minmax(220px, 320px) 1fr;
        gap: 1.5rem;
        align-items: center;
        background: linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 100%);
        background: linear-gradient(135deg var(--in-oklab), #FFFFFF 0%, #F8FAFC 100%);
        border: 1px solid var(--border-hairline);
        border-left: 4px solid var(--ted-red);
        border-radius: 16px;
        padding: 1.25rem 1.35rem;
        margin: 0.85rem 0 1.25rem 0;
        box-shadow: var(--shadow-card);
        transition: transform 0.24s var(--ease-spring), box-shadow 0.24s var(--ease-out), border-color 0.2s ease;
    }
    .seed-spotlight:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-hover);
    }
    @media (max-width: 820px) {
        .seed-spotlight {
            grid-template-columns: 1fr;
            gap: 1rem;
        }
    }
    .seed-poster {
        position: relative;
        aspect-ratio: 16 / 9;
        width: 100%;
        border-radius: 11px;
        overflow: hidden;
        background: linear-gradient(135deg, #0F172A 0%, #334155 100%);
        display: block;
    }
    .seed-poster::after,
    .card-media::after {
        content: "";
        position: absolute;
        inset: 0;
        background: linear-gradient(to top, rgba(15, 23, 42, 0.55) 0%, rgba(15, 23, 42, 0) 45%);
        pointer-events: none;
    }
    .seed-poster img {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
        transition: transform 0.42s var(--ease-out);
    }
    .seed-poster:hover img {
        transform: scale(1.04);
    }
    .dur-overlay {
        position: absolute;
        z-index: 2;
        inset-block-end: 0.55rem;
        inset-inline-end: 0.55rem;
        background: rgba(15, 23, 42, 0.86);
        backdrop-filter: blur(4px);
        color: #FFFFFF;
        font-size: 0.72rem;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        padding: 0.16rem 0.5rem;
        border-radius: 6px;
    }
    .seed-eyebrow-row {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-bottom: 0.45rem;
    }
    .seed-eyebrow-badge {
        font-size: 0.7rem;
        font-weight: 800;
        color: var(--ted-red-text);
        background: var(--ted-red-tint);
        border: 1px solid #FECACA;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        padding: 0.15rem 0.55rem;
        border-radius: 999px;
    }
    .seed-event-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: var(--ink-muted);
    }
    .seed-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: clamp(1.15rem, 1rem + 0.5vw, 1.48rem);
        font-weight: 800;
        color: var(--ink-primary);
        margin: 0 0 0.35rem 0;
        line-height: 1.24;
        text-wrap: balance;
    }
    .seed-byline {
        font-size: 0.85rem;
        color: var(--ink-secondary);
        font-weight: 500;
        margin-bottom: 0.6rem;
        font-variant-numeric: tabular-nums;
    }
    .seed-byline strong {
        color: var(--ink-primary);
        font-weight: 700;
    }
    .seed-desc {
        color: var(--ink-secondary);
        font-size: 0.88rem;
        line-height: 1.55;
        max-width: 72ch;
        text-wrap: pretty;
        margin: 0 0 0.9rem 0;
    }
    .hero-actions {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.65rem;
    }
    .hero-watch-btn {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background-color: var(--ted-red);
        color: #FFFFFF !important;
        font-weight: 600;
        font-size: 0.85rem;
        padding: 0.54rem 1.2rem;
        border-radius: 9999px;
        text-decoration: none !important;
        box-shadow: 0 2px 8px rgba(230, 43, 30, 0.25);
        transition: background-color 0.18s ease, transform 0.22s var(--ease-spring), box-shadow 0.2s ease;
    }
    .hero-watch-btn:hover {
        background-color: var(--ted-red-hover);
        color: #FFFFFF !important;
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(230, 43, 30, 0.3);
    }
    .hero-topic-chips {
        display: flex;
        flex-wrap: wrap;
        flex-wrap: balance;
        gap: 0.35rem;
    }
    .topic-chip {
        font-size: 0.73rem;
        font-weight: 600;
        color: var(--ink-secondary);
        background: var(--bg-surface);
        border: 1px solid var(--border-hairline);
        padding: 0.16rem 0.55rem;
        border-radius: 999px;
    }

    /* Unified Streamlit Card Container with Three-Dot Popover Menu */
    [class*="st-key-card_box_"] {
        background: var(--bg-surface) !important;
        border: 1px solid var(--border-hairline) !important;
        border-radius: 14px !important;
        overflow: clip !important;
        box-shadow: var(--shadow-sm) !important;
        gap: 0 !important;
        padding: 0 !important;
        margin-bottom: 1.15rem !important;
        transition: transform 0.25s var(--ease-spring), box-shadow 0.24s var(--ease-out), border-color 0.2s ease !important;
    }
    [class*="st-key-card_box_"]:hover {
        transform: translateY(-4px) !important;
        border-color: var(--border-control) !important;
        box-shadow: var(--shadow-hover) !important;
    }
    [class*="st-key-card_box_"] .talk-card {
        border: none !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        background: transparent !important;
        transform: none !important;
    }
    [class*="st-key-card_box_"]:hover .card-media img {
        transform: scale(1.05);
    }
    [class*="st-key-card_box_"]:hover .card-title {
        color: var(--ted-red-text);
    }
    [class*="st-key-card_box_"] [data-testid="stHorizontalBlock"] {
        padding: 0.42rem 0.85rem 0.58rem 0.95rem !important;
        border-top: 1px solid #F1F5F9 !important;
        align-items: center !important;
        gap: 0.25rem !important;
    }
    [class*="st-key-card_box_"] [data-testid="stPopover"] {
        display: flex !important;
        justify-content: flex-end !important;
    }
    [class*="st-key-card_box_"] button[data-testid="stPopoverButton"] {
        border: 1px solid transparent !important;
        background: transparent !important;
        color: var(--ink-muted) !important;
        border-radius: 999px !important;
        min-height: 1.85rem !important;
        padding: 0.1rem 0.52rem !important;
        font-weight: 800 !important;
        font-size: 1.08rem !important;
        line-height: 1 !important;
        box-shadow: none !important;
    }
    [class*="st-key-card_box_"] button[data-testid="stPopoverButton"]:hover {
        background: var(--bg-muted) !important;
        color: var(--ink-primary) !important;
        border-color: var(--border-hairline) !important;
    }
    [class*="st-key-card_box_"] [data-testid="stPopover"] svg,
    [class*="st-key-card_box_"] [data-testid="stPopover"] [data-testid="stIconMaterial"] {
        display: none !important;
    }
    .card-footer-inline {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.55rem;
        font-size: 0.76rem;
        min-width: 0;
    }
    .talk-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
        gap: 1.35rem;
        margin: 0.5rem 0 1.5rem 0;
    }
    .talk-card {
        background: var(--bg-surface);
        border: 1px solid var(--border-hairline);
        border-radius: 14px;
        overflow: clip;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: var(--shadow-sm);
        transition: transform 0.25s var(--ease-spring), box-shadow 0.24s var(--ease-out), border-color 0.2s ease;
    }
    .talk-card:hover {
        transform: translateY(-4px);
        border-color: var(--border-control);
        box-shadow: var(--shadow-hover);
    }
    .card-media {
        position: relative;
        aspect-ratio: 16 / 9;
        width: 100%;
        overflow: hidden;
        flex: 0 0 auto;
        background: linear-gradient(135deg, #0F172A 0%, #334155 100%);
        display: block;
    }
    .card-media img {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
        transition: transform 0.42s var(--ease-out);
    }
    .talk-card:hover .card-media img {
        transform: scale(1.05);
    }
    .card-fallback-label {
        position: absolute;
        inset: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        color: rgba(255, 255, 255, 0.88);
        font-weight: 700;
        font-size: 0.85rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    .card-body {
        padding: 0.95rem 1.05rem 0.9rem 1.05rem;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 11.4rem;
        gap: 0.5rem;
    }
    .card-eyebrow {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        font-size: 0.72rem;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
    }
    .match-text {
        color: var(--ted-red-text);
        background: var(--ted-red-tint);
        padding: 0.14rem 0.5rem;
        border-radius: 999px;
        font-weight: 700;
    }
    .vibe-text {
        color: var(--ink-secondary);
        background: var(--bg-canvas);
        border: 1px solid var(--border-hairline);
        padding: 0.12rem 0.5rem;
        border-radius: 999px;
        font-weight: 600;
    }
    .card-title-link {
        text-decoration: none !important;
        color: var(--ink-primary) !important;
    }
    .card-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1rem;
        font-weight: 700;
        color: var(--ink-primary);
        line-height: 1.35;
        margin: 0.25rem 0 0.25rem 0;
        min-height: 2.7rem;
        text-wrap: balance;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        line-clamp: 2;
        overflow: clip;
        transition: color 0.15s ease;
    }
    .talk-card:hover .card-title {
        color: var(--ted-red-text);
    }
    .card-byline {
        display: flex;
        align-items: center;
        justify-content: space-between;
        font-size: 0.8rem;
        color: var(--ink-muted);
        font-weight: 500;
        font-variant-numeric: tabular-nums;
    }
    .card-summary {
        color: var(--ink-secondary);
        font-size: 0.83rem;
        line-height: 1.5;
        min-height: 2.48rem;
        margin: 0;
        text-wrap: pretty;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        line-clamp: 2;
        overflow: clip;
    }
    .card-footer {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.75rem;
        padding-top: 0.65rem;
        border-top: 1px solid #F3F4F6;
        font-size: 0.76rem;
    }
    .card-reason {
        color: var(--ink-muted);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .card-watch-link {
        display: inline-flex;
        align-items: center;
        gap: 0.25rem;
        color: var(--ted-red-text) !important;
        font-weight: 600;
        text-decoration: none !important;
        white-space: nowrap;
        flex-shrink: 0;
    }
    .card-watch-link:hover {
        text-decoration: underline !important;
    }

    .card-watch-link svg {
        transition: transform 0.2s var(--ease-spring);
    }
    .card-watch-link:hover svg {
        transform: translate(2px, -2px);
    }

    @keyframes fadeSlideIn {
        from { opacity: 0; transform: translateY(12px) scale(0.985); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @media (prefers-reduced-motion: no-preference) {
        .app-header,
        .seed-spotlight {
            animation: fadeSlideIn 0.36s var(--ease-out) both;
        }
        .talk-card {
            --stagger-step: 42ms;
            animation: fadeSlideIn 0.42s var(--ease-out) both;
        }
        @supports (animation-delay: calc(sibling-index() * 0.1s)) {
            .talk-card {
                animation-delay: calc((sibling-index() - 1) * var(--stagger-step));
            }
        }
        @supports not (animation-delay: calc(sibling-index() * 0.1s)) {
            .talk-card {
                animation-delay: calc(var(--card-idx, 0) * var(--stagger-step));
            }
        }
    }

    .section-heading {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.12rem;
        font-weight: 700;
        color: var(--ink-primary);
        letter-spacing: -0.015em;
        margin: 0.25rem 0 0.5rem 0;
    }

    /* Bottom-Right Floating AI Assistant Launcher & Stateful Drawer */
    .st-key-ai_floating_btn_box {
        position: fixed !important;
        inset-block-end: 2.5rem !important;
        inset-inline-end: 1.5rem !important;
        width: auto !important;
        z-index: 9998 !important;
    }
    .st-key-ai_floating_btn_box button {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        border-radius: 9999px !important;
        padding: 0.58rem 1.25rem !important;
        min-height: 2.65rem !important;
        font-weight: 700 !important;
        font-size: 0.86rem !important;
        box-shadow: 0 12px 26px -6px rgba(15, 23, 42, 0.36), 0 0 0 1px rgba(230, 43, 30, 0.28) !important;
        transition: transform 0.22s var(--ease-spring), box-shadow 0.2s ease, background-color 0.2s ease !important;
    }
    .st-key-ai_floating_btn_box button:hover {
        background: var(--ted-red) !important;
        color: #FFFFFF !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 14px 30px -6px rgba(230, 43, 30, 0.44) !important;
    }
    .st-key-ai_floating_btn_box button:active {
        scale: 0.97 !important;
    }
    .st-key-ai_floating_panel {
        position: fixed !important;
        inset-block-end: 1.4rem !important;
        inset-inline-end: 1.4rem !important;
        width: min(410px, calc(100vw - 2rem)) !important;
        max-height: 76dvh !important;
        overflow-y: auto !important;
        overscroll-behavior: contain !important;
        background: var(--bg-surface) !important;
        border: 1px solid var(--border-control) !important;
        border-radius: 16px !important;
        padding: 0.9rem 1rem !important;
        box-shadow: 0 22px 48px -10px rgba(15, 23, 42, 0.28) !important;
        z-index: 9999 !important;
    }
    @media (prefers-reduced-motion: no-preference) {
        .st-key-ai_floating_panel {
            animation: fadeSlideIn 0.22s var(--ease-out) both;
        }
    }
</style>
""")


inject_design_system()


# ==============================================================================
# 4. CACHED IN-MEMORY DATA, THUMBNAILS, VIBES & MODEL INGESTION
# ==============================================================================
@st.cache_resource(show_spinner=False)
def load_recommender_system():
    """Loads talk metadata, TED thumbnails, reaction vibes, TF-IDF and SVD matrices."""
    cloud_path = "data/processed/app_catalog.csv"
    full_path = "data/processed/ted_talks_cleaned.csv"
    data_path = cloud_path if os.path.exists(cloud_path) else full_path
    model_dir = "models"

    if not os.path.exists(data_path):
        st.error("Catalog dataset not found in data/processed/. Please verify deployment files.")
        st.stop()

    df = pd.read_csv(data_path)
    df["url"] = df["url"].astype(str).str.strip()

    if "thumbnail_url" not in df.columns and "related_talks" in df.columns:
        hero_map = {}
        for raw_rel in df["related_talks"]:
            try:
                for r in ast.literal_eval(str(raw_rel)):
                    t_key = str(r.get("title", "")).strip().lower()
                    h_url = str(r.get("hero", "")).strip()
                    if t_key and h_url:
                        hero_map[t_key] = h_url
            except Exception:
                pass
        df["thumbnail_url"] = df["title"].apply(lambda t: hero_map.get(str(t).strip().lower(), ""))
    elif "thumbnail_url" in df.columns:
        df["thumbnail_url"] = df["thumbnail_url"].fillna("")
    else:
        df["thumbnail_url"] = ""

    tags_list = []
    for raw_t in df["tags"]:
        try:
            tags_list.append(set(ast.literal_eval(raw_t)))
        except Exception:
            tags_list.append(set())
    df["parsed_tags"] = tags_list

    positive_vibes = {
        "Inspiring", "Funny", "Fascinating", "Persuasive",
        "Courageous", "Informative", "Ingenious", "Jaw-dropping", "Beautiful"
    }
    top_vibes_list = []
    primary_vibe_list = []
    for raw_r in df["ratings"]:
        try:
            items = ast.literal_eval(str(raw_r))
            filtered = [x for x in items if x.get("name") in positive_vibes and x.get("count", 0) > 0]
            filtered.sort(key=lambda x: x["count"], reverse=True)
            names = [x["name"] for x in filtered[:3]]
            top_vibes_list.append(names)
            primary_vibe_list.append(names[0] if names else "Inspiring")
        except Exception:
            top_vibes_list.append(["Inspiring"])
            primary_vibe_list.append("Inspiring")

    df["top_vibes"] = top_vibes_list
    df["primary_vibe"] = primary_vibe_list
    df["pop_score"] = np.log1p(df["views"].astype(float)) / 20.0

    # Portable sparse matrix loading (.npz works across all Python/NumPy versions)
    tfidf_matrix = sparse.load_npz(os.path.join(model_dir, "tfidf_matrix.npz"))
    user_item_matrix = sparse.load_npz(os.path.join(model_dir, "user_item_matrix.npz"))

    sim_content = cosine_similarity(tfidf_matrix, tfidf_matrix)

    svd = TruncatedSVD(n_components=20, random_state=42)
    svd.fit(user_item_matrix)
    item_factors = svd.components_.T
    sim_collab = cosine_similarity(item_factors, item_factors)

    # Cross-version safe semantic query vectorizer (with graceful fallback if .pkl differs)
    search_vectorizer = None
    search_matrix = tfidf_matrix
    vec_path = os.path.join(model_dir, "tfidf_vectorizer.pkl")
    if os.path.exists(vec_path):
        try:
            with open(vec_path, "rb") as vf:
                search_vectorizer = pickle.load(vf)
        except Exception:
            search_vectorizer = None

    if search_vectorizer is None:
        search_corpus = (
            df["title"].fillna("") + " " +
            df["main_speaker"].fillna("") + " " +
            df["tags"].fillna("") + " " +
            df["description"].fillna("")
        )
        search_vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=5000,
            sublinear_tf=True
        )
        search_matrix = search_vectorizer.fit_transform(search_corpus)

    records = df.to_dict("records")
    title_to_idx = {str(rec["title"]).lower().strip(): idx for idx, rec in enumerate(records)}
    popular_tags = sorted({tag for tag_set in tags_list for tag in tag_set})
    all_vibes = sorted(list(positive_vibes))
    all_titles_sorted = sorted(df["title"].astype(str).tolist())

    return df, records, search_vectorizer, search_matrix, sim_content, sim_collab, title_to_idx, popular_tags, all_vibes, all_titles_sorted


with st.spinner("Loading talks catalog..."):
    df, records, search_vectorizer, search_matrix, sim_content, sim_collab, title_to_idx, popular_tags, all_vibes, all_titles_sorted = load_recommender_system()


# ==============================================================================
# 5. CORE INFERENCE & RENDERING HELPERS
# ==============================================================================
def format_views(views: int) -> str:
    """Formats view counts cleanly."""
    if views >= 1_000_000:
        return f"{views / 1e6:.1f}M"
    if views >= 1_000:
        return f"{views / 1e3:.0f}K"
    return f"{views:,}"


def format_duration_clock(seconds_or_min, is_seconds: bool = False) -> str:
    """Formats duration as MM:SS."""
    try:
        total_sec = int(float(seconds_or_min) if is_seconds else float(seconds_or_min) * 60)
        mins, secs = divmod(max(0, total_sec), 60)
        return f"{mins}:{secs:02d}"
    except Exception:
        return "12:00"


def parse_tags_list(raw_tags) -> list:
    """Safely parses tag lists."""
    if isinstance(raw_tags, list):
        return raw_tags
    if isinstance(raw_tags, set):
        return sorted(list(raw_tags))
    try:
        return list(ast.literal_eval(str(raw_tags)))
    except Exception:
        return []


def find_matching_talks(query: str, limit: int = 24) -> list:
    """Searches across Titles, Speakers, Events, Tags, plus semantic TF-IDF fallback."""
    if not query or not str(query).strip():
        return []
    q = str(query).strip().lower()

    title_hits = df[df["title"].str.lower().str.contains(q, na=False, regex=False)]
    speaker_hits = df[df["main_speaker"].str.lower().str.contains(q, na=False, regex=False)]
    tag_hits = df[df["tags"].str.lower().str.contains(q, na=False, regex=False)]
    event_hits = df[df["event"].str.lower().str.contains(q, na=False, regex=False)]

    combined = pd.concat([title_hits, speaker_hits, tag_hits, event_hits]).drop_duplicates(subset=["title"])
    results = list(combined["title"].head(limit))

    if len(results) < limit:
        try:
            q_vec = search_vectorizer.transform([q])
            sims = cosine_similarity(q_vec, search_matrix).flatten()
            semantic_order = np.argsort(sims)[::-1]
            seen = set(results)
            for idx in semantic_order:
                if sims[idx] <= 0.03:
                    break
                title = records[idx]["title"]
                if title not in seen:
                    results.append(title)
                    seen.add(title)
                if len(results) >= limit:
                    break
        except Exception:
            pass

    return results


def merge_search_and_recommendations(
    search_matches: list,
    query_talk,
    recs: list,
    top_n: int,
    duration_filter: str,
    vibe_filter: str,
    sort_by: str
) -> list:
    """Combines direct search matches with top recommended talks cleanly."""
    if not search_matches:
        return recs

    seed_title = str(query_talk["title"]) if query_talk is not None else ""
    seen = {seed_title}
    merged = []

    for m_title in search_matches:
        if m_title in seen:
            continue
        m_idx = title_to_idx.get(str(m_title).lower().strip())
        if m_idx is None:
            continue
        rec = records[m_idx]
        if not passes_filters(rec, duration_filter, vibe_filter):
            continue
        row_dict = dict(rec)
        row_dict["match_score"] = 95.0 - min(len(merged) * 1.5, 15.0)
        row_dict["shared_tags"] = []
        row_dict["reason_text"] = "Matches your search"
        merged.append(row_dict)
        seen.add(m_title)
        if len(merged) >= max(3, top_n // 2):
            break

    for r in recs:
        if r["title"] not in seen:
            merged.append(r)
            seen.add(r["title"])
        if len(merged) >= top_n:
            break

    return sort_recommendations(merged[:top_n], sort_by)


def sort_recommendations(recs: list, sort_by: str) -> list:
    """Orders recommendations cleanly."""
    if sort_by == "Most Viewed":
        return sorted(recs, key=lambda r: r.get("views", 0), reverse=True)
    if sort_by == "Shortest First":
        return sorted(recs, key=lambda r: r.get("duration_minutes", 999))
    return recs


def passes_filters(rec: dict, duration_filter: str, vibe_filter: str) -> bool:
    """Checks duration and mood/vibe filters uniformly."""
    dur = float(rec["duration_minutes"])
    if duration_filter == "Quick (< 10 min)" and dur >= 10:
        return False
    if duration_filter == "Standard (10–18 min)" and not (10 <= dur <= 18):
        return False
    if duration_filter == "Deep Dive (> 18 min)" and dur <= 18:
        return False

    if vibe_filter != "All Moods":
        if vibe_filter not in rec.get("top_vibes", []):
            return False
    return True


def get_hybrid_recommendations(
    query_title: str,
    strategy: str = "Hybrid Blend (Recommended)",
    alpha: float = 0.70,
    top_n: int = 6,
    duration_filter: str = "All Durations",
    vibe_filter: str = "All Moods",
    sort_by: str = "Best Match"
):
    """Generates normalized ranked recommendations with concise plain-text reasons."""
    q = query_title.lower().strip()
    if q not in title_to_idx:
        matches = [t for t in title_to_idx.keys() if q in t]
        if not matches:
            return None, []
        q = matches[0]

    idx = title_to_idx[q]
    query_talk = records[idx]
    query_tags = query_talk["parsed_tags"]

    s_c = sim_content[idx].copy()
    s_c[idx] = -1e9
    c_min, c_max = s_c[s_c > -1e8].min(), s_c.max()
    s_c_norm = (s_c - c_min) / (c_max - c_min + 1e-9)
    s_c_norm[idx] = -1e9

    s_cf = sim_collab[idx].copy()
    s_cf[idx] = -1e9
    cf_min, cf_max = s_cf[s_cf > -1e8].min(), s_cf.max()
    s_cf_norm = (s_cf - cf_min) / (cf_max - cf_min + 1e-9)
    s_cf_norm[idx] = -1e9

    if strategy in ("Topic & Script Match", "Content-Based (TF-IDF)"):
        final_scores = s_c_norm
    elif strategy in ("Audience Favorites", "Collaborative Filtering (SVD)"):
        final_scores = s_cf_norm
    else:
        final_scores = alpha * s_c_norm + (1.0 - alpha) * s_cf_norm

    ranked_indices = np.argsort(final_scores)[::-1]

    results = []
    for candidate_idx in ranked_indices:
        if candidate_idx == idx:
            continue
        rec = records[candidate_idx]
        if not passes_filters(rec, duration_filter, vibe_filter):
            continue

        shared_tags = sorted(list(query_tags.intersection(rec["parsed_tags"])))
        row_dict = dict(rec)
        row_dict["match_score"] = float(np.clip(final_scores[candidate_idx], 0.0, 1.0)) * 100.0
        row_dict["shared_tags"] = shared_tags
        if shared_tags:
            row_dict["reason_text"] = f"Related: {', '.join(t.title() for t in shared_tags[:2])}"
        else:
            row_dict["reason_text"] = "Similar audience viewing patterns"
        results.append(row_dict)

        if len(results) >= top_n:
            break

    return query_talk, sort_recommendations(results, sort_by)


def get_recommendations_by_tags(
    selected_tags: list,
    top_n: int = 6,
    duration_filter: str = "All Durations",
    vibe_filter: str = "All Moods",
    sort_by: str = "Best Match"
) -> list:
    """Scores talks by topic tag overlap blended with popularity."""
    if not selected_tags:
        return []
    target_set = set(selected_tags)
    scored = []

    for idx, rec in enumerate(records):
        if not passes_filters(rec, duration_filter, vibe_filter):
            continue
        rec_tags = rec["parsed_tags"]
        overlap = len(target_set.intersection(rec_tags))
        if overlap == 0:
            continue
        jaccard = overlap / float(len(target_set.union(rec_tags)))
        score = jaccard * 0.72 + rec["pop_score"] * 0.28
        scored.append((idx, score, overlap))

    scored.sort(key=lambda x: x[1], reverse=True)
    results = []
    for idx, score, overlap in scored[:top_n]:
        row_dict = dict(records[idx])
        shared = sorted(list(target_set.intersection(row_dict["parsed_tags"])))
        row_dict["match_score"] = min(99.0, score * 115.0)
        row_dict["shared_tags"] = shared
        row_dict["reason_text"] = f"Matches {overlap} topic{'s' if overlap > 1 else ''}"
        results.append(row_dict)

    return sort_recommendations(results, sort_by)


def render_featured_hero(query_talk: dict):
    """Renders the featured talk in a clean, minimal horizontal editorial layout."""
    title_safe = html.escape(str(query_talk["title"]))
    speaker_safe = html.escape(str(query_talk["main_speaker"]))
    occupation = str(query_talk.get("speaker_occupation", "") or "").strip()
    occ_safe = f" · {html.escape(occupation)}" if occupation and occupation.lower() != "nan" else ""
    event_safe = html.escape(str(query_talk.get("event", "TED")))
    desc_safe = html.escape(str(query_talk["description"]))
    views_str = format_views(int(query_talk["views"]))
    dur_clock = format_duration_clock(query_talk.get("duration", 0), is_seconds=True)
    langs = int(query_talk.get("languages", 1) or 1)
    url_safe = html.escape(str(query_talk["url"]))
    thumb_url = str(query_talk.get("thumbnail_url", "") or "").strip()

    tags_raw = parse_tags_list(query_talk["tags"])
    chips_html = "".join(
        f'<span class="topic-chip">{html.escape(str(t).title())}</span>'
        for t in tags_raw[:4]
    )

    if thumb_url:
        poster_media = f'<img src="{html.escape(thumb_url)}" alt="{title_safe}">'
    else:
        poster_media = '<span style="color:#FFFFFF;font-weight:700;font-size:0.95rem;letter-spacing:0.06em;">TED TALK</span>'

    hero_html = (
        f'<article class="seed-spotlight">'
        f'<a class="seed-poster" href="{url_safe}" target="_blank" rel="noopener noreferrer">'
        f'{poster_media}'
        f'<span class="dur-overlay">{dur_clock}</span>'
        f'</a>'
        f'<div>'
        f'<div class="seed-eyebrow-row">'
        f'<span class="seed-eyebrow-badge">Featured Talk</span>'
        f'<span class="seed-event-label">{event_safe}</span>'
        f'</div>'
        f'<h2 class="seed-title">{title_safe}</h2>'
        f'<div class="seed-byline">'
        f'<strong>{speaker_safe}</strong>{occ_safe} &nbsp;·&nbsp; {views_str} views &nbsp;·&nbsp; {langs} languages'
        f'</div>'
        f'<p class="seed-desc">{desc_safe}</p>'
        f'<div class="hero-actions">'
        f'<a class="hero-watch-btn" href="{url_safe}" target="_blank" rel="noopener noreferrer">'
        f'{SVG_PLAY} Watch on TED.com</a>'
        f'<div class="hero-topic-chips">{chips_html}</div>'
        f'</div>'
        f'</div>'
        f'</article>'
    )
    st.html(hero_html)


def render_talk_cards_grid(
    recs: list,
    score_label: str = "Match",
    empty_msg: str = "No talks match the active filters.",
    grid_key: str = "grid",
    active_folder: str = None,
):
    """Renders 3-column TED talk cards with an inline three-dot Watch Later menu."""
    if not recs:
        st.info(empty_msg)
        return

    wl_list = st.session_state.watchlist_folders.setdefault("Watch Later", [])

    for row_start in range(0, len(recs), 3):
        cols = st.columns(3, gap="medium")
        for c_i in range(3):
            idx = row_start + c_i
            if idx >= len(recs):
                continue
            item = recs[idx]
            raw_title = str(item["title"])
            title_safe = html.escape(raw_title)
            speaker_safe = html.escape(str(item["main_speaker"]))
            desc_safe = html.escape(str(item["description"]))
            views_str = format_views(int(item["views"]))
            dur_clock = format_duration_clock(item.get("duration", 0), is_seconds=True)
            url_safe = html.escape(str(item["url"]))
            thumb_url = str(item.get("thumbnail_url", "") or "").strip()
            vibe_safe = html.escape(str(item.get("primary_vibe", "Inspiring")))

            tags_raw = parse_tags_list(item["tags"])
            score_text = f'{item["match_score"]:.0f}% {html.escape(score_label)}' if "match_score" in item else "Saved"
            reason_safe = html.escape(str(item.get("reason_text", "Recommended talk")))

            if thumb_url:
                media_inner = f'<img src="{html.escape(thumb_url)}" alt="{title_safe}" loading="lazy">'
            else:
                fallback_tag = html.escape(str(tags_raw[0])) if tags_raw else "TED Talk"
                media_inner = f'<span class="card-fallback-label">{fallback_tag}</span>'

            with cols[c_i]:
                with st.container(key=f"card_box_{grid_key}_{idx}"):
                    card_html = (
                        f'<article class="talk-card" data-grid="{html.escape(grid_key)}" style="--card-idx: {idx};">'
                        f'<a class="card-media" href="{url_safe}" target="_blank" rel="noopener noreferrer">'
                        f'{media_inner}'
                        f'<span class="dur-overlay">{dur_clock}</span>'
                        f'</a>'
                        f'<div class="card-body">'
                        f'<div>'
                        f'<div class="card-eyebrow">'
                        f'<span class="match-text">{score_text}</span>'
                        f'<span class="vibe-text">{vibe_safe}</span>'
                        f'</div>'
                        f'<a class="card-title-link" href="{url_safe}" target="_blank" rel="noopener noreferrer">'
                        f'<h3 class="card-title">{title_safe}</h3>'
                        f'</a>'
                        f'<div class="card-byline">'
                        f'<span>{speaker_safe}</span>'
                        f'<span>{views_str} views</span>'
                        f'</div>'
                        f'</div>'
                        f'<p class="card-summary">{desc_safe}</p>'
                        f'</div>'
                        f'</article>'
                    )
                    st.html(card_html)

                    col_ft_info, col_ft_dots = st.columns([3.8, 0.9], vertical_alignment="center")
                    with col_ft_info:
                        st.html(
                            f'<div class="card-footer-inline" data-grid="{html.escape(grid_key)}">'
                            f'<span class="card-reason" title="{reason_safe}">{reason_safe}</span>'
                            f'<a class="card-watch-link" href="{url_safe}" target="_blank" rel="noopener noreferrer">'
                            f'Watch {SVG_ARROW_UP_RIGHT}</a>'
                            f'</div>'
                        )
                    with col_ft_dots:
                        with st.popover("⋮", key=f"dots_{grid_key}_{idx}", help="Add to Watch Later or explore"):
                            st.markdown(f"**{raw_title}**")
                            in_wl = raw_title in wl_list
                            wl_btn_label = "Saved in Watch Later (Remove)" if in_wl else "+ Add to Watch Later"
                            if st.button(
                                wl_btn_label,
                                key=f"dots_wl_{grid_key}_{idx}",
                                type="secondary" if in_wl else "primary",
                                width="stretch",
                            ):
                                if in_wl:
                                    wl_list.remove(raw_title)
                                else:
                                    wl_list.append(raw_title)
                                _persist_active_user_watchlists()
                                st.rerun()

                            if active_folder and active_folder != "Watch Later":
                                cur_folder_list = st.session_state.watchlist_folders.get(active_folder, [])
                                if raw_title in cur_folder_list and st.button(
                                    f"Remove from {active_folder}",
                                    key=f"dots_rem_{grid_key}_{idx}",
                                    width="stretch",
                                ):
                                    cur_folder_list.remove(raw_title)
                                    _persist_active_user_watchlists()
                                    st.rerun()

                            if st.button("Set as Featured Talk", key=f"dots_exp_{grid_key}_{idx}", width="stretch"):
                                _select_talk_cb(raw_title)
                                st.rerun()


# ==============================================================================
# 6. CURATED CATEGORIES, WATCHLIST FOLDERS & SESSION CALLBACKS
# ==============================================================================
CURATED_CATEGORIES = {
    "Technology & Future": ["technology", "computers", "future", "innovation"],
    "Science & Brain": ["science", "brain", "biology", "psychology"],
    "Design & Creativity": ["design", "creativity", "art", "invention"],
    "Business & Leadership": ["business", "economics", "collaboration", "communication"],
    "Health & Medicine": ["health", "medicine", "health care", "life"],
    "Education & Society": ["education", "children", "society", "community"],
    "Climate & Global Issues": ["global issues", "environment", "nature", "cities"],
    "Culture & Storytelling": ["culture", "storytelling", "music", "history"],
}

DEFAULT_FOLDERS = ["Watch Later", "Favorites", "Career & Learning"]


def get_watchlist_recommendations(folders_dict: dict, top_n: int = 6, duration_filter: str = "All Durations", vibe_filter: str = "All Moods") -> list:
    """Blends hybrid similarity scores across all talks saved in user watchlist folders."""
    saved_titles = [t for lst in folders_dict.values() for t in lst]
    seed_indices = [title_to_idx[t.lower().strip()] for t in saved_titles if t.lower().strip() in title_to_idx]
    if not seed_indices:
        return []

    seen_set = set(seed_indices)
    agg_scores = np.zeros(len(records), dtype=float)
    for idx in seed_indices:
        agg_scores += 0.70 * sim_content[idx] + 0.30 * sim_collab[idx]
    agg_scores /= float(len(seed_indices))

    ranked = np.argsort(agg_scores)[::-1]
    results = []
    for c_idx in ranked:
        if c_idx in seen_set:
            continue
        rec = records[c_idx]
        if not passes_filters(rec, duration_filter, vibe_filter):
            continue
        item = dict(rec)
        item["match_score"] = float(np.clip(agg_scores[c_idx] * 1.4, 0.0, 0.99)) * 100.0
        item["reason_text"] = "Inspired by your Watchlist Folders"
        results.append(item)
        if len(results) >= top_n:
            break
    return results


def get_trending_picks(top_n: int = 6, duration_filter: str = "All Durations", vibe_filter: str = "All Moods", exclude_titles: set = None) -> list:
    """Returns top-viewed talks matching active duration and mood filters."""
    excl = exclude_titles or set()
    filtered = [
        rec for rec in records
        if rec["title"] not in excl and passes_filters(rec, duration_filter, vibe_filter)
    ]
    filtered.sort(key=lambda r: r.get("views", 0), reverse=True)
    results = []
    for rec in filtered[:top_n]:
        item = dict(rec)
        item["match_score"] = min(98.0, float(rec.get("pop_score", 0.85)) * 105.0)
        item["reason_text"] = f"Popular in {rec.get('primary_vibe', 'TED')}"
        results.append(item)
    return results


# ==============================================================================
# 6B. USER SESSION & LIGHTWEIGHT AUTHENTICATION HELPERS
# ==============================================================================
USER_STORE_PATH = os.environ.get("TED_USER_STORE_PATH", "data/processed/user_accounts.json")


def _default_watchlists() -> dict:
    """Returns a fresh copy of default Watchlist Folders."""
    return {name: [] for name in DEFAULT_FOLDERS}


def _hash_password(password: str, salt: str = None) -> tuple:
    """Hashes a plaintext password with salted PBKDF2-HMAC-SHA256."""
    use_salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        use_salt.encode("utf-8"),
        100_000,
    ).hex()
    return use_salt, digest


def _load_user_store() -> dict:
    """Loads persisted local user profiles safely if available."""
    if os.path.exists(USER_STORE_PATH):
        try:
            with open(USER_STORE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except (OSError, ValueError, TypeError):
            pass
    return {}


def _save_user_store(store: dict) -> None:
    """Persists user profiles locally while tolerating read-only environments."""
    try:
        os.makedirs(os.path.dirname(USER_STORE_PATH), exist_ok=True)
        with open(USER_STORE_PATH, "w", encoding="utf-8") as f:
            json.dump(store, f, indent=2)
    except OSError:
        pass


def _persist_active_user_watchlists() -> None:
    """Snapshots active watchlist folders to Guest state or signed-in profile."""
    user = st.session_state.get("current_user", {"username": "guest", "is_guest": True})
    folders_copy = {k: list(v) for k, v in st.session_state.watchlist_folders.items()}
    if user.get("is_guest", True):
        st.session_state.guest_watchlists = folders_copy
        return
    uname = user.get("username", "")
    accounts = st.session_state.user_accounts
    if uname in accounts:
        accounts[uname]["watchlists"] = folders_copy
        _save_user_store(accounts)


def _switch_active_user(username: str, display_name: str, is_guest: bool) -> None:
    """Switches active user session and swaps saved Watchlist Folders cleanly."""
    _persist_active_user_watchlists()
    st.session_state.current_user = {
        "username": username,
        "display_name": display_name,
        "is_guest": is_guest,
    }
    if is_guest:
        restored = st.session_state.get("guest_watchlists") or _default_watchlists()
    else:
        acct = st.session_state.user_accounts.get(username, {})
        restored = acct.get("watchlists") or _default_watchlists()
    st.session_state.watchlist_folders = {k: list(v) for k, v in restored.items()}
    folder_names = list(st.session_state.watchlist_folders.keys()) or list(DEFAULT_FOLDERS)
    st.session_state.save_target_folder_select = folder_names[0]
    st.session_state.wl_folder_select = folder_names[0]


def _register_user(display_name: str, username: str, password: str) -> tuple:
    """Validates and registers a new user account, carrying guest saves forward."""
    clean_name = re.sub(r"\s+", " ", (display_name or "").strip())
    clean_user = (username or "").strip().lower()
    if len(clean_name) < 2:
        return False, "Enter a display name (at least 2 characters)."
    if not re.fullmatch(r"[a-z0-9_]{3,24}", clean_user) or clean_user == "guest":
        return False, "Username must be 3–24 letters, numbers, or underscores."
    if len(password or "") < 4:
        return False, "Password must be at least 4 characters."
    if clean_user in st.session_state.user_accounts:
        return False, "That username is already registered. Please sign in."

    salt, digest = _hash_password(password)
    initial_folders = {k: list(v) for k, v in st.session_state.watchlist_folders.items()}
    st.session_state.user_accounts[clean_user] = {
        "display_name": clean_name,
        "salt": salt,
        "password_hash": digest,
        "watchlists": initial_folders,
    }
    _save_user_store(st.session_state.user_accounts)
    _switch_active_user(clean_user, clean_name, is_guest=False)
    return True, f"Welcome, {clean_name}!"


def _authenticate_user(username: str, password: str) -> tuple:
    """Authenticates an existing user with constant-time digest comparison."""
    clean_user = (username or "").strip().lower()
    acct = st.session_state.user_accounts.get(clean_user)
    if not acct:
        return False, "Invalid username or password."
    _, check_digest = _hash_password(password or "", salt=acct.get("salt", ""))
    if not hmac.compare_digest(check_digest, acct.get("password_hash", "")):
        return False, "Invalid username or password."
    display_name = acct.get("display_name") or clean_user
    _switch_active_user(clean_user, display_name, is_guest=False)
    return True, f"Signed in as {display_name}."


if "selected_talk" not in st.session_state:
    st.session_state.selected_talk = "Do schools kill creativity?"
if "user_accounts" not in st.session_state:
    st.session_state.user_accounts = _load_user_store()
if "current_user" not in st.session_state:
    st.session_state.current_user = {"username": "guest", "display_name": "Guest", "is_guest": True}
if "watchlist_folders" not in st.session_state:
    st.session_state.watchlist_folders = _default_watchlists()
if "guest_watchlists" not in st.session_state:
    st.session_state.guest_watchlists = _default_watchlists()
if "auth_feedback" not in st.session_state:
    st.session_state.auth_feedback = None
if "show_auth_page" not in st.session_state:
    st.session_state.show_auth_page = False
if "assistant_messages" not in st.session_state:
    st.session_state.assistant_messages = []
if "show_ai_popup" not in st.session_state:
    st.session_state.show_ai_popup = False
if "save_target_folder_select" not in st.session_state:
    st.session_state.save_target_folder_select = "Watch Later"
if "wl_folder_select" not in st.session_state:
    st.session_state.wl_folder_select = "Watch Later"
if "active_home_category" not in st.session_state:
    st.session_state.active_home_category = "Technology & Future"
if "topic_selection" not in st.session_state:
    st.session_state.topic_selection = ["technology", "future"]


def _select_talk_cb(talk_title: str):
    """Switches active seed talk cleanly before widget instantiation."""
    st.session_state.selected_talk = talk_title
    st.session_state.search_bar_input = ""


def _shuffle_talk_cb():
    """Selects a random talk cleanly before widget instantiation."""
    st.session_state.selected_talk = random.choice(list(df["title"]))
    st.session_state.search_bar_input = ""


def _pivot_talk_cb():
    """Pivots from a recommended talk dropdown to explore it as the new seed."""
    choice = st.session_state.get("pivot_select", "Pivot to talk...")
    if choice != "Pivot to talk...":
        st.session_state.selected_talk = choice
        st.session_state.search_bar_input = ""
        st.session_state.pivot_select = "Pivot to talk..."


def _set_topic_preset_cb(tags_list: list):
    """Applies a curated topic collection cleanly."""
    st.session_state.topic_selection = tags_list


def _set_home_category_cb(cat_name: str):
    """Switches the category preview shown at the bottom of Home."""
    st.session_state.active_home_category = cat_name


def _create_folder_cb():
    """Creates a new Watchlist folder cleanly and selects it."""
    raw = str(st.session_state.get("new_folder_input", "") or "").strip()
    if raw:
        if raw not in st.session_state.watchlist_folders:
            st.session_state.watchlist_folders[raw] = []
        st.session_state.wl_folder_select = raw
        st.session_state.save_target_folder_select = raw
        st.session_state.new_folder_input = ""
        _persist_active_user_watchlists()


# ==============================================================================
# 6C. AI ASSISTANT ENGINE (ZERO-KEY BUILT-IN ML + OPTIONAL GEMINI RAG)
# ==============================================================================
ASSISTANT_SAMPLE_QUESTIONS = [
    "Summarize the current featured talk in key points",
    "Suggest 3 inspiring talks under 10 minutes",
    "Recommend top talks on artificial intelligence and future technology",
    "What are the best talks by Ken Robinson?",
    "Suggest a funny and insightful talk on procrastination or habits",
    "Which talks explore neuroscience, brain health, and memory?",
    "Recommend persuasive talks on leadership and communication",
    "Summarize a popular talk about creativity and education",
]


def _get_configured_gemini_key() -> str:
    """Reads optional server-side Gemini API key from environment or Streamlit secrets."""
    if os.environ.get("TED_DISABLE_EXTERNAL_AI") == "1":
        return ""
    env_key = str(os.environ.get("GEMINI_API_KEY") or "").strip()
    if env_key:
        return env_key
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "") or "").strip()
    except Exception:
        return ""


def _parse_assistant_intent(prompt: str) -> dict:
    """Extracts intent, duration limit, mood filter, and desired count from prompt."""
    q = (prompt or "").strip().lower()
    is_summary = any(w in q for w in ("summarize", "summary", "takeaway", "key point", "overview", "explain", "about this talk", "tl;dr"))
    mentions_current = any(w in q for w in ("this talk", "current talk", "featured talk", "active talk", "spotlight"))

    max_mins = None
    m_under = re.search(r"(?:under|less than|below|<)\s*(\d+)\s*min", q)
    if m_under:
        max_mins = int(m_under.group(1))
    elif any(w in q for w in ("short", "quick", "brief")):
        max_mins = 12

    target_vibe = None
    for vibe in all_vibes:
        if vibe.lower() in q:
            target_vibe = vibe
            break

    count = 3
    m_cnt = re.search(r"\b([1-6])\s+(?:talks?|videos?|recommendations?|picks?)\b", q)
    if m_cnt:
        count = int(m_cnt.group(1))

    return {
        "is_summary": is_summary,
        "mentions_current": mentions_current,
        "max_mins": max_mins,
        "target_vibe": target_vibe,
        "count": count,
    }


def _retrieve_assistant_talks(prompt: str, active_talk_title: str, intent: dict, top_k: int = 4) -> list:
    """Retrieves catalog talks matching natural-language prompt and constraints."""
    results = []
    seen_titles = set()

    if intent["mentions_current"]:
        active_idx = title_to_idx.get(str(active_talk_title).lower().strip())
        if active_idx is not None:
            rec = dict(records[active_idx])
            rec["match_score"] = 99.0
            rec["reason_text"] = "Active featured talk"
            results.append(rec)
            seen_titles.add(rec["title"])

    cleaned_q = re.sub(
        r"\b(summarize|summary|recommend|suggest|find|give me|show me|tell me|what are|which|top|best|good|talks?|videos?|in|key points|about|under|\d+\s*min\w*|please)\b",
        " ",
        (prompt or "").lower(),
    )
    search_q = re.sub(r"\s+", " ", cleaned_q).strip() or (prompt or "").strip()

    matched_titles = find_matching_talks(search_q, limit=24)
    if not matched_titles:
        matched_titles = find_matching_talks(prompt, limit=24)

    for strict_pass in (True, False):
        for t in matched_titles:
            if t in seen_titles:
                continue
            idx = title_to_idx.get(str(t).lower().strip())
            if idx is None:
                continue
            rec = records[idx]
            if strict_pass:
                if intent["max_mins"] is not None and float(rec.get("duration_minutes", 999)) > intent["max_mins"]:
                    continue
                if intent["target_vibe"] and intent["target_vibe"] not in rec.get("top_vibes", []):
                    continue
            item = dict(rec)
            item["match_score"] = min(98.0, 92.0 - len(results) * 4.0)
            item["reason_text"] = f"Matched query ({rec.get('primary_vibe', 'TED')})"
            results.append(item)
            seen_titles.add(t)
            if len(results) >= top_k:
                return results
    return results[:top_k]


def _format_talk_summary_text(rec: dict) -> str:
    """Generates a clean executive summary from catalog metadata and transcript excerpt."""
    title = rec.get("title", "TED Talk")
    speaker = rec.get("main_speaker", "Speaker")
    event = rec.get("event", "TED")
    dur = format_duration_clock(rec.get("duration", 0), is_seconds=True)
    views = format_views(int(rec.get("views", 0)))
    vibes = ", ".join(rec.get("top_vibes", [])[:3]) or "Inspiring"
    tags = ", ".join(str(t).title() for t in parse_tags_list(rec.get("tags", []))[:4])
    desc = str(rec.get("description", "") or "").strip()
    raw_ex = str(rec.get("transcript_excerpt", "") or "").strip()
    clean_ex = re.sub(r"\((?:Laughter|Applause|Music|Cheering)\)", "", raw_ex, flags=re.IGNORECASE)
    clean_ex = re.sub(r"\s+", " ", clean_ex).strip()
    excerpt_snippet = (clean_ex[:240].rsplit(" ", 1)[0] + "...") if len(clean_ex) > 240 else clean_ex

    lines = [
        f"**{title}** — *{speaker}* ({event} · {dur} · {views} views)",
        f"- **Core Thesis:** {desc}",
        f"- **Topics & Audience Mood:** {tags or 'General'} · Mood: *{vibes}*",
    ]
    if excerpt_snippet and excerpt_snippet.lower() != "nan":
        lines.append(f"- **Opening Transcript Preview:** \"{excerpt_snippet}\"")
    return "\n".join(lines)


def _is_ted_discovery_query(prompt: str, intent: dict) -> bool:
    """Detects whether the prompt asks for TED talks, summaries, speakers, or recommendations."""
    q = (prompt or "").lower()
    if intent["is_summary"] or intent["mentions_current"] or intent["max_mins"] or intent["target_vibe"]:
        return True
    keywords = ("ted", "talk", "talks", "video", "videos", "recommend", "suggest", "speaker", "watch", "playlist")
    return any(re.search(rf"\b{k}\b", q) for k in keywords)


def _call_gemini_grounded(
    prompt: str,
    context_talks: list,
    api_key: str,
    active_talk_title: str = "",
    chat_history: list = None,
) -> str:
    """Calls working Gemini REST endpoints with catalog grounding and full Q&A capability."""
    if not api_key:
        return ""

    ctx_blocks = []
    for i, rec in enumerate(context_talks[:4], start=1):
        tags = ", ".join(str(t) for t in parse_tags_list(rec.get("tags", []))[:5])
        excerpt = str(rec.get("transcript_excerpt", "") or "")[:340]
        ctx_blocks.append(
            f"{i}. Title: {rec.get('title')} | Speaker: {rec.get('main_speaker')} | "
            f"Duration: {rec.get('duration_minutes', 0):.1f} min | Views: {rec.get('views')} | "
            f"Moods: {', '.join(rec.get('top_vibes', []))} | Tags: {tags}\n"
            f"   Description: {rec.get('description')}\n"
            f"   Transcript Excerpt: {excerpt}"
        )

    history_lines = []
    for msg in (chat_history or [])[-4:]:
        role = "User" if msg.get("role") == "user" else "Assistant"
        snippet = str(msg.get("content", "") or "")[:240]
        if snippet:
            history_lines.append(f"{role}: {snippet}")

    system_prompt = (
        "You are an intelligent, helpful AI Assistant built into the Personalized TED Talks Recommendation System. "
        "You can answer ANY question clearly and accurately — including general knowledge, explanations, coding, "
        "study/career advice, TED talk summaries, speaker deep-dives, and personalized video recommendations.\n"
        f"Current Featured Talk on screen: {active_talk_title or 'None'}\n\n"
        + ("RELEVANT TED TALKS FROM ARCHIVE:\n" + "\n".join(ctx_blocks) + "\n\n" if ctx_blocks else "")
        + ("RECENT CONVERSATION:\n" + "\n".join(history_lines) + "\n\n" if history_lines else "")
        + "Guidelines: Be clear, friendly, and concise. Use bullet points for summaries or lists. "
        "If recommending TED talks, cite real titles and speakers from the archive context above."
    )

    payload = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": f"{system_prompt}\nUSER QUESTION: {prompt}"}]}],
        "generationConfig": {"temperature": 0.5, "maxOutputTokens": 650},
    }).encode("utf-8")

    for model_name in ("gemini-3.5-flash-lite", "gemini-flash-lite-latest"):
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        req = urllib.request.Request(
            endpoint,
            data=payload,
            headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=16) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates") or []
            parts = ((candidates[0].get("content") or {}).get("parts") or []) if candidates else []
            text = "".join(str(p.get("text", "")) for p in parts).strip()
            if text:
                return text
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError):
            continue
    return ""


def _answer_assistant_query(prompt: str, active_talk_title: str, api_key: str = "") -> dict:
    """Answers general questions, summaries, or recommendations via Gemini AI with ML fallback."""
    clean_prompt = (prompt or "").strip()
    if not clean_prompt:
        return {"answer": "Ask me anything — summaries, TED recommendations, or general questions!", "talks": [], "mode": "Built-in ML"}

    lower_p = clean_prompt.lower()
    is_greeting = bool(
        re.fullmatch(
            r"(?:hi+|hello+|hey+|good\s+(?:morning|afternoon|evening)|yo|sup|help|who are you|what can you do|thanks|thank you)[!?. ]*",
            lower_p,
        )
    )
    if is_greeting:
        if "thank" in lower_p:
            return {"answer": "You're welcome! Ask anytime if you need another summary, video pick, or answer.", "talks": [], "mode": "Built-in ML"}
        return {
            "answer": "Hi! I am the **TED AI Assistant**. Ask me any question — summarize talks, get video suggestions by mood or runtime, or explore any topic!",
            "talks": [],
            "mode": "Built-in ML",
        }

    intent = _parse_assistant_intent(clean_prompt)
    is_ted_req = _is_ted_discovery_query(clean_prompt, intent)
    desired_k = 1 if (intent["is_summary"] and intent["mentions_current"]) else intent["count"]
    context_talks = _retrieve_assistant_talks(clean_prompt, active_talk_title, intent, top_k=max(desired_k, 3))

    if api_key:
        history = st.session_state.get("assistant_messages", [])
        ai_text = _call_gemini_grounded(
            clean_prompt,
            context_talks,
            api_key,
            active_talk_title=active_talk_title,
            chat_history=history,
        )
        if ai_text:
            attached_talks = context_talks[:desired_k] if is_ted_req else []
            return {"answer": ai_text, "talks": attached_talks, "mode": "Gemini AI"}

    if not context_talks:
        return {
            "answer": "I could not find talks closely matching that request. Try mentioning a topic like creativity, AI, neuroscience, or a speaker name.",
            "talks": [],
            "mode": "Built-in ML",
        }

    if intent["is_summary"]:
        lead = context_talks[0]
        reply = _format_talk_summary_text(lead)
        return {"answer": reply, "talks": context_talks[:3], "mode": "Built-in ML"}

    filters_note = []
    if intent["target_vibe"]:
        filters_note.append(f"mood **{intent['target_vibe']}**")
    if intent["max_mins"] is not None:
        filters_note.append(f"under **{intent['max_mins']} min**")
    note_str = f" matching {' and '.join(filters_note)}" if filters_note else ""

    lines = [f"Here are top TED talk recommendations{note_str} from the catalog:"]
    shown_talks = context_talks[:desired_k]
    for idx, rec in enumerate(shown_talks, start=1):
        dur = format_duration_clock(rec.get("duration", 0), is_seconds=True)
        views = format_views(int(rec.get("views", 0)))
        lines.append(
            f"{idx}. **{rec['title']}** by *{rec['main_speaker']}* ({dur} · {views} views) — {rec['description'][:130].rstrip()}..."
        )
    return {"answer": "\n\n".join(lines), "talks": shown_talks, "mode": "Built-in ML"}


# ==============================================================================
# 7. SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
    st.html("""
        <div class="sidebar-brand">
            <div class="sidebar-brand-badge">TED</div>
            <div>
                <div class="sidebar-brand-title">Recommender</div>
                <div class="sidebar-brand-sub">Match style &amp; filters</div>
            </div>
        </div>
    """)

    st.html("<div class='sidebar-section-label'>Recommendation Model</div>")
    strategy = st.radio(
        "Recommendation Model",
        options=["Hybrid Blend (Recommended)", "Content-Based (TF-IDF)", "Collaborative Filtering (SVD)"],
        index=0,
        label_visibility="collapsed"
    )

    alpha_val = 0.70
    if strategy == "Hybrid Blend (Recommended)":
        st.html("<div style='margin-top:8px; font-weight:600; font-size:0.82rem; color:#0F172A;'>Hybrid Alpha (&alpha;) Weight</div>")
        alpha_val = st.slider(
            "Hybrid Alpha (α) Weight",
            min_value=0.0,
            max_value=1.0,
            value=0.70,
            step=0.05,
            label_visibility="collapsed"
        )
        content_pct = int(alpha_val * 100)
        svd_pct = int((1.0 - alpha_val) * 100)
        st.html(f"""
            <div class="mix-labels">
                <span>Content: <strong>{content_pct}%</strong></span>
                <span>SVD: <strong>{svd_pct}%</strong></span>
            </div>
        """)

    st.html("<hr style='margin:14px 0; border:none; border-top:1px solid #E2E8F0;'/>")

    st.html("<div class='sidebar-section-label'>Refine &amp; Filter</div>")
    top_n_count = st.slider("Results shown", min_value=3, max_value=24, value=6, step=3)

    vibe_choice = st.selectbox(
        "Audience mood",
        options=["All Moods"] + all_vibes,
        index=0
    )

    duration_choice = st.selectbox(
        "Talk duration",
        options=["All Durations", "Quick (< 10 min)", "Standard (10–18 min)", "Deep Dive (> 18 min)"],
        index=0
    )

    sort_choice = st.selectbox(
        "Sort results by",
        options=["Best Match", "Most Viewed", "Shortest First"],
        index=0
    )

    active_user = st.session_state.current_user
    is_guest = active_user.get("is_guest", True)
    display_name = str(active_user.get("display_name") or "Guest")
    avatar_char = html.escape(display_name[0].upper()) if display_name else "G"
    avatar_bg = "#4B5563" if is_guest else "#E62B1E"
    pill_bg = "#F3F4F6" if is_guest else "#DCFCE7"
    pill_fg = "#374151" if is_guest else "#166534"
    pill_txt = "GUEST" if is_guest else "MEMBER"
    role_sub = "Temporary session" if is_guest else f"@{active_user.get('username', '')}"

    st.html(f"""
        <div class="sidebar-account-anchor">
            <div class="sidebar-user-card">
                <div class="sidebar-user-left">
                    <div class="sidebar-user-avatar" style="background:{avatar_bg}; color:#FFFFFF;">{avatar_char}</div>
                    <div style="min-width:0;">
                        <div class="sidebar-user-name">{html.escape(display_name)}</div>
                        <div class="sidebar-user-role">{html.escape(role_sub)}</div>
                    </div>
                </div>
                <div class="sidebar-user-pill" style="background:{pill_bg}; color:{pill_fg};">{pill_txt}</div>
            </div>
        </div>
    """)

    if is_guest:
        if st.button("Login / Sign Up", key="sidebar_open_auth_btn", width="stretch"):
            st.session_state.show_auth_page = True
            st.rerun()
    else:
        if st.button("Sign Out", key="sidebar_signout_btn", width="stretch"):
            _switch_active_user("guest", "Guest", is_guest=True)
            st.session_state.show_auth_page = False
            st.session_state.auth_feedback = (True, "Switched back to Guest mode.")
            st.rerun()

    st.html("""
        <div class="sidebar-footer">
            <div style="font-weight:600; color:#374151;">Infosys Springboard Internship</div>
            <div>Developer: Shaheed Shaik</div>
        </div>
    """)


# ==============================================================================
# 8. DEDICATED AUTHENTICATION PAGE (LOGIN / SIGN UP) OR EDITORIAL HEADER
# ==============================================================================
def render_auth_page():
    """Renders a clean centered Login / Sign Up page separate from the sidebar."""
    st.html(f"""
        <header class="app-header">
            <div class="brand-lockup">
                <span class="ted-wordmark">TED</span>
                <div>
                    <h1 class="brand-title">Account Sign In</h1>
                    <p class="brand-subtitle">Sign in or create an account to save your personal Watchlist Folders</p>
                </div>
            </div>
            <div class="catalog-meta">{len(df):,} Talks · {len(popular_tags):,} Topics</div>
        </header>
    """)

    _, col_mid, _ = st.columns([1.15, 2.2, 1.15])
    with col_mid:
        if st.button("Back to Discovery", key="auth_back_btn", width="content"):
            st.session_state.show_auth_page = False
            st.rerun()

        if st.session_state.get("auth_feedback"):
            ok_msg, msg_text = st.session_state.auth_feedback
            if ok_msg:
                st.success(msg_text)
            else:
                st.error(msg_text)
            st.session_state.auth_feedback = None

        with st.container(border=True):
            tab_login, tab_signup = st.tabs(["Login", "Sign Up"])
            with tab_login:
                st.html("<div style='font-size:0.86rem; color:#4B5563; margin-bottom:0.5rem;'>Welcome back. Sign in to access your saved Watchlist Folders.</div>")
                with st.form("auth_page_login_form", clear_on_submit=False):
                    login_user = st.text_input("Username", placeholder="e.g. shaheed", key="login_user_input")
                    login_pass = st.text_input("Password", type="password", placeholder="Enter password", key="login_pass_input")
                    if st.form_submit_button("Sign In", width="stretch"):
                        ok, msg = _authenticate_user(login_user, login_pass)
                        if ok:
                            st.session_state.show_auth_page = False
                            st.session_state.auth_feedback = (True, msg)
                        else:
                            st.session_state.auth_feedback = (False, msg)
                        st.rerun()
            with tab_signup:
                st.html("<div style='font-size:0.86rem; color:#4B5563; margin-bottom:0.5rem;'>Create a free profile. Any talks saved as Guest will carry over.</div>")
                with st.form("auth_page_signup_form", clear_on_submit=False):
                    reg_name = st.text_input("Full Name", placeholder="e.g. Shaheed Shaik", key="reg_name_input")
                    reg_user = st.text_input("Username", placeholder="3–24 chars (a-z, 0-9, _)", key="reg_user_input")
                    reg_pass = st.text_input("Password", type="password", placeholder="Min 4 characters", key="reg_pass_input")
                    if st.form_submit_button("Create Account", width="stretch"):
                        ok, msg = _register_user(reg_name, reg_user, reg_pass)
                        if ok:
                            st.session_state.show_auth_page = False
                            st.session_state.auth_feedback = (True, msg)
                        else:
                            st.session_state.auth_feedback = (False, msg)
                        st.rerun()

        if st.button("Continue as Guest", key="continue_guest_btn", width="stretch"):
            st.session_state.show_auth_page = False
            st.rerun()


if st.session_state.show_auth_page:
    render_auth_page()
    st.stop()


cur_user_hdr = st.session_state.current_user
hdr_user_label = html.escape(str(cur_user_hdr.get("display_name") or "Guest"))
hdr_user_badge = "Guest Mode" if cur_user_hdr.get("is_guest", True) else f"Member: {hdr_user_label}"

st.html(f"""
    <header class="app-header">
        <div class="brand-lockup">
            <span class="ted-wordmark">TED</span>
            <div>
                <h1 class="brand-title">Talks Discovery</h1>
                <p class="brand-subtitle">Personalized talk recommendations tailored to your interests and mood</p>
            </div>
        </div>
        <div class="header-pills">
            <span class="catalog-meta">{len(df):,} Talks &middot; {len(popular_tags):,} Topics</span>
            <span class="catalog-meta">{hdr_user_badge}</span>
        </div>
    </header>
""")


# ==============================================================================
# 9. NAVIGATION TABS (Home · Recommended · Categories · Watchlists · AI Assistant)
# ==============================================================================
total_saved_count = len({t for lst in st.session_state.watchlist_folders.values() for t in lst})
tab_home, tab_recommended, tab_categories, tab_watchlist, tab_ai = st.tabs([
    "Home",
    "Recommended",
    "Categories",
    f"Watchlist Folders ({total_saved_count})",
    "AI Assistant"
])


# ------------------------------------------------------------------------------
# TAB 1: HOME (Search, Spotlight, Recommendations & Bottom Category Explorer)
# ------------------------------------------------------------------------------
with tab_home:
    col_search, col_shuffle = st.columns([4.6, 1])

    with col_search:
        search_val = st.text_input(
            "Search talks",
            placeholder="Search by title, speaker, topic, or event (e.g., Ken Robinson, neuroscience, TED2015)...",
            label_visibility="collapsed",
            key="search_bar_input"
        )

    with col_shuffle:
        st.button("Surprise Me", type="primary", width="stretch", on_click=_shuffle_talk_cb)

    query_str = search_val.strip() if search_val else ""
    matched_talks = find_matching_talks(query_str, limit=24) if query_str else []
    if query_str:
        if matched_talks:
            if len(matched_talks) == 1:
                if st.session_state.selected_talk != matched_talks[0]:
                    st.session_state.selected_talk = matched_talks[0]
                    st.rerun()
            else:
                sel_idx = matched_talks.index(st.session_state.selected_talk) if st.session_state.selected_talk in matched_talks else 0
                chosen_match = st.selectbox(
                    f"Matching talks for \"{query_str}\" ({len(matched_talks)} found):",
                    options=matched_talks,
                    index=sel_idx,
                    key="search_results_dropdown"
                )
                if chosen_match != st.session_state.selected_talk:
                    st.session_state.selected_talk = chosen_match
                    st.rerun()
                elif st.session_state.selected_talk not in matched_talks:
                    st.session_state.selected_talk = matched_talks[0]
                    st.rerun()
        else:
            st.info(f"No talks matched \"{query_str}\". Try another keyword, speaker name, or select a featured talk below.")

    quick_picks = [
        ("Creativity", "Do schools kill creativity?"),
        ("Body Language", "Your body language may shape who you are"),
        ("Vulnerability", "The power of vulnerability"),
        ("Procrastination", "Inside the mind of a master procrastinator"),
        ("Leadership", "How great leaders inspire action"),
    ]
    pick_cols = st.columns(len(quick_picks))
    for i, (label, full_title) in enumerate(quick_picks):
        with pick_cols[i]:
            st.button(label, key=f"quick_{i}", width="stretch", on_click=_select_talk_cb, args=(full_title,))

    query_talk, recs = get_hybrid_recommendations(
        query_title=st.session_state.selected_talk,
        strategy=strategy,
        alpha=alpha_val,
        top_n=top_n_count,
        duration_filter=duration_choice,
        vibe_filter=vibe_choice,
        sort_by=sort_choice
    )
    if matched_talks and query_talk is not None:
        recs = merge_search_and_recommendations(
            matched_talks, query_talk, recs,
            top_n=top_n_count,
            duration_filter=duration_choice,
            vibe_filter=vibe_choice,
            sort_by=sort_choice
        )

    if query_talk is not None:
        render_featured_hero(query_talk)

        current_title = str(query_talk["title"])
        folder_names = list(st.session_state.watchlist_folders.keys())
        if st.session_state.save_target_folder_select not in folder_names:
            st.session_state.save_target_folder_select = folder_names[0]

        section_label = f"Matching & Similar Talks ({len(recs)})" if matched_talks else f"Recommended Next ({len(recs)})"
        col_head, col_folder, col_save, col_pivot = st.columns([2.35, 1.25, 1.05, 1.55], vertical_alignment="center")
        with col_head:
            st.html(f"<div class='section-heading' style='margin:0;'>{section_label}</div>")
        with col_folder:
            target_folder = st.selectbox(
                "Save to folder",
                options=folder_names,
                label_visibility="collapsed",
                key="save_target_folder_select"
            )
        with col_save:
            folder_items = st.session_state.watchlist_folders[target_folder]
            is_saved = current_title in folder_items
            btn_label = "Saved" if is_saved else "+ Save Talk"
            if st.button(btn_label, key="toggle_watchlist_btn", width="stretch"):
                if is_saved:
                    folder_items.remove(current_title)
                else:
                    folder_items.append(current_title)
                _persist_active_user_watchlists()
                st.rerun()
        with col_pivot:
            if recs:
                pivot_options = ["Pivot to talk..."] + [r["title"] for r in recs]
                st.selectbox(
                    "Explore next",
                    options=pivot_options,
                    index=0,
                    label_visibility="collapsed",
                    key="pivot_select",
                    on_change=_pivot_talk_cb
                )

        render_talk_cards_grid(
            recs,
            score_label="Match",
            empty_msg="No recommendations match the active sidebar filters. Try resetting Mood or Duration.",
            grid_key="home_recs",
        )

        raw_transcript = str(query_talk.get("transcript_excerpt") or query_talk.get("transcript") or "").strip()
        if raw_transcript and raw_transcript.lower() != "nan":
            word_count = int(query_talk.get("transcript_word_count", len(raw_transcript.split())) or 0)
            with st.expander(f"Transcript Opening Excerpt ({word_count:,} words)"):
                st.write(raw_transcript[:950] + ("..." if len(raw_transcript) > 950 else ""))

    # Bottom Explore by Category Section on Home
    st.html("<hr style='margin:1.75rem 0 1.25rem 0; border:none; border-top:1px solid #E5E7EB;'/>")
    st.html("<div class='section-heading'>Browse by Category</div>")
    cat_keys = list(CURATED_CATEGORIES.keys())
    for row_start in range(0, len(cat_keys), 4):
        cat_cols = st.columns(4)
        for c_i in range(4):
            cat_idx = row_start + c_i
            if cat_idx < len(cat_keys):
                cat_name = cat_keys[cat_idx]
                with cat_cols[c_i]:
                    st.button(cat_name, key=f"cat_home_{cat_idx}", width="stretch", on_click=_set_home_category_cb, args=(cat_name,))

    active_cat = st.session_state.active_home_category
    active_cat_tags = [t for t in CURATED_CATEGORIES.get(active_cat, []) if t in popular_tags]
    cat_preview_recs = get_recommendations_by_tags(
        active_cat_tags,
        top_n=3,
        duration_filter=duration_choice,
        vibe_filter=vibe_choice,
        sort_by=sort_choice
    )
    st.html(f"<div style='font-size:0.9rem; font-weight:600; color:#4B5563; margin:0.4rem 0 0.5rem 0;'>Top Picks in {html.escape(active_cat)}</div>")
    render_talk_cards_grid(cat_preview_recs, score_label="Match", grid_key="home_cat")


# ------------------------------------------------------------------------------
# TAB 2: RECOMMENDED (Personalized Multi-Row Feed)
# ------------------------------------------------------------------------------
with tab_recommended:
    st.html("<div class='section-heading'>Personalized Picks For You</div>")

    wl_recs = get_watchlist_recommendations(
        st.session_state.watchlist_folders,
        top_n=6,
        duration_filter=duration_choice,
        vibe_filter=vibe_choice
    )
    if wl_recs:
        st.html("<div style='font-size:0.88rem; color:#4B5563; margin-bottom:0.4rem;'>Based on talks saved in your Watchlist Folders</div>")
        render_talk_cards_grid(wl_recs, score_label="For You", grid_key="rec_wl")
    else:
        st.info("Click the three dots (⋮) on any video card to save it into Watch Later and unlock personalized recommendations:")
        fallback_trending = get_trending_picks(top_n=6, duration_filter=duration_choice, vibe_filter=vibe_choice)
        render_talk_cards_grid(fallback_trending, score_label="Trending", grid_key="rec_trend")

    st.html("<div class='section-heading' style='margin-top:1.25rem;'>Quick Insights (Under 10 Minutes)</div>")
    quick_recs = get_trending_picks(top_n=3, duration_filter="Quick (< 10 min)", vibe_filter=vibe_choice)
    render_talk_cards_grid(quick_recs, score_label="Quick", grid_key="rec_quick")

    st.html("<div class='section-heading' style='margin-top:1.25rem;'>All-Time Popular Talks</div>")
    shown_titles = {r["title"] for r in (wl_recs + quick_recs)}
    classic_recs = get_trending_picks(top_n=6, duration_filter=duration_choice, vibe_filter=vibe_choice, exclude_titles=shown_titles)
    render_talk_cards_grid(classic_recs, score_label="Popular", grid_key="rec_pop")


# ------------------------------------------------------------------------------
# TAB 3: CATEGORIES (Full 8-Domain Hub + 416 Custom Topics)
# ------------------------------------------------------------------------------
with tab_categories:
    st.html("<div class='section-heading'>All TED Categories &amp; Custom Topics</div>")

    cat_names = list(CURATED_CATEGORIES.keys())
    for row_start in range(0, len(cat_names), 4):
        preset_cols = st.columns(4)
        for c_i in range(4):
            idx = row_start + c_i
            if idx < len(cat_names):
                c_name = cat_names[idx]
                valid_preset = [t for t in CURATED_CATEGORIES[c_name] if t in popular_tags]
                with preset_cols[c_i]:
                    st.button(c_name, key=f"preset_{idx}", width="stretch", on_click=_set_topic_preset_cb, args=(valid_preset,))

    selected_tags = st.multiselect(
        "Filter by any of 416 topics",
        options=popular_tags,
        key="topic_selection",
        label_visibility="collapsed"
    )

    if selected_tags:
        topic_recs = get_recommendations_by_tags(
            selected_tags,
            top_n=top_n_count,
            duration_filter=duration_choice,
            vibe_filter=vibe_choice,
            sort_by=sort_choice
        )
        render_talk_cards_grid(
            topic_recs,
            score_label="Relevance",
            empty_msg="No talks matched those topics under the active sidebar filters.",
            grid_key="cat_tab",
        )
    else:
        st.info("Select a category button or choose from all 416 topic tags above to browse talks.")


# ------------------------------------------------------------------------------
# TAB 4: WATCHLIST FOLDERS (Custom Folders, Remove/Delete & CSV Export)
# ------------------------------------------------------------------------------
with tab_watchlist:
    st.html("<div class='section-heading'>Watchlist Folders</div>")

    col_sel_folder, col_new_name, col_create_btn = st.columns([2.2, 2.0, 1.0])
    folder_list = list(st.session_state.watchlist_folders.keys())
    if st.session_state.wl_folder_select not in folder_list:
        st.session_state.wl_folder_select = folder_list[0]

    with col_sel_folder:
        active_folder = st.selectbox(
            "Active Folder",
            options=folder_list,
            label_visibility="collapsed",
            key="wl_folder_select"
        )

    with col_new_name:
        st.text_input(
            "New folder name",
            placeholder="Create new folder (e.g., Interview Prep)...",
            label_visibility="collapsed",
            key="new_folder_input"
        )

    with col_create_btn:
        st.button("+ Create Folder", width="stretch", on_click=_create_folder_cb)

    col_add_talk, col_add_btn = st.columns([4.2, 1.0])
    with col_add_talk:
        picked_to_add = st.selectbox(
            "Add any talk to folder",
            options=all_titles_sorted,
            index=0,
            label_visibility="collapsed",
            key="wl_direct_add_talk",
        )
    with col_add_btn:
        if st.button("+ Add Video", key="wl_direct_add_btn", type="primary", width="stretch"):
            if picked_to_add not in st.session_state.watchlist_folders[active_folder]:
                st.session_state.watchlist_folders[active_folder].append(picked_to_add)
                _persist_active_user_watchlists()
                st.rerun()

    saved_titles = st.session_state.watchlist_folders[active_folder]
    saved_items = []
    for t in saved_titles:
        m_idx = title_to_idx.get(str(t).lower().strip())
        if m_idx is not None:
            saved_items.append(dict(records[m_idx]))

    total_mins = int(round(sum(float(item.get("duration_minutes", 0)) for item in saved_items)))
    st.html(f"<div style='font-size:0.86rem; color:#4B5563; margin:0.25rem 0 0.75rem 0;'><b>{html.escape(active_folder)}</b> · {len(saved_items)} talk{'s' if len(saved_items) != 1 else ''} · {total_mins} min total watch time</div>")

    if saved_items:
        col_rm, col_exp, col_clr, col_del = st.columns([2.4, 1.1, 1.0, 1.1])
        with col_rm:
            rem_title = st.selectbox(
                "Remove item",
                options=["Remove a talk..."] + [item["title"] for item in saved_items],
                index=0,
                label_visibility="collapsed",
                key="remove_from_folder_select"
            )
            if rem_title != "Remove a talk..." and rem_title in saved_titles:
                saved_titles.remove(rem_title)
                _persist_active_user_watchlists()
                st.rerun()
        with col_exp:
            export_df = pd.DataFrame(saved_items)[["title", "main_speaker", "duration_minutes", "views", "url"]]
            safe_fname = active_folder.lower().replace(" ", "_")
            st.download_button(
                "Export CSV",
                data=export_df.to_csv(index=False).encode("utf-8"),
                file_name=f"ted_folder_{safe_fname}.csv",
                mime="text/csv",
                width="stretch"
            )
        with col_clr:
            if st.button("Clear Folder", width="stretch"):
                st.session_state.watchlist_folders[active_folder] = []
                _persist_active_user_watchlists()
                st.rerun()
        with col_del:
            is_custom = active_folder not in DEFAULT_FOLDERS
            if is_custom and st.button("Delete Folder", width="stretch"):
                del st.session_state.watchlist_folders[active_folder]
                st.session_state.wl_folder_select = DEFAULT_FOLDERS[0]
                _persist_active_user_watchlists()
                st.rerun()

        render_talk_cards_grid(saved_items, score_label=active_folder, grid_key="wl_tab", active_folder=active_folder)
    else:
        st.info(f"The '{active_folder}' folder is empty. Select '{active_folder}' in the Home save dropdown and click '+ Save Talk' to add videos here.")
        if active_folder not in DEFAULT_FOLDERS:
            if st.button("Delete Empty Custom Folder", width="content"):
                del st.session_state.watchlist_folders[active_folder]
                st.session_state.wl_folder_select = DEFAULT_FOLDERS[0]
                _persist_active_user_watchlists()
                st.rerun()


# ------------------------------------------------------------------------------
# TAB 5: AI ASSISTANT (Summaries, Semantic Discovery & Random Questions)
# ------------------------------------------------------------------------------
def _submit_ai_prompt(prompt_text: str):
    """Processes an assistant prompt and appends it to session chat history."""
    clean_p = (prompt_text or "").strip()
    if not clean_p:
        return
    api_key = _get_configured_gemini_key()
    res = _answer_assistant_query(clean_p, st.session_state.selected_talk, api_key=api_key)
    st.session_state.assistant_messages.append({"role": "user", "content": clean_p})
    st.session_state.assistant_messages.append({
        "role": "assistant",
        "content": res["answer"],
        "talks": res["talks"],
        "mode": res["mode"],
    })


with tab_ai:
    st.html(
        "<div style='display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.75rem;'>"
        "<div class='section-heading' style='margin:0;'>TED Talks AI Assistant</div>"
        "<span class='catalog-meta'>Smart Talk Summaries &amp; Suggestions</span>"
        "</div>"
    )

    q_col1, q_col2, q_col3, q_col4 = st.columns(4)
    if q_col1.button("Summarize Active Talk", key="ai_quick_sum", width="stretch"):
        _submit_ai_prompt(f"Summarize the talk {st.session_state.selected_talk}")
        st.rerun()
    if q_col2.button("3 Short Inspiring Talks", key="ai_quick_short", width="stretch"):
        _submit_ai_prompt("Suggest 3 inspiring talks under 10 minutes")
        st.rerun()
    if q_col3.button("AI & Future Tech", key="ai_quick_ai", width="stretch"):
        _submit_ai_prompt("Recommend top talks on artificial intelligence and future technology")
        st.rerun()
    if q_col4.button("Random Question", key="ai_random_btn", type="primary", width="stretch"):
        _submit_ai_prompt(random.choice(ASSISTANT_SAMPLE_QUESTIONS))
        st.rerun()

    def _tab_sample_cb():
        picked = st.session_state.get("ai_tab_sample_sel", "Pick a sample question...")
        if picked != "Pick a sample question...":
            _submit_ai_prompt(picked)
            st.session_state.ai_tab_sample_sel = "Pick a sample question..."

    st.selectbox(
        "Sample questions",
        options=["Pick a sample question..."] + ASSISTANT_SAMPLE_QUESTIONS,
        index=0,
        key="ai_tab_sample_sel",
        label_visibility="collapsed",
        on_change=_tab_sample_cb,
    )

    with st.form("ai_assistant_form", clear_on_submit=True):
        f_col_in, f_col_ask, f_col_clr = st.columns([4.2, 0.9, 0.9])
        with f_col_in:
            ai_prompt_input = st.text_input(
                "Ask AI Assistant",
                placeholder="Ask for a video summary, speaker picks, or topic recommendations (e.g., short talks on resilience)...",
                label_visibility="collapsed",
                key="ai_user_prompt_input",
            )
        with f_col_ask:
            ask_clicked = st.form_submit_button("Ask", width="stretch")
        with f_col_clr:
            clear_clicked = st.form_submit_button("Clear", width="stretch")

        if ask_clicked and ai_prompt_input.strip():
            _submit_ai_prompt(ai_prompt_input)
            st.rerun()
        elif clear_clicked:
            st.session_state.assistant_messages = []
            st.rerun()

    if not st.session_state.assistant_messages:
        st.info(
            "Click 'Random Question' or any quick prompt above—or ask your own question—to summarize any TED talk or discover personalized recommendations."
        )
    else:
        msgs = st.session_state.assistant_messages
        for msg_idx, msg in enumerate(msgs):
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg["role"] == "assistant" and msg.get("talks") and msg_idx == len(msgs) - 1:
                    render_talk_cards_grid(msg["talks"], score_label="Suggested", grid_key="ai_tab")


# ==============================================================================
# 10. FLOATING BOTTOM-RIGHT AI ASSISTANT POPUP (WITH DROPDOWN & CLOSE BUTTON)
# ==============================================================================
def _pop_sample_cb():
    """Submits a sample question chosen from the popup dropdown."""
    picked = st.session_state.get("pop_ai_sample_sel", "Pick a sample question...")
    if picked != "Pick a sample question...":
        _submit_ai_prompt(picked)
        st.session_state.pop_ai_sample_sel = "Pick a sample question..."


if not st.session_state.show_ai_popup:
    with st.container(key="ai_floating_btn_box"):
        if st.button("AI Assistant  ▴", key="ai_fab_open_btn", type="primary"):
            st.session_state.show_ai_popup = True
            st.rerun()
else:
    with st.container(key="ai_floating_panel"):
        h_col1, h_col2 = st.columns([3.0, 1.1], vertical_alignment="center")
        with h_col1:
            st.html("<div style='font-weight:800; font-size:0.96rem; color:#0F172A;'>TED AI Assistant</div>")
        with h_col2:
            if st.button("Close ✕", key="pop_ai_close", width="stretch"):
                st.session_state.show_ai_popup = False
                st.rerun()

        p_col1, p_col2 = st.columns(2)
        if p_col1.button("Summarize Active", key="pop_ai_sum", width="stretch"):
            _submit_ai_prompt(f"Summarize the talk {st.session_state.selected_talk}")
            st.rerun()
        if p_col2.button("Random Question", key="pop_ai_rand", type="primary", width="stretch"):
            _submit_ai_prompt(random.choice(ASSISTANT_SAMPLE_QUESTIONS))
            st.rerun()

        st.selectbox(
            "Sample question",
            options=["Pick a sample question..."] + ASSISTANT_SAMPLE_QUESTIONS,
            index=0,
            key="pop_ai_sample_sel",
            label_visibility="collapsed",
            on_change=_pop_sample_cb,
        )

        with st.form("pop_ai_form", clear_on_submit=True):
            c_in, c_ask, c_clr = st.columns([3.0, 1.0, 1.0])
            with c_in:
                pop_q = st.text_input(
                    "Quick question",
                    placeholder="Ask anything or pick above...",
                    label_visibility="collapsed",
                    key="pop_ai_prompt_input",
                )
            with c_ask:
                pop_ask = st.form_submit_button("Ask", width="stretch")
            with c_clr:
                pop_clr = st.form_submit_button("Clear", width="stretch")

            if pop_ask and pop_q.strip():
                _submit_ai_prompt(pop_q)
                st.rerun()
            elif pop_clr:
                st.session_state.assistant_messages = []
                st.rerun()

        if st.session_state.assistant_messages:
            last_msgs = st.session_state.assistant_messages[-2:]
            for m in last_msgs:
                with st.chat_message(m["role"]):
                    st.markdown(m["content"])
                    if m["role"] == "assistant" and m.get("talks"):
                        for t in m["talks"][:2]:
                            t_title = html.escape(str(t["title"]))
                            t_url = html.escape(str(t["url"]))
                            st.html(f"<div style='font-size:0.78rem; margin-top:2px;'><a href='{t_url}' target='_blank' rel='noopener noreferrer' style='color:#B91C1C; font-weight:600; text-decoration:none;'>Watch: {t_title} &rarr;</a></div>")
        else:
            st.caption("Pick a sample question from the dropdown or type below.")
