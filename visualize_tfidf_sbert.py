
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# -------------------------------------------------
# TF-IDF vs SBERT: Conceptual Comparison
# -------------------------------------------------

fig, ax = plt.subplots(figsize=(15, 9))

ax.set_xlim(0, 15)
ax.set_ylim(0, 10)
ax.axis("off")

# Main title
ax.text(
    7.5, 9.5,
    "TF-IDF Vectorization vs SBERT Embeddings",
    ha="center",
    fontsize=21,
    fontweight="bold"
)

ax.text(
    7.5, 9.05,
    "Comparison Across Recommendation Approaches",
    ha="center",
    fontsize=13
)

# Column headings
ax.text(2.3, 8.25, "RECOMMENDATION TYPE",
        ha="center", fontsize=11, fontweight="bold")

ax.text(7.1, 8.25, "TF-IDF VECTORIZATION",
        ha="center", fontsize=13, fontweight="bold")

ax.text(12.0, 8.25, "SBERT EMBEDDINGS",
        ha="center", fontsize=13, fontweight="bold")


def draw_box(x, y, width, height, text, fontsize=11):
    box = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.12",
        linewidth=1.3,
        facecolor="white"
    )
    ax.add_patch(box)

    ax.text(
        x + width / 2,
        y + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        wrap=True
    )


# -------------------------------------------------
# ROW 1: CONTENT-BASED FILTERING
# -------------------------------------------------

draw_box(0.3, 6.1, 4.0, 1.35,
         "CONTENT-BASED\nFILTERING", 13)

draw_box(
    4.7, 6.1, 4.5, 1.35,
    "Keyword-based matching\n"
    "• Important words\n"
    "• Word frequency\n"
    "• Word overlap"
)

draw_box(
    9.6, 6.1, 4.8, 1.35,
    "Meaning-based matching\n"
    "• Semantic relationships\n"
    "• Similar ideas and topics\n"
    "• Contextual meaning"
)

# -------------------------------------------------
# ROW 2: COLLABORATIVE FILTERING
# -------------------------------------------------

draw_box(0.3, 4.2, 4.0, 1.35,
         "COLLABORATIVE\nFILTERING", 13)

draw_box(
    4.7, 4.2, 4.5, 1.35,
    "Uses user interactions\n"
    "• User ratings\n"
    "• User preferences\n"
    "• Similar user patterns"
)

draw_box(
    9.6, 4.2, 4.8, 1.35,
    "Uses user interactions\n"
    "• User ratings\n"
    "• User preferences\n"
    "• Similar user patterns"
)

# -------------------------------------------------
# ROW 3: HYBRID FILTERING
# -------------------------------------------------

draw_box(0.3, 2.3, 4.0, 1.35,
         "HYBRID\nFILTERING", 13)

draw_box(
    4.7, 2.3, 4.5, 1.35,
    "TF-IDF + Collaborative\n"
    "• Keyword similarity\n"
    "• User preference patterns"
)

draw_box(
    9.6, 2.3, 4.8, 1.35,
    "SBERT + Collaborative\n"
    "• Semantic similarity\n"
    "• User preference patterns"
)

# -------------------------------------------------
# CONCLUSION
# -------------------------------------------------

draw_box(
    1.0, 0.45, 13.0, 1.1,
    "KEY OBSERVATION\n"
    "SBERT captures meaning, context and semantic relationships, "
    "whereas TF-IDF focuses on important words and their frequency.\n"
    "SBERT provides a semantic advantage for content understanding.",
    12
)

plt.tight_layout()

plt.savefig(
    "data/tfidf_vs_sbert_simple_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Comparison visualization generated successfully!")
print("Saved: data/tfidf_vs_sbert_simple_comparison.png")
