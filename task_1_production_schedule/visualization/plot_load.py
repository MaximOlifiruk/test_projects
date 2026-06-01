import os
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns


def plot_line_load(schedule_df, solver_name):
    load = schedule_df.groupby(["line_id", "start_week"])["quantity_m3"].sum().reset_index()

    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(10, 4))

    ax = sns.lineplot(
        data=load,
        x="start_week",
        y="quantity_m3",
        hue="line_id",
        marker="o"
    )

    weeks = sorted(load["start_week"].unique())

    ax.set_xticks(weeks)
    ax.set_xticklabels([str(w) for w in weeks])

    ax.xaxis.set_major_locator(ticker.FixedLocator(weeks))
    ax.xaxis.set_major_formatter(ticker.FixedFormatter([str(w) for w in weeks]))
    ax.xaxis.set_minor_locator(ticker.NullLocator())

    ax.minorticks_off()

    plt.ylim(0)

    plt.title(f"Line Load (m3 per week) - {solver_name}")
    plt.xlabel("Week")
    plt.ylabel("Volume (m3)")
    plt.legend(title="Line")

    plt.tight_layout()

    save_path = f"outputs/{solver_name}/images/load.png"
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    plt.savefig(save_path, dpi=200, bbox_inches="tight")
    plt.close()