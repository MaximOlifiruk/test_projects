from data_loader import load_data

from schedulers.cp_sat_scheduler import build_cp_sat_schedule
from validators.validate_schedule import validate_schedule

from metrics import compute_metrics
from visualization.plot_gantt import plot_gantt
from visualization.plot_load import plot_line_load
from visualization.plot_setup import plot_setup_changes

import argparse
import os


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--orders", required=True)
    parser.add_argument("--lines", required=True)
    parser.add_argument("--plates", required=True)

    args = parser.parse_args()

    orders, lines, plates = load_data(args.orders, args.lines, args.plates)
    
    print("Running CP-SAT scheduler")

    schedule_df, setup_df = build_cp_sat_schedule(orders, lines, plates)

    merged = schedule_df.merge(orders[["order_id", "due_week"]], on="order_id", how="left")
    tardy_orders_df = merged[merged["finish_week"] > merged["due_week"]][["order_id", "finish_week", "due_week"]].copy()
    tardy_orders = tardy_orders_df["order_id"].tolist()

    metrics = compute_metrics(schedule_df, orders)

    is_valid, report = validate_schedule(schedule_df, orders, lines, plates)
    
    out_dir = "outputs/cp_sat"
    os.makedirs(out_dir, exist_ok=True)

    log_path = f"{out_dir}/report.txt"

    lines_log = []
    lines_log.append("CP-SAT scheduler report\n")

    lines_log.append("Metrics:")
    lines_log.append(f"Lateness penalty: {metrics['lateness']}")
    lines_log.append(f"Setup changes: {metrics['setups']}")
    lines_log.append(f"Total objective: {metrics['objective']}\n")

    lines_log.append("Validation:")
    if not is_valid:
        lines_log.append("Errors:")
        for err in report["errors"]:
            lines_log.append(f"- {err}")
    else:
        lines_log.append("No validation errors.")

    lines_log.append("\nTardy orders:")

    if len(tardy_orders) == 0:
        lines_log.append("No tardy orders.")
    else:
        lines_log.append(f"Tardy count: {len(tardy_orders)}")
        lines_log.append("Orders:")
        for oid in tardy_orders:
            lines_log.append(f"- {oid}")

    text_report = "\n".join(lines_log)

    print(text_report)
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(text_report)

    schedule_df.to_csv(f"{out_dir}/schedule.csv", index=False)
    tardy_orders_df.to_csv(f"{out_dir}/tardy_orders.csv", index=False)

    plot_gantt(schedule_df, "cp_sat")
    plot_line_load(schedule_df, "cp_sat")
    plot_setup_changes(setup_df, "cp_sat")

    print("\nSaved results to:", out_dir)


if __name__ == "__main__":
    main()