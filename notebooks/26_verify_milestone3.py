
import pandas as pd
from pathlib import Path

print("=" * 60)
print("MILESTONE 3 - EVALUATION VERIFICATION")
print("=" * 60)

# Load evaluation results
results = pd.read_csv(
    "reports/evaluation_metrics.csv",
    index_col=0
)

print("\nEvaluation Metrics:")
print(results)

# Verify required metrics
required_metrics = [
    "precision",
    "recall",
    "ndcg",
    "map"
]

assert all(metric in results.columns for metric in required_metrics)
assert set(results.index) == {
    "content", "collaborative", "hybrid"
}

# Verify graph files
graphs = [
    "precision_comparison.png",
    "recall_comparison.png",
    "ndcg_comparison.png",
    "map_comparison.png",
    "all_metrics_comparison.png"
]

print("\nGraph Verification:")

for graph in graphs:
    path = Path("reports") / graph
    assert path.exists(), f"Missing graph: {graph}"
    print("[OK]", graph)

# Check evaluation report
report = Path("reports/Model_Evaluation_Report.md")

print("\nEvaluation Report:")
if report.exists():
    print("[OK] Model_Evaluation_Report.md exists")
else:
    print("[MISSING] Model_Evaluation_Report.md")

print("\n" + "=" * 60)
print("EVALUATION DATA AND GRAPH CHECKS PASSED!")
print("=" * 60)
