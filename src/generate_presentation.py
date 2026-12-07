"""
Personalized TED Talks Recommendation System Using Machine Learning — Executive 8-Slide Presentation
Infosys Springboard Internship Program
Developer: Shaheed Shaik
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE


# ---------------------------------------------------------------------------
# Color Palette (Editorial TED Light + Executive Charcoal Accent)
# ---------------------------------------------------------------------------
TED_RED = RGBColor(0xE6, 0x2B, 0x1E)
TED_RED_DARK = RGBColor(0xB9, 0x1C, 0x1C)
CHARCOAL = RGBColor(0x11, 0x18, 0x27)
SLATE_DARK = RGBColor(0x1F, 0x29, 0x37)
SLATE_BODY = RGBColor(0x4B, 0x55, 0x63)
SLATE_MUTED = RGBColor(0x6B, 0x72, 0x80)
BORDER_GRAY = RGBColor(0xE2, 0xE8, 0xF0)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
BG_RED_TINT = RGBColor(0xFE, 0xF2, 0xF2)
BG_BLUE_TINT = RGBColor(0xEF, 0xF6, 0xFF)
BG_GREEN_TINT = RGBColor(0xF0, 0xFD, 0xF4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE_ACCENT = RGBColor(0x1D, 0x4E, 0xD8)
GREEN_ACCENT = RGBColor(0x15, 0x80, 0x3D)
AMBER_ACCENT = RGBColor(0xB4, 0x53, 0x09)

FONT_MAIN = "DejaVu Sans"


# ---------------------------------------------------------------------------
# Custom Diagram Generators (300 DPI Matplotlib Vector-Style Diagrams)
# ---------------------------------------------------------------------------
def _draw_box(ax, x, y, w, h, title, subtitle, fc="#FFFFFF", ec="#CBD5E1",
              title_color="#111827", sub_color="#4B5563", lw=1.6, badge=None,
              badge_fc="#E62B1E", title_fs=11.5, sub_fs=9.0):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.015,rounding_size=0.025",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2
    )
    ax.add_patch(box)
    if badge:
        bw = 0.055
        bh = 0.055
        bx = x + 0.018
        by = y + h - bh - 0.018
        b = FancyBboxPatch(
            (bx, by), bw, bh,
            boxstyle="round,pad=0.005,rounding_size=0.015",
            facecolor=badge_fc, edgecolor="none", zorder=3
        )
        ax.add_patch(b)
        ax.text(bx + bw / 2, by + bh / 2, badge, ha="center", va="center",
                fontsize=10, fontweight="bold", color="#FFFFFF", zorder=4)
        ax.text(bx + bw + 0.02, by + bh / 2, title, ha="left", va="center",
                fontsize=title_fs, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + 0.025, y + h - 0.095, subtitle, ha="left", va="top",
                fontsize=sub_fs, color=sub_color, linespacing=1.35, zorder=4)
    else:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                fontsize=title_fs, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=sub_fs, color=sub_color, linespacing=1.3, zorder=4)


def _draw_arrow(ax, x1, y1, x2, y2, color="#64748B", lw=1.8):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4.5",
        color=color, linewidth=lw, zorder=5
    )
    ax.add_patch(arr)


def generate_architecture_diagram(out_path: str):
    """Generates a clean 4-tier layered system architecture diagram."""
    fig, ax = plt.subplots(figsize=(9.5, 6.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    tiers = [
        {
            "y": 0.77, "h": 0.19, "label": "LAYER 4\nPRESENTATION",
            "bg": "#FEF2F2", "ec": "#FCA5A5", "tag_fc": "#E62B1E",
            "boxes": [
                ("Editorial 4-Tab Streamlit UI", "Home  |  Recommended  |  Categories  |  Watchlist Folders", 0.21, 0.42),
                ("Interactive Controls & Media", "Sidebar Controls  •  16:9 Cards\nLive TED Links  •  CSV Export", 0.65, 0.31),
            ]
        },
        {
            "y": 0.53, "h": 0.19, "label": "LAYER 3\nRANKING & FILTER",
            "bg": "#EFF6FF", "ec": "#93C5FD", "tag_fc": "#1D4ED8",
            "boxes": [
                ("Hybrid α Score Blending", "Score = α · Content_Norm + (1 - α) · SVD_Norm", 0.22, 0.36),
                ("Semantic & Multi-Filter", "Mood Profile • Duration • Sort • Fallback", 0.60, 0.37),
            ]
        },
        {
            "y": 0.29, "h": 0.19, "label": "LAYER 2\nML INFERENCE",
            "bg": "#F0FDF4", "ec": "#86EFAC", "tag_fc": "#15803D",
            "boxes": [
                ("Content-Based Engine", "TF-IDF (2,550 × 5,000)\n1-2 N-Grams + Cosine Sim", 0.22, 0.36),
                ("Collaborative Engine", "TruncatedSVD (k = 20)\n1,000 Users × 2,550 Talks", 0.60, 0.37),
            ]
        },
        {
            "y": 0.05, "h": 0.19, "label": "LAYER 1\nDATA & STORAGE",
            "bg": "#F8FAFC", "ec": "#CBD5E1", "tag_fc": "#111827",
            "boxes": [
                ("Slim App Catalog", "app_catalog.csv (5.84 MB)\n2,550 Talks • 96% Thumbnails", 0.22, 0.36),
                ("Sparse CSR Artifacts", "tfidf_matrix.npz & user_item.npz\n@st.cache_resource Cached", 0.60, 0.37),
            ]
        },
    ]

    for t in tiers:
        y, h = t["y"], t["h"]
        container = FancyBboxPatch(
            (0.02, y), 0.96, h,
            boxstyle="round,pad=0.008,rounding_size=0.02",
            facecolor=t["bg"], edgecolor=t["ec"], linewidth=1.4, zorder=1
        )
        ax.add_patch(container)

        tag = FancyBboxPatch(
            (0.035, y + 0.025), 0.155, h - 0.05,
            boxstyle="round,pad=0.005,rounding_size=0.015",
            facecolor=t["tag_fc"], edgecolor="none", zorder=2
        )
        ax.add_patch(tag)
        ax.text(0.035 + 0.155 / 2, y + h / 2, t["label"], ha="center", va="center",
                fontsize=9.5, fontweight="bold", color="#FFFFFF", linespacing=1.35, zorder=3)

        for title, sub, bx, bw in t["boxes"]:
            _draw_box(ax, bx, y + 0.025, bw, h - 0.05, title, sub,
                      fc="#FFFFFF", ec=t["ec"], lw=1.2, title_fs=10.5, sub_fs=8.5)

    # Vertical bidirectional / upward data flow arrows between layers
    for y_bot in [0.24, 0.48, 0.72]:
        _draw_arrow(ax, 0.40, y_bot, 0.40, y_bot + 0.05, color="#334155", lw=2.0)
        _draw_arrow(ax, 0.78, y_bot, 0.78, y_bot + 0.05, color="#334155", lw=2.0)

    plt.tight_layout(pad=0.2)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)


def generate_flow_diagram(out_path: str):
    """Generates a clean 5-stage runtime pipeline flowchart."""
    fig, ax = plt.subplots(figsize=(9.5, 6.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # 5 clean sequential horizontal stages arranged in a clean S-flow (Top 3 left->right, Bottom 2 right->left or clean vertical/grid)
    # Using a crisp 5-step staggered two-row pipeline for high readability:
    # Row 1 (y=0.56..0.92): Step 1 -> Step 2 -> Step 3
    # Row 2 (y=0.08..0.44): Step 5 <- Step 4 (connected clearly from Step 3 down to Step 4)

    _draw_box(
        ax, 0.03, 0.57, 0.28, 0.35,
        title="User Intent Input",
        subtitle="• Talk title or speaker query\n• Natural language phrase\n• Category / 416 topic tags\n• Random 'Surprise Me'",
        fc="#F8FAFC", ec="#CBD5E1", badge="1", badge_fc="#111827",
        title_fs=11.0, sub_fs=8.8
    )

    _draw_box(
        ax, 0.36, 0.57, 0.28, 0.35,
        title="Query Resolution",
        subtitle="• Exact / substring talk lookup\n• If unseen text: fit onto\n  5,000-term TF-IDF space\n• Compute sparse cosine sim",
        fc="#EFF6FF", ec="#93C5FD", badge="2", badge_fc="#1D4ED8",
        title_fs=11.0, sub_fs=8.8
    )

    _draw_box(
        ax, 0.69, 0.57, 0.28, 0.35,
        title="Hybrid Score Fusion",
        subtitle="• Min-max normalize scores\n• Blend Content & SVD (k=20)\n• Adjustable α slider (0.0–1.0)\n• Default α = 0.70 optimal",
        fc="#FEF2F2", ec="#FCA5A5", badge="3", badge_fc="#E62B1E",
        title_fs=11.0, sub_fs=8.8
    )

    _draw_box(
        ax, 0.53, 0.09, 0.44, 0.35,
        title="Refinement & Editorial Filtering",
        subtitle="• Exclude source talk from results\n• Audience Mood filter (Inspiring, Informative, Funny...)\n• Runtime bracket (<10m, 10–18m, 18m+) & Sort order\n• Rank top-N candidate talks deterministically",
        fc="#F0FDF4", ec="#86EFAC", badge="4", badge_fc="#15803D",
        title_fs=11.0, sub_fs=8.8
    )

    _draw_box(
        ax, 0.03, 0.09, 0.44, 0.35,
        title="Card Render & Watchlist Actions",
        subtitle="• 16:9 TED CDN thumbnail cards with Match % badge\n• Featured Spotlight & 'Explore Recommendation' pivot\n• Save talks into custom named Watchlist Folders\n• Export curated playlist as clean CSV file",
        fc="#F8FAFC", ec="#CBD5E1", badge="5", badge_fc="#E62B1E",
        title_fs=11.0, sub_fs=8.8
    )

    # Arrows: 1 -> 2 -> 3 -> down to 4 -> 5
    _draw_arrow(ax, 0.315, 0.745, 0.355, 0.745, color="#111827", lw=2.2)
    _draw_arrow(ax, 0.645, 0.745, 0.685, 0.745, color="#111827", lw=2.2)
    _draw_arrow(ax, 0.83, 0.56, 0.83, 0.45, color="#15803D", lw=2.2)
    _draw_arrow(ax, 0.525, 0.265, 0.475, 0.265, color="#E62B1E", lw=2.2)

    plt.tight_layout(pad=0.2)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)


# ---------------------------------------------------------------------------
# PowerPoint Helper Utilities
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color=None, line_color=None,
             line_width=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if rounded:
        shape.adjustments[0] = 0.04
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    if width < 0.15 or height < 0.15:
        shape.shadow.inherit = False
    return shape


def add_textbox(slide, left, top, width, height, text="", font_size=13,
                bold=False, italic=False, color=CHARCOAL, align=PP_ALIGN.LEFT,
                valign=MSO_ANCHOR.TOP, line_spacing=1.2):
    tb = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = FONT_MAIN
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return tb


def add_bullet_list(slide, left, top, width, height, items, font_size=12.5,
                    color=SLATE_BODY, lead_color=CHARCOAL, space_after=7):
    """items: list of (bold_prefix, rest_of_text) tuples."""
    tb = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    for idx, (prefix, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.22

        r_dot = p.add_run()
        r_dot.text = "▪  "
        r_dot.font.name = FONT_MAIN
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = TED_RED

        if prefix:
            r_pre = p.add_run()
            r_pre.text = prefix + " "
            r_pre.font.name = FONT_MAIN
            r_pre.font.size = Pt(font_size)
            r_pre.font.bold = True
            r_pre.font.color.rgb = lead_color

        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = FONT_MAIN
        r_body.font.size = Pt(font_size)
        r_body.font.color.rgb = color
    return tb


def add_picture_fit(slide, img_path, box_left, box_top, box_w, box_h):
    """Centers an image cleanly inside a bounding box preserving exact aspect ratio."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    img_ratio = iw / ih
    box_ratio = box_w / box_h

    if img_ratio > box_ratio:
        w = box_w
        h = box_w / img_ratio
        left = box_left
        top = box_top + (box_h - h) / 2
    else:
        h = box_h
        w = box_h * img_ratio
        top = box_top
        left = box_left + (box_w - w) / 2

    slide.shapes.add_picture(
        img_path, Inches(left), Inches(top), Inches(w), Inches(h)
    )


