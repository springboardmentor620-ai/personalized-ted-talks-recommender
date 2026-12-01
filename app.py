"""
Personalized TED Talks Recommendation System
Production Interactive Discovery Application (Streamlit)
Infosys Springboard AI/ML Internship Program
Developer: Shaheed Shaik
"""

import os
import ast
import html
import random
import numpy as np
import pandas as pd
import streamlit as st
from scipy import sparse
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD

# ==============================================================================
# 1. PAGE CONFIGURATION
# ==============================================================================
st.set_page_config(
    page_title="TED Talks Recommender",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# 2. CLEAN INLINE SVG ICONS
# ==============================================================================
SVG_CLOCK = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
SVG_EYE = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>'
SVG_MIC = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/></svg>'
SVG_PLAY = '<svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><polygon points="6 3 20 12 6 21 6 3"/></svg>'
SVG_SPARK = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3L12 3Z"/></svg>'
SVG_GLOBE = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="2" x2="22" y1="12" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>'


# ==============================================================================
# 3. DESIGN SYSTEM & CSS (Injected cleanly via st.html without Markdown issues)
# ==============================================================================
def inject_design_system():
    """Injects cohesive TED editorial + modern streaming card design tokens and CSS."""
    st.html("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --bg-canvas: #F8F9FB;
        --bg-surface: #FFFFFF;
        --bg-subtle: #F1F5F9;
        --ted-red: #E62B1E;
        --ted-red-dark: #C21C12;
        --ted-red-tint: #FEF2F2;
        --ink-primary: #0F172A;
        --ink-secondary: #475569;
        --ink-muted: #64748B;
        --border-subtle: #E2E8F0;
        --border-strong: #CBD5E1;
        --in-oklab: ;
    }

    @supports (background: linear-gradient(in oklab, white, black)) {
        :root {
            --in-oklab: in oklab;
        }
    }

    html, body, [class*="css"], .stMarkdown {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        color: var(--ink-primary) !important;
    }

    .stApp {
        background-color: var(--bg-canvas) !important;
    }

    /* Transparent Click-Through Top Header + Sleek Sidebar Expand Button */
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
        border: 1px solid var(--border-strong) !important;
        border-radius: 10px !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08) !important;
        margin: 8px 0 0 10px !important;
        padding: 4px !important;
        transition: transform 0.18s ease, border-color 0.18s ease, background-color 0.18s ease !important;
    }
    [data-testid="stExpandSidebarButton"]:hover {
        background-color: var(--ted-red-tint) !important;
        border-color: var(--ted-red) !important;
        transform: scale(1.05) !important;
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
        padding-top: 1.75rem !important;
        padding-bottom: 4rem !important;
        max-width: 1260px !important;
    }

    /* Sidebar Polish */
    [data-testid="stSidebar"] {
        background-color: var(--bg-surface) !important;
        border-right: 1px solid var(--border-subtle) !important;
    }
    [data-testid="stSidebarUserContent"] {
        display: flex !important;
        flex-direction: column !important;
        min-height: calc(100vh - 4rem) !important;
        padding-bottom: 1.5rem !important;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    div[role="radiogroup"] label div,
    div[role="radiogroup"] label p,
    div[role="radiogroup"] label span {
        color: var(--ink-primary) !important;
        font-weight: 500 !important;
    }
    .sidebar-footer-card {
        margin-top: auto;
        background: var(--bg-canvas);
        border: 1px solid var(--border-subtle);
        border-radius: 12px;
        padding: 0.9rem 1rem;
        text-align: center;
    }

    /* High-Contrast Inputs */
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
        font-size: 0.95rem !important;
        -webkit-text-fill-color: var(--ink-primary) !important;
        opacity: 1 !important;
    }
    .stTextInput div[data-baseweb="input"] {
        background-color: var(--bg-surface) !important;
        border: 1.5px solid var(--border-strong) !important;
        border-radius: 12px !important;
        padding: 0.15rem 0.55rem !important;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04) !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
    }
    .stTextInput div[data-baseweb="input"]:focus-within {
        border-color: var(--ted-red) !important;
        box-shadow: 0 0 0 3px rgba(230, 43, 30, 0.15) !important;
    }
    .stTextInput input::placeholder {
        color: #94A3B8 !important;
        -webkit-text-fill-color: #94A3B8 !important;
    }
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: var(--bg-surface) !important;
        border: 1.5px solid var(--border-strong) !important;
        border-radius: 10px !important;
        color: var(--ink-primary) !important;
    }
    .stSelectbox div[data-baseweb="select"] span {
        color: var(--ink-primary) !important;
        font-weight: 600 !important;
    }

    /* Native Buttons */
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 0.875rem !important;
        min-height: 2.65rem !important;
        border: 1px solid var(--border-strong) !important;
        background-color: var(--bg-surface) !important;
        color: var(--ink-primary) !important;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04) !important;
        transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease, transform 0.15s ease !important;
    }
    .stButton > button:hover {
        border-color: var(--ted-red) !important;
        color: var(--ted-red) !important;
        background-color: var(--ted-red-tint) !important;
        transform: translateY(-1px) !important;
    }
    .stButton > button[kind="primary"] {
        background-color: var(--ted-red) !important;
        border-color: var(--ted-red) !important;
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: var(--ted-red-dark) !important;
        border-color: var(--ted-red-dark) !important;
        color: #FFFFFF !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem !important;
        border-bottom: 1.5px solid var(--border-subtle) !important;
        margin-bottom: 1.25rem !important;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 600 !important;
        color: var(--ink-muted) !important;
        font-size: 0.94rem !important;
        padding: 0.65rem 1.1rem !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--ink-primary) !important;
    }
    .stTabs [aria-selected="true"] {
        color: var(--ted-red) !important;
        font-weight: 700 !important;
        border-bottom-color: var(--ted-red) !important;
    }

    /* Editorial App Header */
    .app-hero {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 1rem;
        margin-bottom: 1rem;
    }
    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 0.85rem;
    }
    .ted-badge {
        background-color: var(--ted-red);
        color: #FFFFFF;
        font-weight: 800;
        font-size: 1.45rem;
        padding: 0.25rem 0.75rem;
        border-radius: 8px;
        letter-spacing: -0.04em;
        box-shadow: 0 4px 12px rgba(230, 43, 30, 0.25);
    }
    .brand-title {
        font-size: clamp(1.35rem, 1.1rem + 1vw, 1.85rem);
        font-weight: 800;
        color: var(--ink-primary);
        margin: 0;
        letter-spacing: -0.025em;
        line-height: 1.2;
        text-wrap: balance;
    }
    .brand-subtitle {
        color: var(--ink-secondary);
        font-size: 0.92rem;
        font-weight: 500;
        margin: 0.15rem 0 0 0;
    }
    .header-meta-pills {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .meta-pill {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 9999px;
        padding: 0.35rem 0.85rem;
        font-size: 0.8rem;
        font-weight: 600;
        color: var(--ink-secondary);
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }

    /* Featured Spotlight Hero Card (TED / Netflix Style Split Layout) */
    .seed-spotlight {
        display: grid;
        grid-template-columns: minmax(260px, 380px) 1fr;
        gap: 1.75rem;
        align-items: center;
        background: linear-gradient(135deg, #FFFFFF 0%, #FFF7F6 100%);
        background: linear-gradient(135deg var(--in-oklab), #FFFFFF 0%, #FFF7F6 100%);
        border: 1px solid var(--border-subtle);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1.1rem 0 1.75rem 0;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04), 0 14px 32px -8px rgba(15, 23, 42, 0.07);
    }
    @media (max-width: 860px) {
        .seed-spotlight {
            grid-template-columns: 1fr;
            gap: 1.25rem;
        }
    }
    .seed-poster {
        position: relative;
        aspect-ratio: 16 / 9;
        width: 100%;
        border-radius: 14px;
        overflow: clip;
        background: linear-gradient(135deg, #1E293B 0%, #334155 55%, #991B1B 100%);
        box-shadow: 0 10px 24px -6px rgba(15, 23, 42, 0.25);
        display: block;
    }
    .seed-poster img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .seed-poster:hover img {
        transform: scale(1.04);
    }
    .poster-play-badge {
        position: absolute;
        inset-block-end: 0.7rem;
        inset-inline-start: 0.7rem;
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(230, 43, 30, 0.92);
        color: #FFFFFF;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 0.35rem 0.75rem;
        border-radius: 9999px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }
    .poster-dur-badge {
        position: absolute;
        inset-block-end: 0.7rem;
        inset-inline-end: 0.7rem;
        background: rgba(15, 23, 42, 0.82);
        color: #FFFFFF;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 0.25rem 0.6rem;
        border-radius: 6px;
    }
    .seed-eyebrow-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.55rem;
    }
    .seed-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        background: var(--ted-red-tint);
        color: var(--ted-red-dark);
        font-size: 0.74rem;
        font-weight: 700;
        padding: 0.22rem 0.65rem;
        border-radius: 9999px;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    .event-chip {
        background: var(--bg-subtle);
        color: var(--ink-secondary);
        font-size: 0.74rem;
        font-weight: 700;
        padding: 0.22rem 0.6rem;
        border-radius: 9999px;
    }
    .seed-title {
        font-size: clamp(1.25rem, 1rem + 0.7vw, 1.6rem);
        font-weight: 800;
        color: var(--ink-primary);
        margin: 0 0 0.4rem 0;
        line-height: 1.25;
        text-wrap: balance;
    }
    .seed-meta {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.9rem;
        color: var(--ink-secondary);
        font-size: 0.86rem;
        font-weight: 600;
        margin-bottom: 0.7rem;
    }
    .seed-meta-item {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
    }
    .seed-desc {
        color: #334155;
        font-size: 0.9rem;
        line-height: 1.55;
        max-width: 72ch;
        text-wrap: pretty;
        margin: 0 0 0.85rem 0;
    }
    .vibe-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.4rem;
        margin-bottom: 0.85rem;
    }
    .vibe-pill {
        background: #FFFBEB;
        color: #92400E;
        border: 1px solid #FDE68A;
        font-size: 0.74rem;
        font-weight: 700;
        padding: 0.2rem 0.6rem;
        border-radius: 9999px;
    }

    /* Streaming Thumbnail Card Grid (Netflix / TED inspired) */
    .talk-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
        gap: 1.35rem;
        margin: 0.75rem 0 1.5rem 0;
    }
    .talk-card {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        overflow: clip;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04), 0 8px 20px -6px rgba(15, 23, 42, 0.06);
        transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease, border-color 0.24s ease;
    }
    .talk-card:hover {
        transform: translateY(-5px);
        border-color: rgba(230, 43, 30, 0.45);
        box-shadow: 0 6px 14px rgba(15, 23, 42, 0.07), 0 20px 32px -10px rgba(230, 43, 30, 0.16);
    }

    .card-media {
        position: relative;
        aspect-ratio: 16 / 9;
        width: 100%;
        overflow: clip;
        background: linear-gradient(135deg, #1E293B 0%, #475569 55%, #B91C1C 100%);
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .card-media img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .talk-card:hover .card-media img {
        transform: scale(1.05);
    }
    .card-fallback-label {
        color: rgba(255, 255, 255, 0.9);
        font-weight: 800;
        font-size: 1.05rem;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }
    .media-top-badges {
        position: absolute;
        inset-block-start: 0.65rem;
        inset-inline: 0.65rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        pointer-events: none;
    }
    .badge-rank {
        background: rgba(15, 23, 42, 0.78);
        color: #FFFFFF;
        font-size: 0.74rem;
        font-weight: 700;
        padding: 0.2rem 0.55rem;
        border-radius: 6px;
        backdrop-filter: blur(6px);
    }
    .badge-match {
        background: rgba(230, 43, 30, 0.92);
        color: #FFFFFF;
        font-size: 0.75rem;
        font-weight: 800;
        padding: 0.22rem 0.62rem;
        border-radius: 9999px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.22);
    }
    .media-duration {
        position: absolute;
        inset-block-end: 0.6rem;
        inset-inline-end: 0.65rem;
        background: rgba(15, 23, 42, 0.84);
        color: #FFFFFF;
        font-size: 0.74rem;
        font-weight: 700;
        padding: 0.18rem 0.5rem;
        border-radius: 6px;
    }
    .media-vibe {
        position: absolute;
        inset-block-end: 0.6rem;
        inset-inline-start: 0.65rem;
        background: rgba(255, 255, 255, 0.92);
        color: #0F172A;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 0.18rem 0.55rem;
        border-radius: 6px;
    }

    .card-body {
        padding: 1.15rem 1.25rem 1.25rem 1.25rem;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        flex: 1 1 auto;
        gap: 0.75rem;
    }
    .card-title {
        font-size: 1.04rem;
        font-weight: 750;
        color: var(--ink-primary);
        line-height: 1.35;
        margin: 0 0 0.3rem 0;
        text-wrap: balance;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        line-clamp: 2;
        overflow: clip;
    }
    .card-meta-line {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        color: var(--ink-secondary);
        font-size: 0.82rem;
        font-weight: 600;
    }
    .card-meta-part {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
    }
    .card-summary {
        color: #334155;
        font-size: 0.84rem;
        line-height: 1.5;
        margin: 0;
        text-wrap: pretty;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        line-clamp: 3;
        overflow: clip;
    }
    .explain-strip {
        background: #F8FAFC;
        border-left: 3px solid var(--ted-red);
        border-radius: 0 8px 8px 0;
        padding: 0.5rem 0.7rem;
        font-size: 0.78rem;
        color: var(--ink-secondary);
        line-height: 1.4;
    }
    .tag-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.35rem;
    }
    .tag-matched {
        background: var(--ted-red-tint);
        color: var(--ted-red-dark);
        border: 1px solid #FECACA;
        font-size: 0.71rem;
        font-weight: 700;
        padding: 0.15rem 0.5rem;
        border-radius: 6px;
    }
    .tag-normal {
        background: var(--bg-canvas);
        color: var(--ink-secondary);
        border: 1px solid var(--border-subtle);
        font-size: 0.71rem;
        font-weight: 500;
        padding: 0.15rem 0.5rem;
        border-radius: 6px;
    }
    .watch-cta {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 0.45rem;
        width: 100%;
        background-color: var(--ted-red);
        color: #FFFFFF !important;
        font-weight: 700;
        font-size: 0.85rem;
        padding: 0.6rem 1rem;
        border-radius: 10px;
        text-decoration: none !important;
        box-shadow: 0 2px 6px rgba(230, 43, 30, 0.22);
        transition: background-color 0.18s ease, transform 0.15s ease, box-shadow 0.18s ease;
        box-sizing: border-box;
    }
    .watch-cta:hover {
        background-color: var(--ted-red-dark);
        color: #FFFFFF !important;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(230, 43, 30, 0.28);
    }
    .watch-cta-inline {
        width: auto;
        padding: 0.55rem 1.25rem;
    }

    /* Compositor-Friendly Entrance Animation Opt-In */
    @keyframes cardFadeSlideUp {
        from {
            opacity: 0;
            transform: translateY(14px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    @media (prefers-reduced-motion: no-preference) {
        .talk-card {
            animation: cardFadeSlideUp 0.4s cubic-bezier(0.22, 1, 0.36, 1) both;
            animation-delay: calc(var(--card-idx, 0) * 40ms);
        }
        .seed-spotlight {
            animation: cardFadeSlideUp 0.35s cubic-bezier(0.22, 1, 0.36, 1) both;
        }
    }

    .section-heading {
        font-size: 1.2rem;
        font-weight: 800;
        color: var(--ink-primary);
        letter-spacing: -0.015em;
        margin: 0.25rem 0 0.75rem 0;
    }

    /* Mini Comparison Cards inside Model Insights */
    .compare-box {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 14px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
</style>
""")


inject_design_system()


# ==============================================================================
# 4. CACHED IN-MEMORY DATA, THUMBNAILS, VIBES & MODEL INGESTION
# ==============================================================================
@st.cache_resource(show_spinner=False)
def load_recommender_system():
    """Loads talks, TED CDN thumbnails, audience reaction vibes, TF-IDF and SVD matrices."""
    data_path = "data/processed/ted_talks_cleaned.csv"
    model_dir = "models"

    if not os.path.exists(data_path):
        st.error(f"Dataset not found at {data_path}. Please verify project paths.")
        st.stop()

    df = pd.read_csv(data_path)
    df["url"] = df["url"].astype(str).str.strip()

    # Extract authentic TED CDN thumbnail artwork URLs from related_talks metadata (96% coverage)
    hero_map = {}
    for raw_rel in df["related_talks"]:
        try:
            rels = ast.literal_eval(str(raw_rel))
            for r in rels:
                t_key = str(r.get("title", "")).strip().lower()
                h_url = str(r.get("hero", "")).strip()
                if t_key and h_url:
                    hero_map[t_key] = h_url
        except Exception:
            pass

    df["thumbnail_url"] = df["title"].apply(lambda t: hero_map.get(str(t).strip().lower(), ""))

    # Extract parsed topic tags
    tags_list = []
    for raw_t in df["tags"]:
        try:
            tags_list.append(set(ast.literal_eval(raw_t)))
        except Exception:
            tags_list.append(set())
    df["parsed_tags"] = tags_list

    # Extract top dominant audience reaction vibes per talk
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

    # Load sparse matrices and compute pairwise similarities
    tfidf_matrix = sparse.load_npz(os.path.join(model_dir, "tfidf_matrix.npz"))
    user_item_matrix = sparse.load_npz(os.path.join(model_dir, "user_item_matrix.npz"))

    sim_content = cosine_similarity(tfidf_matrix, tfidf_matrix)

    svd = TruncatedSVD(n_components=20, random_state=42)
    svd.fit(user_item_matrix)
    item_factors = svd.components_.T
    sim_collab = cosine_similarity(item_factors, item_factors)

    title_to_idx = {str(title).lower().strip(): idx for idx, title in enumerate(df["title"])}
    popular_tags = sorted({tag for tag_set in tags_list for tag in tag_set})
    all_vibes = sorted(list(positive_vibes))

    return df, sim_content, sim_collab, title_to_idx, popular_tags, all_vibes


with st.spinner("Loading recommendation engine..."):
    df, sim_content, sim_collab, title_to_idx, popular_tags, all_vibes = load_recommender_system()


# ==============================================================================
# 5. CORE ENGINE LOGIC & RENDERING HELPERS
# ==============================================================================
def format_views(views: int) -> str:
    """Formats view counts cleanly."""
    if views >= 1_000_000:
        return f"{views / 1e6:.1f}M"
    if views >= 1_000:
        return f"{views / 1e3:.0f}K"
    return f"{views:,}"


def format_duration_clock(seconds_or_min, is_seconds: bool = False) -> str:
    """Formats duration as MM:SS for video thumbnail corner badges."""
    try:
        total_sec = int(float(seconds_or_min) if is_seconds else float(seconds_or_min) * 60)
        mins, secs = divmod(max(0, total_sec), 60)
        return f"{mins}:{secs:02d}"
    except Exception:
        return "12:00"


def parse_tags_list(raw_tags) -> list:
    """Safely parses tag collections into a list."""
    if isinstance(raw_tags, list):
        return raw_tags
    if isinstance(raw_tags, set):
        return sorted(list(raw_tags))
    try:
        return list(ast.literal_eval(str(raw_tags)))
    except Exception:
        return []


def find_matching_talks(query: str, limit: int = 25) -> list:
    """Searches across Titles, Speakers, Events, and Tags."""
    if not query or not str(query).strip():
        return []
    q = str(query).strip().lower()

    title_hits = df[df["title"].str.lower().str.contains(q, na=False, regex=False)]
    speaker_hits = df[df["main_speaker"].str.lower().str.contains(q, na=False, regex=False)]
    tag_hits = df[df["tags"].str.lower().str.contains(q, na=False, regex=False)]
    event_hits = df[df["event"].str.lower().str.contains(q, na=False, regex=False)]

    combined = pd.concat([title_hits, speaker_hits, tag_hits, event_hits]).drop_duplicates(subset=["title"])
    return list(combined["title"].head(limit))


def sort_recommendations(recs: list, sort_by: str) -> list:
    """Orders recommendations cleanly while keeping match metadata."""
    if sort_by == "Most Viewed":
        return sorted(recs, key=lambda r: r.get("views", 0), reverse=True)
    if sort_by == "Shortest First":
        return sorted(recs, key=lambda r: r.get("duration_minutes", 999))
    return recs


def passes_filters(row, duration_filter: str, vibe_filter: str) -> bool:
    """Checks duration and mood/vibe filters uniformly."""
    dur = float(row["duration_minutes"])
    if duration_filter == "Quick (< 10 min)" and dur >= 10:
        return False
    if duration_filter == "Standard (10–18 min)" and not (10 <= dur <= 18):
        return False
    if duration_filter == "Deep Dive (> 18 min)" and dur <= 18:
        return False

    if vibe_filter != "All Moods":
        vibes = row.get("top_vibes", [])
        if vibe_filter not in vibes:
            return False
    return True


def get_hybrid_recommendations(
    query_title: str,
    strategy: str = "Hybrid (Recommended)",
    alpha: float = 0.70,
    top_n: int = 6,
    duration_filter: str = "All Durations",
    vibe_filter: str = "All Moods",
    sort_by: str = "Best Match"
):
    """Generates normalized ranked recommendations with transparent explanations."""
    q = query_title.lower().strip()
    if q not in title_to_idx:
        matches = [t for t in title_to_idx.keys() if q in t]
        if not matches:
            return None, []
        q = matches[0]

    idx = title_to_idx[q]
    query_talk = df.iloc[idx]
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

    if strategy == "Content-Based (TF-IDF)":
        final_scores = s_c_norm
    elif strategy == "Collaborative Filtering (SVD)":
        final_scores = s_cf_norm
    else:
        final_scores = alpha * s_c_norm + (1.0 - alpha) * s_cf_norm

    ranked_indices = np.argsort(final_scores)[::-1]

    results = []
    for candidate_idx in ranked_indices:
        if candidate_idx == idx:
            continue
        row = df.iloc[candidate_idx]
        if not passes_filters(row, duration_filter, vibe_filter):
            continue

        shared_tags = sorted(list(query_tags.intersection(row["parsed_tags"])))
        row_dict = row.to_dict()
        row_dict["match_score"] = float(np.clip(final_scores[candidate_idx], 0.0, 1.0)) * 100.0
        row_dict["shared_tags"] = shared_tags
        if shared_tags:
            matched_str = ", ".join(html.escape(t) for t in shared_tags[:3])
            row_dict["reason_html"] = f"Shares <strong>{len(shared_tags)} core topics</strong>: <em>{matched_str}</em>"
        else:
            row_dict["reason_html"] = "Discovered via <strong>latent viewer affinity</strong> across audience patterns"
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
    """Scores talks by Jaccard tag similarity blended with log-scaled views."""
    if not selected_tags:
        return []
    target_set = set(selected_tags)
    scored = []

    for idx, row in df.iterrows():
        if not passes_filters(row, duration_filter, vibe_filter):
            continue
        overlap = len(target_set.intersection(row["parsed_tags"]))
        if overlap == 0:
            continue
        jaccard = overlap / float(len(target_set.union(row["parsed_tags"])))
        score = jaccard * 0.72 + (np.log1p(row["views"]) / 20.0) * 0.28
        scored.append((idx, score, overlap))

    scored.sort(key=lambda x: x[1], reverse=True)
    results = []
    for idx, score, overlap in scored[:top_n]:
        row_dict = df.iloc[idx].to_dict()
        shared = sorted(list(target_set.intersection(row_dict["parsed_tags"])))
        row_dict["match_score"] = min(99.0, score * 115.0)
        row_dict["shared_tags"] = shared
        row_dict["reason_html"] = f"Matches <strong>{overlap}</strong> of your selected topic tags"
        results.append(row_dict)

    return sort_recommendations(results, sort_by)


def render_featured_hero(query_talk):
    """Renders the active benchmark talk inside a widescreen TED/Netflix spotlight layout."""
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
    tags_html = "".join(f'<span class="tag-normal">{html.escape(str(t))}</span>' for t in tags_raw[:6])

    vibes = query_talk.get("top_vibes", ["Inspiring"])
    vibes_html = "".join(f'<span class="vibe-pill">{html.escape(v)}</span>' for v in vibes)

    if thumb_url:
        poster_media = f'<img src="{html.escape(thumb_url)}" alt="{title_safe}">'
    else:
        poster_media = '<span style="color:#FFFFFF;font-weight:800;font-size:1.2rem;padding:2rem;">TED TALK</span>'

    hero_html = (
        f'<article class="seed-spotlight">'
        f'<a class="seed-poster" href="{url_safe}" target="_blank" rel="noopener noreferrer">'
        f'{poster_media}'
        f'<span class="poster-play-badge">{SVG_PLAY} Watch Talk</span>'
        f'<span class="poster-dur-badge">{dur_clock}</span>'
        f'</a>'
        f'<div>'
        f'<div class="seed-eyebrow-row">'
        f'<span class="seed-eyebrow">{SVG_SPARK} Now Exploring</span>'
        f'<span class="event-chip">{event_safe}</span>'
        f'</div>'
        f'<h2 class="seed-title">{title_safe}</h2>'
        f'<div class="seed-meta">'
        f'<span class="seed-meta-item">{SVG_MIC} <strong>{speaker_safe}</strong>{occ_safe}</span>'
        f'<span class="seed-meta-item">{SVG_EYE} {views_str} views</span>'
        f'<span class="seed-meta-item">{SVG_GLOBE} {langs} languages</span>'
        f'</div>'
        f'<div class="vibe-row">{vibes_html}</div>'
        f'<p class="seed-desc">{desc_safe}</p>'
        f'<div class="tag-row" style="margin-bottom: 1rem;">{tags_html}</div>'
        f'<a class="watch-cta watch-cta-inline" href="{url_safe}" target="_blank" rel="noopener noreferrer">'
        f'{SVG_PLAY} Watch on TED.com</a>'
        f'</div>'
        f'</article>'
    )
    st.html(hero_html)


def render_talk_cards_grid(recs: list, score_label: str = "Match", empty_msg: str = "No talks match the active filters."):
    """Renders real 16:9 thumbnail streaming cards cleanly via st.html (zero Markdown parsing issues)."""
    if not recs:
        st.info(empty_msg)
        return

    cards = []
    for idx, item in enumerate(recs):
        title_safe = html.escape(str(item["title"]))
        speaker_safe = html.escape(str(item["main_speaker"]))
        desc_safe = html.escape(str(item["description"]))
        views_str = format_views(int(item["views"]))
        dur_clock = format_duration_clock(item.get("duration", 0), is_seconds=True)
        url_safe = html.escape(str(item["url"]))
        thumb_url = str(item.get("thumbnail_url", "") or "").strip()
        vibe_safe = html.escape(str(item.get("primary_vibe", "Inspiring")))

        tags_raw = parse_tags_list(item["tags"])
        shared_set = set(item.get("shared_tags", []))
        tag_spans = "".join(
            f'<span class="{"tag-matched" if t in shared_set else "tag-normal"}">{html.escape(str(t))}</span>'
            for t in tags_raw[:4]
        )

        score_badge = f'{item["match_score"]:.1f}% {html.escape(score_label)}' if "match_score" in item else "Saved"
        reason_block = f'<div class="explain-strip">{item["reason_html"]}</div>' if "reason_html" in item else ""

        if thumb_url:
            media_inner = f'<img src="{html.escape(thumb_url)}" alt="{title_safe}" loading="lazy">'
        else:
            fallback_tag = html.escape(str(tags_raw[0])) if tags_raw else "TED Talk"
            media_inner = f'<span class="card-fallback-label">{fallback_tag}</span>'

        card_html = (
            f'<article class="talk-card" style="--card-idx: {idx};">'
            f'<div class="card-media">'
            f'{media_inner}'
            f'<div class="media-top-badges">'
            f'<span class="badge-rank">#{idx + 1}</span>'
            f'<span class="badge-match">{score_badge}</span>'
            f'</div>'
            f'<span class="media-vibe">{vibe_safe}</span>'
            f'<span class="media-duration">{dur_clock}</span>'
            f'</div>'
            f'<div class="card-body">'
            f'<div>'
            f'<h3 class="card-title">{title_safe}</h3>'
            f'<div class="card-meta-line">'
            f'<span class="card-meta-part">{SVG_MIC} {speaker_safe}</span>'
            f'<span class="card-meta-part">{SVG_EYE} {views_str}</span>'
            f'</div>'
            f'</div>'
            f'<p class="card-summary">{desc_safe}</p>'
            f'{reason_block}'
            f'<div>'
            f'<div class="tag-row" style="margin-bottom: 0.85rem;">{tag_spans}</div>'
            f'<a class="watch-cta" href="{url_safe}" target="_blank" rel="noopener noreferrer">{SVG_PLAY} Watch on TED.com</a>'
            f'</div>'
            f'</div>'
            f'</article>'
        )
        cards.append(card_html)

    st.html(f'<section class="talk-grid">{"".join(cards)}</section>')


# ==============================================================================
# 6. SESSION STATE & WIDGET CALLBACKS
# ==============================================================================
if "selected_talk" not in st.session_state:
    st.session_state.selected_talk = "Do schools kill creativity?"
if "watchlist" not in st.session_state:
    st.session_state.watchlist = []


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
    choice = st.session_state.get("pivot_select", "Explore a recommendation...")
    if choice != "Explore a recommendation...":
        st.session_state.selected_talk = choice
        st.session_state.search_bar_input = ""
        st.session_state.pivot_select = "Explore a recommendation..."


def _set_topic_preset_cb(tags_list: list):
    """Applies a curated topic collection cleanly."""
    st.session_state.topic_selection = tags_list


# ==============================================================================
# 7. SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
    st.html("""
        <div style="display:flex; align-items:center; gap:10px; padding-bottom:14px; margin-bottom:14px; border-bottom:1px solid #E2E8F0;">
            <span style="background:#E62B1E; color:#FFFFFF; font-weight:800; font-size:1.15rem; padding:3px 9px; border-radius:6px; letter-spacing:-0.5px;">TED</span>
            <span style="font-size:1.08rem; font-weight:750; color:#0F172A;">Recommender</span>
        </div>
    """)

    st.html("<div style='font-size:0.78rem; font-weight:700; color:#475569; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:4px;'>Engine Strategy</div>")
    strategy = st.radio(
        "Recommendation Strategy",
        options=["Hybrid (Recommended)", "Content-Based (TF-IDF)", "Collaborative Filtering (SVD)"],
        index=0,
        label_visibility="collapsed"
    )

    alpha_val = 0.70
    if strategy == "Hybrid (Recommended)":
        st.html("<div style='margin-top:10px; font-weight:650; font-size:0.84rem; color:#0F172A;'>Content vs. Audience Blend</div>")
        alpha_val = st.slider(
            "Hybrid Alpha",
            min_value=0.0,
            max_value=1.0,
            value=0.70,
            step=0.05,
            label_visibility="collapsed"
        )
        col_c, col_cf = st.columns(2)
        col_c.html(f"<span style='font-size:0.78rem; color:#475569;'>Content: <b>{int(alpha_val * 100)}%</b></span>")
        col_cf.html(f"<span style='font-size:0.78rem; color:#475569;'>Audience: <b>{int((1.0 - alpha_val) * 100)}%</b></span>")

    st.html("<hr style='margin:14px 0; border:none; border-top:1px solid #E2E8F0;'/>")

    st.html("<div style='font-size:0.78rem; font-weight:700; color:#475569; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:4px;'>Refine &amp; Filter</div>")
    top_n_count = st.slider("Results shown", min_value=3, max_value=12, value=6, step=3)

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

    st.html("""
        <div class="sidebar-footer-card">
            <div style="font-size:0.72rem; font-weight:700; color:#64748B; text-transform:uppercase; letter-spacing:0.6px; margin-bottom:3px;">
                Infosys Springboard
            </div>
            <div style="font-size:0.84rem; font-weight:750; color:#0F172A; margin-bottom:3px;">
                AI/ML Internship Project
            </div>
            <div style="font-size:0.8rem; font-weight:600; color:#475569;">
                Developer: <b style="color:#E62B1E;">Shaheed Shaik</b>
            </div>
        </div>
    """)


# ==============================================================================
# 8. EDITORIAL APPLICATION HEADER
# ==============================================================================
st.html(f"""
    <header class="app-hero">
        <div class="brand-lockup">
            <span class="ted-badge">TED</span>
            <div>
                <h1 class="brand-title">Talks Discovery Engine</h1>
                <p class="brand-subtitle">Hybrid NLP &amp; Matrix Factorization Personalized Streaming Guide</p>
            </div>
        </div>
        <div class="header-meta-pills">
            <span class="meta-pill">{len(df):,} Curated Talks</span>
            <span class="meta-pill">{len(popular_tags):,} Topic Tags</span>
        </div>
    </header>
""")


# ==============================================================================
# 9. NAVIGATION TABS
# ==============================================================================
watchlist_count = len(st.session_state.watchlist)
tab_discover, tab_topics, tab_watchlist, tab_insights = st.tabs([
    "Discover Talks",
    "Topic Collections & Moods",
    f"Saved Watchlist ({watchlist_count})",
    "Model Insights"
])


# ------------------------------------------------------------------------------
# TAB 1: DISCOVER TALKS
# ------------------------------------------------------------------------------
with tab_discover:
    col_search, col_shuffle = st.columns([4.5, 1])

    with col_search:
        search_val = st.text_input(
            "Search talks",
            placeholder="Search by talk title, speaker, topic, or TED event (e.g., Ken Robinson, neuroscience, TED2015)...",
            label_visibility="collapsed",
            key="search_bar_input"
        )

    with col_shuffle:
        st.button("Surprise Me", type="primary", width="stretch", on_click=_shuffle_talk_cb)

    # Smart Multi-Field Search Results
    query_str = search_val.strip() if search_val else ""
    if query_str:
        matched_talks = find_matching_talks(query_str, limit=20)
        if matched_talks:
            if len(matched_talks) == 1:
                if st.session_state.selected_talk != matched_talks[0]:
                    st.session_state.selected_talk = matched_talks[0]
                    st.rerun()
            else:
                sel_idx = matched_talks.index(st.session_state.selected_talk) if st.session_state.selected_talk in matched_talks else 0
                chosen_match = st.selectbox(
                    f"Found {len(matched_talks)} talks matching \"{query_str}\":",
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
            st.info(f"No talks matched \"{query_str}\". Try searching another speaker, event, or pick one below.")

    # Quick Featured Talks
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

    # Compute Hybrid Recommendations
    query_talk, recs = get_hybrid_recommendations(
        query_title=st.session_state.selected_talk,
        strategy=strategy,
        alpha=alpha_val,
        top_n=top_n_count,
        duration_filter=duration_choice,
        vibe_filter=vibe_choice,
        sort_by=sort_choice
    )

    if query_talk is not None:
        render_featured_hero(query_talk)

        # Spoken Transcript Opening Preview
        raw_transcript = str(query_talk.get("transcript", "") or "").strip()
        if raw_transcript and raw_transcript.lower() != "nan":
            word_count = int(query_talk.get("transcript_word_count", len(raw_transcript.split())) or 0)
            with st.expander(f"Read Spoken Transcript Excerpt ({word_count:,} words)"):
                st.write(raw_transcript[:950] + ("..." if len(raw_transcript) > 950 else ""))

        # Recommended Section Toolbar
        current_title = str(query_talk["title"])
        is_saved = current_title in st.session_state.watchlist
        col_head, col_save, col_pivot = st.columns([3.2, 1.3, 1.6])
        with col_head:
            st.html(f"<div class='section-heading'>Recommended Next ({len(recs)})</div>")
        with col_save:
            btn_label = "Saved to Watchlist ✓" if is_saved else "+ Save Talk"
            if st.button(btn_label, key="toggle_watchlist_btn", width="stretch"):
                if is_saved:
                    st.session_state.watchlist.remove(current_title)
                else:
                    st.session_state.watchlist.append(current_title)
                st.rerun()
        with col_pivot:
            if recs:
                pivot_options = ["Explore a recommendation..."] + [r["title"] for r in recs]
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
            empty_msg="No recommendations match the current mood/duration filter. Try selecting 'All Moods' or 'All Durations' in the sidebar."
        )


# ------------------------------------------------------------------------------
# TAB 2: TOPIC COLLECTIONS & MOODS
# ------------------------------------------------------------------------------
with tab_topics:
    st.html("<div class='section-heading'>Explore Curated Collections &amp; Topics</div>")

    curated_collections = {
        "AI & Future Tech": ["technology", "AI", "robots", "future"],
        "Mind & Psychology": ["psychology", "brain", "happiness", "mental health"],
        "Design & Creativity": ["creativity", "design", "art", "innovation"],
        "Leadership & Growth": ["leadership", "motivation", "success", "business"],
    }

    if "topic_selection" not in st.session_state:
        st.session_state.topic_selection = ["creativity", "education"]

    preset_cols = st.columns(len(curated_collections))
    for i, (preset_name, preset_tags) in enumerate(curated_collections.items()):
        valid_preset = [t for t in preset_tags if t in popular_tags]
        with preset_cols[i]:
            st.button(preset_name, key=f"preset_{i}", width="stretch", on_click=_set_topic_preset_cb, args=(valid_preset,))

    selected_tags = st.multiselect(
        "Customize topics",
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
            empty_msg="No talks matched those topics under the active sidebar filters."
        )
    else:
        st.info("Select a curated collection or pick topic tags above to discover talks.")


# ------------------------------------------------------------------------------
# TAB 3: SAVED WATCHLIST
# ------------------------------------------------------------------------------
with tab_watchlist:
    col_wl_title, col_wl_export, col_wl_clear = st.columns([3.4, 1.1, 0.9])
    with col_wl_title:
        st.html("<div class='section-heading'>Your Personal Watchlist</div>")

    saved_items = []
    for saved_title in st.session_state.watchlist:
        match_rows = df[df["title"] == saved_title]
        if not match_rows.empty:
            saved_items.append(match_rows.iloc[0].to_dict())

    with col_wl_export:
        if saved_items:
            export_df = pd.DataFrame(saved_items)[["title", "main_speaker", "duration_minutes", "views", "url"]]
            st.download_button(
                "Export CSV",
                data=export_df.to_csv(index=False).encode("utf-8"),
                file_name="ted_watchlist.csv",
                mime="text/csv",
                width="stretch"
            )
    with col_wl_clear:
        if saved_items and st.button("Clear All", width="stretch"):
            st.session_state.watchlist = []
            st.rerun()

    if saved_items:
        render_talk_cards_grid(saved_items, score_label="Saved")
    else:
        st.info("Your watchlist is empty. Click '+ Save Talk' under any featured talk in 'Discover Talks' to save it here.")


# ------------------------------------------------------------------------------
# TAB 4: MODEL INSIGHTS & LIVE STRATEGY COMPARISON
# ------------------------------------------------------------------------------
with tab_insights:
    st.html("<div class='section-heading'>Live Strategy Comparison for Current Talk</div>")
    st.caption(f"Comparing top 3 recommendations for \"{st.session_state.selected_talk}\" across all three ML architectures:")

    col_m1, col_m2, col_m3 = st.columns(3)
    compare_models = [
        ("Content-Based (TF-IDF)", col_m1, "Strictly matches transcripts & tags"),
        ("Collaborative Filtering (SVD)", col_m2, "Latent audience co-rating patterns"),
        ("Hybrid Engine (α = 0.70)", col_m3, "Balanced accuracy + serendipity")
    ]
    for model_name, col_target, subtitle in compare_models:
        _, comp_recs = get_hybrid_recommendations(
            query_title=st.session_state.selected_talk,
            strategy=model_name,
            alpha=0.70,
            top_n=3,
            duration_filter="All Durations",
            vibe_filter="All Moods",
            sort_by="Best Match"
        )
        with col_target:
            rows_html = "".join(
                f"<li style='margin-bottom:6px; font-size:0.84rem;'><strong>{html.escape(r['title'])}</strong><br><span style='color:#64748B; font-size:0.78rem;'>{html.escape(r['main_speaker'])} · {r['match_score']:.1f}%</span></li>"
                for r in comp_recs
            )
            st.html(
                f'<div class="compare-box">'
                f'<div style="font-weight:750; font-size:0.95rem; color:#0F172A; margin-bottom:2px;">{html.escape(model_name)}</div>'
                f'<div style="font-size:0.78rem; color:#64748B; margin-bottom:10px;">{subtitle}</div>'
                f'<ol style="padding-left:18px; margin:0;">{rows_html}</ol>'
                f'</div>'
            )

    st.html("<hr style='margin:1.5rem 0; border:none; border-top:1px solid #E2E8F0;'/>")
    st.html("<div class='section-heading'>Offline Ranking Quality Benchmarks (257 Validated Queries)</div>")

    benchmark_data = {
        "Model Strategy": [
            "Random Baseline",
            "Collaborative Filtering (SVD, k=20)",
            "Content-Based (TF-IDF Cosine)",
            "Hybrid Recommender (α = 0.70) [Production]"
        ],
        "Precision@5": ["0.0389", "0.0389", "0.4296", "0.4156"],
        "Recall@10": ["0.0046", "0.0057", "0.0797", "0.0701"],
        "NDCG@10": ["0.0395", "0.0361", "0.4237", "0.4039"],
        "MAP@10": ["0.0141", "0.0122", "0.2969", "0.2821"],
        "Diversity (ILD)": ["0.9492", "0.9489", "0.8871", "0.8925"],
        "Catalog Coverage": ["63.33%", "62.75%", "57.22%", "57.57%"]
    }
    st.dataframe(pd.DataFrame(benchmark_data), width="stretch", hide_index=True)

    st.html("<hr style='margin:1.5rem 0; border:none; border-top:1px solid #E2E8F0;'/>")

    col_fig1, col_fig2 = st.columns(2)
    with col_fig1:
        if os.path.exists("docs/figures/11_evaluation_metrics_comparison.png"):
            st.image("docs/figures/11_evaluation_metrics_comparison.png", caption="Figure 11: Ranking Quality Benchmark Comparison", width="stretch")
        if os.path.exists("docs/figures/13_hybrid_alpha_sensitivity.png"):
            st.image("docs/figures/13_hybrid_alpha_sensitivity.png", caption="Figure 13: Alpha Weight Sensitivity Analysis", width="stretch")

    with col_fig2:
        if os.path.exists("docs/figures/12_ndcg_precision_curve.png"):
            st.image("docs/figures/12_ndcg_precision_curve.png", caption="Figure 12: Precision@10 vs. Recall@10 Frontier", width="stretch")
        if os.path.exists("docs/figures/14_model_tradeoff_radar.png"):
            st.image("docs/figures/14_model_tradeoff_radar.png", caption="Figure 14: Multi-Dimensional Trade-Off Radar", width="stretch")
