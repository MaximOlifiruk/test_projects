import os
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns


def plot_setup_changes(setup_df, solver_name):
    if setup_df is None or setup_df.empty:
        return None

    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(10, 4))

    weeks = sorted(setup_df["week"].unique())
    week_pos = {w: i for i, w in enumerate(weeks)}

    setup_df = setup_df.copy()
    setup_df["x"] = setup_df["week"].map(week_pos)

    ax = sns.barplot(
        data=setup_df,
        x="week",
        y="setup",
        hue="line_id"
    )

    ax.set_ylim(0, 1.2)
    ax.set_yticks([0, 1])
    ax.set_ylabel("Setup (0/1)")

    ax.yaxis.set_minor_locator(ticker.NullLocator())
    
    ax.minorticks_off()

    for i in range(len(weeks)):
        ax.axvline(
            x=i + 0.5,
            linestyle="--",
            color="gray",
            alpha=0.4,
            linewidth=1
        )

    plt.title(f"Setup Changes per Line - {solver_name}")
    plt.xlabel("Week")
    plt.ylabel("Setup Count")

    plt.tight_layout()

    save_path = f"outputs/{solver_name}/images/setup.png"
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    plt.savefig(save_path, dpi=200, bbox_inches="tight")
    plt.close()