def add_slide_chrome(slide, eyebrow, title, slide_num, total_slides=9):
    """Applies clean editorial header bar, category eyebrow, title, and footer."""
    set_slide_bg(slide, WHITE)
    # Top thin TED red bar
    add_rect(slide, 0, 0, 13.333, 0.07, fill_color=TED_RED)

    # Eyebrow label
    add_textbox(
        slide, 0.55, 0.22, 10.0, 0.25,
        text=eyebrow.upper(), font_size=10, bold=True, color=TED_RED
    )
    # Main slide title
    add_textbox(
        slide, 0.55, 0.45, 11.5, 0.50,
        text=title, font_size=24, bold=True, color=CHARCOAL
    )
    # Subtle divider under header
    add_rect(slide, 0.55, 1.02, 12.23, 0.015, fill_color=BORDER_GRAY)

    # Footer bar
    add_rect(slide, 0.55, 7.05, 12.23, 0.012, fill_color=BORDER_GRAY)
    add_textbox(
        slide, 0.55, 7.12, 9.6, 0.25,
        text="Personalized TED Talks Recommendation System Using ML  |  Infosys Springboard  |  Shaheed Shaik",
        font_size=9.5, color=SLATE_MUTED
    )
    add_textbox(
        slide, 11.2, 7.12, 1.58, 0.25,
        text=f"{slide_num:02d} / {total_slides:02d}",
        font_size=9.5, bold=True, color=CHARCOAL, align=PP_ALIGN.RIGHT
    )


