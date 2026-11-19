
import pandas as pd
import matplotlib.pyplot as plt
import os

# Load evaluation results
results = pd.read_csv(
    "reports/evaluation_metrics.csv",
    index_col=0
)

print("Evaluation Results:")
print(results)

os.makedirs("reports", exist_ok=True)

# Plot all evaluation metrics
metrics = ["precision", "recall", "ndcg", "map"]

for metric in metrics:

    plt.figure(figsize=(8, 5))

    results[metric].plot(
        kind="bar",
        title=f"Model Comparison - {metric.upper()}@10",
        xlabel="Recommendation Method",
        ylabel=f"{metric.upper()}@10"
    )

    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(
        f"reports/{metric}_comparison.png",
        dpi=300
    )

    plt.show()

# Combined comparison chart
results.plot(
    kind="bar",
    figsize=(10, 6)
)

plt.title("Comparison of Recommendation Models")
plt.xlabel("Recommendation Method")
plt.ylabel("Evaluation Score")
plt.xticks(rotation=0)
plt.legend(title="Metrics")
plt.tight_layout()

plt.savefig(
    "reports/all_metrics_comparison.png",
    dpi=300
)

plt.show()

print("\nAll evaluation visualizations saved successfully!")
