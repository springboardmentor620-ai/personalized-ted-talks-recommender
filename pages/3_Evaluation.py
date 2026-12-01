import re

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

from ui import apply_theme, render_sidebar, render_html


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="TED Discover | Evaluation",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_theme()
render_sidebar()


def style_chart(fig):
    """Make Plotly charts match the dark theme."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#F8FAFC",
    )
    return fig


METRICS = ["Precision@10", "Recall@10", "MAP@10", "NDCG@10"]


# ==================================================
# 2. HEADER
# ==================================================

st.title("📊 Model Performance Analytics")

st.markdown(
    "Compare the performance of five recommendation models "
    "using standard information retrieval evaluation metrics."
)

st.divider()


# ==================================================
# 3. FILE PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
EVALUATION_DIR = BASE_DIR / "data" / "evaluation"

POSSIBLE_FILES = [
    EVALUATION_DIR / "final_model_comparison.csv",
    EVALUATION_DIR / "sbert_model_comparison.csv",
    EVALUATION_DIR / "model_comparison.csv"
]


# ==================================================
# 4. FIND EVALUATION FILE
# ==================================================

evaluation_file = None

for file_path in POSSIBLE_FILES:
    if file_path.exists():
        evaluation_file = file_path
        break

if evaluation_file is None:
    st.error("Evaluation results were not found.")
    st.info(
        "Please check whether your evaluation CSV files "
        "exist inside data/evaluation."
    )
    st.stop()


# ==================================================
# 5. LOAD EVALUATION RESULTS
# ==================================================

try:
    results = pd.read_csv(evaluation_file)
except Exception as error:
    st.error(f"Unable to load evaluation file: {error}")
    st.stop()

if results.empty:
    st.warning("The evaluation CSV file is empty.")
    st.stop()


# ==================================================
# 6. IDENTIFY COLUMN NAMES
# ==================================================

def normalize(name):
    """'Precision@10', 'precision_10', 'Precision 10' -> 'precision10'"""
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def find_column(dataframe, possible_names):
    """Find a column whose normalized name matches any of the options."""
    wanted = {normalize(n) for n in possible_names}

    for column in dataframe.columns:
        if normalize(column) in wanted:
            return column

    return None


model_column = find_column(
    results, ["Model", "model_name", "Algorithm", "Recommender"]
)

metric_columns = {
    "Precision@10": find_column(results, ["Precision@10", "precision_10", "Precision@K", "Precision"]),
    "Recall@10":    find_column(results, ["Recall@10", "recall_10", "Recall@K", "Recall"]),
    "MAP@10":       find_column(results, ["MAP@10", "map_10", "MAP@K", "MAP"]),
    "NDCG@10":      find_column(results, ["NDCG@10", "ndcg_10", "NDCG@K", "NDCG"]),
}

if model_column is None:
    st.error("Model name column could not be identified.")
    st.write("Available columns:", list(results.columns))
    st.stop()

model_col: str = model_column

missing_metrics = [m for m, c in metric_columns.items() if c is None]

if missing_metrics:
    st.error(f"Missing evaluation metrics: {missing_metrics}")
    st.write("Available columns:", list(results.columns))
    st.stop()


# ==================================================
# 7. STANDARDIZE COLUMN NAMES
# ==================================================

rename_mapping = {actual: standard for standard, actual in metric_columns.items()}

display_results = results.rename(columns=rename_mapping).copy()

for metric in METRICS:
    display_results[metric] = pd.to_numeric(display_results[metric], errors="coerce")

display_results = display_results.dropna(subset=METRICS).reset_index(drop=True)

if display_results.empty:
    st.error("No valid numerical evaluation results were found.")
    st.stop()


# ==================================================
# 8. BEST MODEL IDENTIFICATION
# ==================================================

best_position = int(np.argmax(display_results["NDCG@10"].to_numpy()))
best_row = display_results.iloc[best_position]
best_model = str(best_row[model_col])
best_ndcg_score = float(best_row["NDCG@10"])

st.markdown("### 🏆 Selected Recommendation Model")

st.success(
    f"Highest NDCG@10 in the loaded results: {best_model} "
    f"({best_ndcg_score:.4f})."
)


# ==================================================
# 9. BEST PERFORMANCE METRICS
# ==================================================

st.markdown("### 📈 Best Evaluation Scores")

cols = st.columns(4)

for col, metric in zip(cols, METRICS):
    col.metric(metric, f"{float(display_results[metric].max()):.4f}")

st.divider()


# ==================================================
# 10. MODEL COMPARISON TABLE
# ==================================================

st.markdown("### 📋 Five-Model Comparison")
st.caption(f"Evaluation source: {evaluation_file.name}")

display_columns = [model_col]

if "users_evaluated" in display_results.columns:
    display_columns.append("users_evaluated")

display_columns += METRICS

st.dataframe(
    display_results[display_columns],
    width="stretch",
    hide_index=True
)

st.divider()


# ==================================================
# 11. INDIVIDUAL METRIC COMPARISON
# ==================================================

st.markdown("### 📊 Individual Metric Analysis")

selected_metric = st.selectbox("Select an evaluation metric", options=METRICS)

fig = px.bar(
    display_results,
    x=model_col,
    y=selected_metric,
    color=model_col,
    text_auto=True,
    title=f"Recommendation Model Comparison - {selected_metric}"
)

fig.update_traces(texttemplate="%{y:.4f}", textposition="outside")

fig.update_layout(
    showlegend=False,
    xaxis_title="Recommendation Models",
    yaxis_title=selected_metric,
    xaxis_tickangle=-25,
    margin=dict(l=30, r=30, t=70, b=100)
)

st.plotly_chart(style_chart(fig), width="stretch")

st.divider()


# ==================================================
# 12. ALL METRICS COMPARISON
# ==================================================

st.markdown("### 📉 Overall Model Performance")

melted_results = display_results.melt(
    id_vars=[model_col],
    value_vars=METRICS,
    var_name="Evaluation Metric",
    value_name="Score"
)

fig2 = px.bar(
    melted_results,
    x=model_col,
    y="Score",
    color="Evaluation Metric",
    barmode="group",
    title="Comparison Across All Four Evaluation Metrics"
)

fig2.update_layout(
    xaxis_title="Recommendation Models",
    yaxis_title="Evaluation Score",
    xaxis_tickangle=-25,
    legend_title="Evaluation Metrics",
    margin=dict(l=30, r=30, t=70, b=100)
)

st.plotly_chart(style_chart(fig2), width="stretch")

st.divider()


# ==================================================
# 13. METRIC-WISE WINNERS
# ==================================================

st.markdown("### 🥇 Metric-Wise Best Performing Models")

for metric in METRICS:
    winner_row = display_results.iloc[
        int(np.argmax(display_results[metric].to_numpy()))
    ]
    st.write(
        f"**{metric}:** {winner_row[model_col]} "
        f"({float(winner_row[metric]):.4f})"
    )

st.divider()


# ==================================================
# 14. SELECTED MODEL EXPLANATION
# ==================================================

st.markdown("### 💡 Why SBERT Hybrid?")

st.markdown(
    """