# ---------------------------------------------------------------------------
# Slide Builders (1 through 8)
# ---------------------------------------------------------------------------
def build_slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, CHARCOAL)

    # Left vertical TED Red accent stripe
    add_rect(slide, 0, 0, 0.22, 7.5, fill_color=TED_RED)

    # Top Program Main Heading: Infosys Springboard
    add_textbox(
        slide, 0.85, 0.56, 11.4, 0.70,
        text="Infosys Springboard",
        font_size=36, bold=True, color=WHITE
    )
    add_textbox(
        slide, 0.85, 1.24, 6.5, 0.30,
        text="INTERNSHIP PROGRAM  •  PROJECT SHOWCASE",
        font_size=11.5, bold=True, color=TED_RED
    )
    add_rect(slide, 0.85, 1.58, 11.6, 0.02, fill_color=RGBColor(0x37, 0x41, 0x51))

    # Project Heading Row: [TED] + Full Official Project Title
    add_rect(slide, 0.85, 1.92, 1.05, 0.56, fill_color=TED_RED, rounded=True)
    add_textbox(
        slide, 0.85, 1.92, 1.05, 0.56,
        text="TED", font_size=21, bold=True, color=WHITE,
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )
    add_textbox(
        slide, 2.08, 1.80, 10.35, 1.02,
        text="Personalized TED Talks Recommendation\nSystem Using Machine Learning",
        font_size=28, bold=True, color=WHITE, line_spacing=1.18
    )
    add_textbox(
        slide, 0.85, 2.94, 11.4, 0.82,
        text="Hybrid NLP Content Filtering, Collaborative SVD, and Live Audience Mood Curation\npackaged into an Interactive Editorial Web Application.",
        font_size=15.5, color=RGBColor(0xD1, 0xD5, 0xDB), line_spacing=1.35
    )

    # Subtle red horizontal rule
    add_rect(slide, 0.85, 3.92, 2.4, 0.05, fill_color=TED_RED)

    # 4 KPI Stat Cards along middle-bottom
    kpis = [
        ("2,550", "Indexed TED Talks"),
        ("416", "Unique Topic Tags"),
        ("96%", "HD Thumbnail Coverage"),
        ("41.56%", "Hybrid Precision@5"),
    ]
    for i, (val, lbl) in enumerate(kpis):
        cx = 0.85 + i * 2.95
        add_rect(
            slide, cx, 4.45, 2.70, 1.18,
            fill_color=RGBColor(0x1F, 0x29, 0x37),
            line_color=RGBColor(0x37, 0x41, 0x51), line_width=1.0, rounded=True
        )
        add_rect(slide, cx + 0.18, 4.62, 0.45, 0.04, fill_color=TED_RED)
        add_textbox(slide, cx + 0.18, 4.72, 2.34, 0.48, text=val, font_size=24, bold=True, color=WHITE)
        add_textbox(slide, cx + 0.18, 5.20, 2.34, 0.30, text=lbl, font_size=11.5, color=RGBColor(0x9C, 0xA3, 0xAF))

    # Bottom Attribution Strip
    add_rect(slide, 0.85, 6.20, 11.6, 0.78, fill_color=RGBColor(0x0B, 0x11, 0x1E),
             line_color=RGBColor(0x37, 0x41, 0x51), line_width=1.0, rounded=True)
    add_textbox(
        slide, 1.10, 6.32, 6.0, 0.54,
        text="Developer: Shaheed Shaik\nInfosys Springboard Internship Program",
        font_size=12.5, bold=True, color=WHITE, line_spacing=1.3
    )
    add_textbox(
        slide, 6.20, 6.32, 6.00, 0.54,
        text="Architecture: Python  •  Scikit-Learn  •  SciPy  •  Streamlit\nEvaluated over 257 Verified Queries  •  15/15 QA Tests Passing",
        font_size=11.0, color=RGBColor(0x9C, 0xA3, 0xAF), align=PP_ALIGN.RIGHT, line_spacing=1.3
    )


