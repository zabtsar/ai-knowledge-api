
import matplotlib.pyplot as plt
import os


OUTPUT_DIR = "evaluation/figures"
os.makedirs(OUTPUT_DIR, exist_ok=True)



def create_retrieval_chart():
    import matplotlib.pyplot as plt

    metrics = [
        "Precision@3",
        "MRR"
    ]

    overall = [0.2667, 0.6667]

    answerable_metrics = [
        "Precision@3",
        "Recall@3",
        "MRR"
    ]

    answerable = [0.3333, 1.0000, 0.8333]

    fig, axes = plt.subplots(
        1, 2,
        figsize=(12, 5)
    )

    # Overall metrics
    bars1 = axes[0].bar(metrics, overall)

    axes[0].set_title("Overall Retrieval Metrics")
    axes[0].set_ylabel("Score")
    axes[0].set_ylim(0, 1.1)
    axes[0].bar_label(bars1, fmt="%.4f", padding=3)
    axes[0].grid(axis="y", alpha=0.3)

    # Answerable query metrics
    bars2 = axes[1].bar(answerable_metrics, answerable)

    axes[1].set_title("Answerable Query Metrics")
    axes[1].set_ylim(0, 1.1)
    axes[1].bar_label(bars2, fmt="%.4f", padding=3)
    axes[1].grid(axis="y", alpha=0.3)

    plt.suptitle("Retrieval Performance Evaluation")
    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT_DIR}/retrieval_metrics.png",
        dpi=300
    )

    plt.close()


def create_answer_quality_chart():
    metrics = ["Answer Relevancy", "Faithfulness"]
    scores = [1.0, 1.0]

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(metrics, scores)

    ax.set_title("Answer Quality Evaluation")
    ax.set_ylabel("Score")
    ax.set_ylim(0, 1.1)
    ax.grid(axis="y", alpha=0.3)

    ax.bar_label(
        bars,
        fmt="%.2f",
        padding=3
    )

    plt.tight_layout()
    plt.savefig(
        f"{OUTPUT_DIR}/answer_quality.png",
        dpi=300
    )
    plt.close()


def create_robustness_chart():
    categories = ["Passed", "Failed"]
    values = [6, 0]

    fig, ax = plt.subplots(figsize=(7, 5))

    bars = ax.bar(categories, values)

    ax.set_title("Robustness Testing")
    ax.set_ylabel("Number of Test Cases")
    ax.set_ylim(0, 7)

    ax.bar_label(
        bars,
        padding=3
    )

    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(
        f"{OUTPUT_DIR}/robustness_testing.png",
        dpi=300
    )
    plt.close()


if __name__ == "__main__":
    create_retrieval_chart()
    create_answer_quality_chart()
    create_robustness_chart()

    print("Visualisasi berhasil dibuat!")
    print(f"Lokasi file: {OUTPUT_DIR}")