The SBERT Hybrid recommendation model combines two
recommendation techniques:

- **SBERT Content-Based Filtering:** Understands the
  semantic similarity between TED Talks using sentence
  embeddings.

- **Collaborative Filtering:** Uses user-item interaction
  patterns and Truncated SVD to identify user preferences.

The hybrid model combines the normalized scores using
experimental weights of 40% content similarity and
60% collaborative filtering.
"""
)

st.latex(r"HybridScore = 0.60(CF) + 0.40(SBERT)")

st.info(
    "The selected model was evaluated using Precision@10, "
    "Recall@10, MAP@10 and NDCG@10. These results are based "
    "on the project's available interaction dataset."
)


# ==================================================
# 15. DOWNLOAD EVALUATION RESULTS
# ==================================================

st.divider()

st.markdown("### 📥 Download Evaluation Results")

csv_data = display_results[display_columns].to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇ Download Model Comparison CSV",
    data=csv_data,
    file_name="ted_model_comparison.csv",
    mime="text/csv",
    width="stretch"
)


# ==================================================
# 16. FOOTER
# ==================================================

render_html("""
    <div style="text-align:center; color:#8490A3; padding:20px; font-size:13px;">
        TED DISCOVER | MODEL EVALUATION DASHBOARD
    </div>
""")