def build_slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_chrome(slide, "Context & Motivation", "Problem Statement & Proposed Solution", 2)

    # Left Card: Problem Statement
    add_rect(slide, 0.55, 1.25, 5.95, 5.50, fill_color=BG_LIGHT, line_color=BORDER_GRAY, rounded=True)
    add_rect(slide, 0.55, 1.25, 5.95, 0.10, fill_color=TED_RED)
    add_textbox(slide, 0.80, 1.48, 5.4, 0.40, text="The Challenge: Discovery Friction",
                font_size=17, bold=True, color=CHARCOAL)
    add_textbox(slide, 0.80, 1.88, 5.45, 0.42,
                text="Static video catalogs struggle to connect listeners with relevant ideas across thousands of talks.",
                font_size=11.5, italic=True, color=SLATE_MUTED)
    add_bullet_list(
        slide, 0.80, 2.42, 5.45, 4.10,
        items=[
            ("Archive Overload:", "Navigating 2,550 talks spanning 416 overlapping topics leads to choice fatigue."),
            ("Keyword Blindness:", "Exact title matching fails natural-language queries (e.g., searching 'staying resilient' misses talks tagged 'grit')."),
            ("Collaborative Sparsity:", "Interaction data is 99.30% sparse, causing pure collaborative filtering to fail on cold-start topics."),
            ("Missing Context Filters:", "Conventional lists ignore talk duration budgets and emotional tone (Inspiring vs. Informative vs. Funny)."),
            ("No Personal Curation:", "Viewers lack lightweight watchlists to organize research playlists and export findings."),
        ],
        font_size=12.5, space_after=11
    )

    # Right Card: Proposed Solution
    add_rect(slide, 6.83, 1.25, 5.95, 5.50, fill_color=WHITE, line_color=BORDER_GRAY, line_width=1.2, rounded=True)
    add_rect(slide, 6.83, 1.25, 5.95, 0.10, fill_color=CHARCOAL)
    add_textbox(slide, 7.08, 1.48, 5.4, 0.40, text="Proposed Solution: Hybrid Intelligence",
                font_size=17, bold=True, color=CHARCOAL)
    add_textbox(slide, 7.08, 1.88, 5.45, 0.42,
                text="A multi-signal recommender combining semantic text understanding, latent user factors, and editorial UX.",
                font_size=11.5, italic=True, color=SLATE_MUTED)
    add_bullet_list(
        slide, 7.08, 2.42, 5.45, 4.10,
        items=[
            ("Hybrid ML Ranking:", "Blends TF-IDF cosine similarity and TruncatedSVD (k=20) with a user-tunable α balance (default α = 0.70)."),
            ("Semantic Fallback Search:", "Projects unseen free-text phrases directly into the 5,000-dimension TF-IDF feature space."),
            ("8 Curated Categories & 416 Tags:", "Maps 416 granular tags into 8 intuitive domains with multi-topic relevance scoring."),
            ("Mood & Runtime Precision:", "Filters recommendations by dominant audience rating profile and exact viewing duration brackets."),
            ("Watchlist Folders & CSV Export:", "Organizes saved talks into custom named folders ready for instant CSV download."),
        ],
        font_size=12.5, space_after=11
    )


