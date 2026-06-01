import os
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns


def plot_gantt(schedule_df, solver_name):
    df = schedule_df.copy()

    sns.set_theme(style="whitegrid")

    line_order = sorted(df["line_id"].unique())
    line_pos = {line: i for i, line in enumerate(line_order[::-1])}

    df["y"] = df["line_id"].map(line_pos)

    palette = sns.color_palette("tab10", n_colors=len(line_order))
    color_map = dict(zip(line_order, palette))

    fig, ax = plt.subplots(figsize=(14, 5))

    bar_height = 0.4

    for _, row in df.iterrows():
        ax.barh(
            y=row["y"],
            width=1,
            left=row["start_week"],
            height=bar_height,
            color=color_map[row["line_id"]],
            edgecolor="black",
            alpha=0.9
        )

        ax.text(
            row["start_week"] + 0.5,
            row["y"],
            str(row["order_id"]),
            ha="center",
            va="center",
            fontsize=9
        )

    ax.set_yticks(list(range(len(line_order))))
    ax.set_yticklabels(line_order[::-1])

    weeks = sorted(df["start_week"].unique())

    ax.set_xticks(weeks)
    ax.set_xticklabels([str(w) for w in weeks])

    ax.xaxis.set_major_locator(ticker.FixedLocator(weeks))
    ax.xaxis.set_major_formatter(ticker.FixedFormatter([str(w) for w in weeks]))
    ax.xaxis.set_minor_locator(ticker.NullLocator())

    ax.set_xlabel("Week")
    ax.set_ylabel("Line")
    ax.set_title(f"Gantt - {solver_name}")

    ax.grid(axis="x", linestyle="--", alpha=0.4)

    ax.set_ylim(-0.5, len(line_order) - 0.5)

    plt.tight_layout()

    save_path = f"outputs/{solver_name}/images/gantt.png"
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    plt.savefig(save_path, dpi=200, bbox_inches="tight")
    plt.close()