def build_slide_3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_chrome(slide, "Product Capabilities", "What the Application Does: Features & Live Interface", 3)

    # Top 4 Feature Pills
    pills = [
        ("Smart Search & Surprise Me", "Instant lookup, quick-pick pills & TF-IDF semantic fallback"),
        ("Tunable Hybrid Engine", "Switch Smart Blend, Topic Match, or Audience Favorites (α)"),
        ("Categories & 416 Topics", "8 broad domains + multi-select topic relevance explorer"),
        ("Watchlist Folders & CSV", "Custom collections, multi-folder save & 1-click export"),
    ]
    for i, (ptitle, psub) in enumerate(pills):
        px = 0.55 + i * 3.12
        add_rect(slide, px, 1.18, 2.95, 0.92, fill_color=BG_LIGHT, line_color=BORDER_GRAY, rounded=True)
        add_rect(slide, px, 1.18, 0.08, 0.92, fill_color=TED_RED)
        add_textbox(slide, px + 0.16, 1.24, 2.70, 0.28, text=ptitle, font_size=11.5, bold=True, color=CHARCOAL)
        add_textbox(slide, px + 0.16, 1.52, 2.70, 0.50, text=psub, font_size=9.5, color=SLATE_BODY)

    # Left Live Screenshot Frame: Home UI
    add_rect(slide, 0.55, 2.26, 6.10, 4.62, fill_color=BG_LIGHT, line_color=BORDER_GRAY, rounded=True)
    add_textbox(slide, 0.72, 2.34, 5.75, 0.28,
                text="LIVE UI  |  HOME FEED, SPOTLIGHT & SIDEBAR CONTROLS",
                font_size=10, bold=True, color=TED_RED)
    add_picture_fit(slide, "docs/figures/15_app_home_ui.png", 0.72, 2.66, 5.76, 3.60)
    add_textbox(slide, 0.72, 6.32, 5.76, 0.48,
                text="Features Match Style selector, Topic vs. Audience α slider, Spotlight talk card, 16:9 TED thumbnails, mood/duration filters, and folder save bar.",
                font_size=9.5, color=SLATE_BODY)

    # Right Live Screenshot Frame: Categories UI
    add_rect(slide, 6.83, 2.26, 5.95, 4.62, fill_color=BG_LIGHT, line_color=BORDER_GRAY, rounded=True)
    add_textbox(slide, 7.00, 2.34, 5.60, 0.28,
                text="LIVE UI  |  CATEGORIES & MULTI-TOPIC EXPLORER",
                font_size=10, bold=True, color=BLUE_ACCENT)
    add_picture_fit(slide, "docs/figures/16_app_categories_ui.png", 7.00, 2.66, 5.60, 3.60)
    add_textbox(slide, 7.00, 6.32, 5.60, 0.48,
                text="8 curated domain pills populate multi-select topic filters across all 416 TED tags, ranking results by topic overlap count and view popularity.",
                font_size=9.5, color=SLATE_BODY)


def build_slide_4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_chrome(slide, "Technical Design", "System Architecture & Memory-Efficient Serving", 4)

    # Left: Architecture Diagram Frame
    add_rect(slide, 0.55, 1.22, 7.80, 5.62, fill_color=WHITE, line_color=BORDER_GRAY, rounded=True)
    add_picture_fit(slide, "docs/figures/17_system_architecture_diagram.png", 0.68, 1.32, 7.54, 5.42)

    # Right: 3 Engineering Highlights Cards
    highlights = [
        (
            "Sparse Cloud-Ready Storage",
            TED_RED,
            "Compressed .npz CSR matrices (tfidf_matrix & user_item) plus a slim 5.84 MB app_catalog.csv replace raw pickle blobs, keeping cloud RAM footprint minimal."
        ),
        (
            "Single-Load Resource Caching",
            BLUE_ACCENT,
            "@st.cache_resource loads the catalog, vectorizer, and TruncatedSVD (k=20) once per runtime process, enabling sub-50ms recommendation queries."
        ),
        (
            "XSS-Safe Editorial Card Engine",
            CHARCOAL,
            "All speaker metadata, titles, and URLs are sanitized via html.escape before rendering responsive 16:9 TED CDN cards with deterministic sorting."
        ),
    ]

    for idx, (htitle, hcolor, hbody) in enumerate(highlights):
        hy = 1.22 + idx * 1.92
        add_rect(slide, 8.55, hy, 4.23, 1.76, fill_color=BG_LIGHT, line_color=BORDER_GRAY, rounded=True)
        add_rect(slide, 8.55, hy, 0.09, 1.76, fill_color=hcolor)
        add_textbox(slide, 8.76, hy + 0.14, 3.85, 0.34, text=htitle, font_size=13.5, bold=True, color=CHARCOAL)
        add_textbox(slide, 8.76, hy + 0.52, 3.85, 1.12, text=hbody, font_size=11.0, color=SLATE_BODY, line_spacing=1.28)


def build_slide_5(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_chrome(slide, "Runtime Pipeline", "End-to-End Application Flow", 5)

    # Left: Flow Diagram Frame
    add_rect(slide, 0.55, 1.22, 8.15, 5.62, fill_color=WHITE, line_color=BORDER_GRAY, rounded=True)
    add_picture_fit(slide, "docs/figures/18_application_flow_diagram.png", 0.68, 1.32, 7.89, 5.42)

    # Right: Query Paths Summary Panel
    add_rect(slide, 8.90, 1.22, 3.88, 5.62, fill_color=BG_LIGHT, line_color=BORDER_GRAY, rounded=True)
    add_rect(slide, 8.90, 1.22, 3.88, 0.10, fill_color=CHARCOAL)
    add_textbox(slide, 9.10, 1.44, 3.48, 0.36, text="Three Supported Paths", font_size=15, bold=True, color=CHARCOAL)

    paths = [
        ("Path A — Exact / Substring Talk",
         "Matches an existing TED talk (e.g., 'Do schools kill creativity?') and compares its precomputed TF-IDF vector + SVD factors against all 2,550 talks."),
        ("Path B — Free-Text Query",
         "Transforms unseen phrases (e.g., 'climate policy innovation') via the fitted 5,000-term vocabulary to surface thematically aligned talks."),
        ("Path C — Category & Topics",
         "Maps 8 broad categories into curated tag intersections across 416 topics, sorting candidates by tag coverage and historical views."),
    ]
    for idx, (ptitle, pbody) in enumerate(paths):
        py = 1.92 + idx * 1.60
        add_rect(slide, 9.10, py, 3.48, 1.42, fill_color=WHITE, line_color=BORDER_GRAY, rounded=True)
        add_textbox(slide, 9.24, py + 0.12, 3.20, 0.28, text=ptitle, font_size=11.2, bold=True, color=TED_RED)
        add_textbox(slide, 9.24, py + 0.44, 3.20, 0.90, text=pbody, font_size=10.2, color=SLATE_BODY, line_spacing=1.22)


def build_slide_6(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_chrome(slide, "Engineering Stack", "Technology Stack & Development Tools", 6)

    cards = [
        (
            "FRONTEND & WEB UI",
            "Streamlit (>=1.45) & Custom CSS",
            TED_RED,
            "Builds the 4-tab navigation (Home, Recommended, Categories, Watchlist Folders), reactive sidebar controls, and custom XSS-safe 16:9 TED talk card grid."
        ),
        (
            "MACHINE LEARNING & NLP",
            "Scikit-Learn  •  NLTK",
            BLUE_ACCENT,
            "Powers TfidfVectorizer (5,000 1-2 n-gram features), sparse cosine similarity, TruncatedSVD (k=20 latent factors), and Porter/WordNet text normalization."
        ),
        (
            "DATA & SPARSE COMPUTE",
            "Pandas  •  NumPy  •  SciPy",
            GREEN_ACCENT,
            "Manages catalog transformations, 99.30% sparse user-item CSR matrices (.npz), min-max score normalization, and deterministic filtering pipelines."
        ),
        (
            "ANALYTICS & REPORTING",
            "Matplotlib  •  Seaborn  •  PPTX",
            AMBER_ACCENT,
            "Produces 14 evaluation charts, system architecture schematics, PDF deployment reports, and this executive stakeholder presentation."
        ),
        (
            "QUALITY ASSURANCE",
            "Python unittest & Visual QA",
            CHARCOAL,
            "Verifies catalog integrity, hybrid α sensitivity, semantic search fallback, watchlist persistence, XSS escaping, and live rendered DOM visuals."
        ),
        (
            "VERSION CONTROL & CLOUD",
            "Git, GitHub & Streamlit Cloud",
            TED_RED_DARK,
            "Synchronized across personal and mentor repositories with an 8-package lean requirements.txt tailored for continuous cloud deployment."
        ),
    ]

    for idx, (cat, stack, accent, desc) in enumerate(cards):
        col = idx % 3
        row = idx // 3
        cx = 0.55 + col * 4.18
        cy = 1.25 + row * 2.82
        add_rect(slide, cx, cy, 3.92, 2.58, fill_color=BG_LIGHT, line_color=BORDER_GRAY, rounded=True)
        add_rect(slide, cx, cy, 3.92, 0.09, fill_color=accent)
        add_textbox(slide, cx + 0.22, cy + 0.22, 3.48, 0.25, text=cat, font_size=9.5, bold=True, color=accent)
        add_textbox(slide, cx + 0.22, cy + 0.52, 3.48, 0.34, text=stack, font_size=12.8, bold=True, color=CHARCOAL)
        add_textbox(slide, cx + 0.22, cy + 0.98, 3.48, 1.42, text=desc, font_size=11.2, color=SLATE_BODY, line_spacing=1.30)


def build_slide_7(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_chrome(slide, "Benchmark & Validation", "Model Evaluation & Quality Assurance", 7)

    # Top Left: Bar comparison chart (3000x1500 -> 2:1)
    add_rect(slide, 0.55, 1.22, 6.75, 3.55, fill_color=WHITE, line_color=BORDER_GRAY, rounded=True)
    add_textbox(slide, 0.72, 1.28, 6.40, 0.25, text="EVALUATION BENCHMARK ACROSS 257 TEST QUERIES",
                font_size=10, bold=True, color=CHARCOAL)
    add_picture_fit(slide, "docs/figures/11_evaluation_metrics_comparison.png", 0.68, 1.54, 6.48, 3.16)

    # Top Right: Radar chart (2100x2100 -> 1:1) + summary
    add_rect(slide, 7.50, 1.22, 5.28, 3.55, fill_color=WHITE, line_color=BORDER_GRAY, rounded=True)
    add_textbox(slide, 7.68, 1.28, 4.90, 0.25, text="MULTI-OBJECTIVE TRADEOFF PROFILE",
                font_size=10, bold=True, color=CHARCOAL)
    add_picture_fit(slide, "docs/figures/14_model_tradeoff_radar.png", 7.80, 1.54, 4.65, 3.16)

    # Bottom Left: Crisp Quantitative Benchmark Table
    rows, cols = 5, 6
    table_shape = slide.shapes.add_table(rows, cols, Inches(0.55), Inches(4.92), Inches(8.15), Inches(1.92))
    table = table_shape.table
    col_widths = [2.15, 1.20, 1.20, 1.20, 1.20, 1.20]
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)

    headers = ["Model Strategy", "Precision@5", "NDCG@10", "MAP@10", "Diversity (ILD)", "Coverage"]
    data = [
        ["Random Baseline", "3.89%", "0.0442", "0.0258", "0.9163", "43.76%"],
        ["Collaborative (SVD)", "3.89%", "0.0394", "0.0241", "0.9465", "67.84%"],
        ["Content-Based (TF-IDF)", "42.96%", "0.4237", "0.3037", "0.8712", "49.14%"],
        ["Hybrid Blend (α = 0.70)", "41.56%", "0.4039", "0.2821", "0.8925", "57.57%"],
    ]

    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = CHARCOAL
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_MAIN
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for r_idx, row_vals in enumerate(data, start=1):
        is_hybrid = (r_idx == 4)
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = BG_RED_TINT if is_hybrid else (BG_LIGHT if r_idx % 2 == 1 else WHITE)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN
            r.font.size = Pt(10)
            r.font.bold = is_hybrid or (c_idx == 0)
            r.font.color.rgb = TED_RED_DARK if (is_hybrid and c_idx == 0) else CHARCOAL

    # Bottom Right: Automated QA Card
    add_rect(slide, 8.90, 4.92, 3.88, 1.92, fill_color=BG_GREEN_TINT, line_color=RGBColor(0x86, 0xEF, 0xAC), rounded=True)
    add_textbox(slide, 9.10, 5.04, 3.48, 0.30, text="AUTOMATED QA SUITE", font_size=10.5, bold=True, color=GREEN_ACCENT)
    add_textbox(slide, 9.10, 5.34, 3.48, 0.38, text="15 / 15 Unit Tests Passing", font_size=16, bold=True, color=CHARCOAL)
    add_textbox(
        slide, 9.10, 5.76, 3.48, 1.00,
        text="• Slim catalog & sparse .npz load verification\n• Semantic TF-IDF query & alpha blending\n• Category mapping, watchlists & XSS escaping",
        font_size=10.2, color=SLATE_BODY, line_spacing=1.28
    )


def build_slide_8(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_slide_chrome(slide, "Production Readiness", "Deployment, Future Roadmap & Conclusion", 8)

    cols = [
        (
            "Cloud Deployment Setup",
            TED_RED,
            [
                ("Lean Artifact Bundle:", "Whitelisted slim 5.84 MB catalog and sparse .npz files in Git for instant repo cloning."),
                ("Clean Dependencies:", "8 cross-version packages in requirements.txt guarantee clean Streamlit Community Cloud builds."),
                ("Dual-Repo Sync:", "Verified synchronized pushes across personal main and mentor student/shaheed3515 branches."),
            ]
        ),
        (
            "Key Project Outcomes",
            BLUE_ACCENT,
            [
                ("10.7x Baseline Lift:", "Hybrid engine improves Precision@5 from 3.89% baseline to 41.56% across 257 test queries."),
                ("Balanced Discovery:", "Raises catalog coverage (+8.43 pts over pure Content) and Intra-List Diversity (0.8925)."),
                ("Editorial Polish:", "Replaced raw scripts with an accessible 4-tab web platform featuring 96% visual thumbnail coverage."),
            ]
        ),
        (
            "Future Enhancements",
            GREEN_ACCENT,
            [
                ("Dense Embeddings:", "Integrate Sentence-BERT + FAISS vector indexing for deeper conceptual matching."),
                ("Persistent Accounts:", "Back Watchlist Folders with cloud storage (Firestore / PostgreSQL) for cross-device sync."),
                ("Multilingual Search:", "Extend query matching across translated TED talk transcripts and speaker subtitles."),
            ]
        ),
    ]

    for idx, (ctitle, caccent, citems) in enumerate(cols):
        cx = 0.55 + idx * 4.18
        add_rect(slide, cx, 1.25, 3.92, 4.15, fill_color=BG_LIGHT, line_color=BORDER_GRAY, rounded=True)
        add_rect(slide, cx, 1.25, 3.92, 0.09, fill_color=caccent)
        add_textbox(slide, cx + 0.22, 1.46, 3.48, 0.36, text=ctitle, font_size=15, bold=True, color=CHARCOAL)
        add_bullet_list(slide, cx + 0.20, 1.94, 3.52, 3.30, items=citems, font_size=11.5, space_after=11)

    # Bottom Executive Conclusion Banner
    add_rect(slide, 0.55, 5.62, 12.23, 1.24, fill_color=CHARCOAL, rounded=True)
    add_rect(slide, 0.55, 5.62, 0.14, 1.24, fill_color=TED_RED)
    add_textbox(
        slide, 0.90, 5.76, 11.6, 0.30,
        text="CONCLUSION", font_size=10, bold=True, color=TED_RED
    )
    add_textbox(
        slide, 0.90, 6.04, 11.6, 0.72,
        text="The Personalized TED Talks Recommendation System Using Machine Learning unifies sparse NLP representations, latent collaborative filtering, and an interactive web UI—turning 2,550 archival talks into a production-ready discovery platform.",
        font_size=13.5, color=WHITE, line_spacing=1.3
    )


def build_slide_9(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, CHARCOAL)

    # Left vertical TED Red accent stripe
    add_rect(slide, 0, 0, 0.22, 7.5, fill_color=TED_RED)

    # Top program badge & TED mark
    add_rect(slide, 0.85, 1.35, 1.05, 0.56, fill_color=TED_RED, rounded=True)
    add_textbox(
        slide, 0.85, 1.35, 1.05, 0.56,
        text="TED", font_size=21, bold=True, color=WHITE,
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )
    add_textbox(
        slide, 2.08, 1.46, 8.5, 0.36,
        text="INFOSYS SPRINGBOARD INTERNSHIP PROGRAM",
        font_size=13, bold=True, color=RGBColor(0xD1, 0xD5, 0xDB)
    )

    # Central Thank You Headline
    add_textbox(
        slide, 0.85, 2.35, 11.4, 1.15,
        text="Thank You",
        font_size=54, bold=True, color=WHITE
    )
    add_textbox(
        slide, 0.85, 3.55, 11.4, 0.70,
        text="Questions, Feedback & Live Web Application Demonstration",
        font_size=20, color=RGBColor(0xD1, 0xD5, 0xDB)
    )

    # Subtle red rule
    add_rect(slide, 0.85, 4.42, 2.8, 0.06, fill_color=TED_RED)

    # Bottom Summary Strip
    add_rect(slide, 0.85, 5.48, 11.6, 1.15, fill_color=RGBColor(0x0B, 0x11, 0x1E),
             line_color=RGBColor(0x37, 0x41, 0x51), line_width=1.0, rounded=True)
    add_textbox(
        slide, 1.15, 5.66, 7.8, 0.80,
        text="Personalized TED Talks Recommendation System Using Machine Learning\nDeveloper: Shaheed Shaik",
        font_size=13, bold=True, color=WHITE, line_spacing=1.35
    )
    add_textbox(
        slide, 8.95, 5.66, 3.25, 0.80,
        text="2,550 Talks  •  416 Topics\nHybrid ML  •  15/15 QA Passing",
        font_size=11.5, color=RGBColor(0x9C, 0xA3, 0xAF), align=PP_ALIGN.RIGHT, line_spacing=1.35
    )
    add_textbox(
        slide, 11.2, 7.05, 1.25, 0.28,
        text="09 / 09", font_size=9.5, bold=True,
        color=RGBColor(0x9C, 0xA3, 0xAF), align=PP_ALIGN.RIGHT
    )


def main():
    os.makedirs("docs/figures", exist_ok=True)
    print("Generating custom architecture and flow diagrams...")
    generate_architecture_diagram("docs/figures/17_system_architecture_diagram.png")
    generate_flow_diagram("docs/figures/18_application_flow_diagram.png")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)
    build_slide_5(prs)
    build_slide_6(prs)
    build_slide_7(prs)
    build_slide_8(prs)
    build_slide_9(prs)

    out_pptx = "docs/TED_Talks_Discovery_Presentation.pptx"
    prs.save(out_pptx)
    print(f"Saved 9-slide presentation to: {out_pptx}")


if __name__ == "__main__":
    main()
