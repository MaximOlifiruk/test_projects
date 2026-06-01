def compute_metrics(schedule_df, orders):
    due_week = dict(zip(orders["order_id"], orders["due_week"]))
    priority = dict(zip(orders["order_id"], orders["priority"]))

    total_lateness_penalty = 0

    for _, row in schedule_df.iterrows():
        order_id = row["order_id"]
        week = row["start_week"]

        weight = 2 if priority[order_id] == "high" else 1
        lateness = max(0, week - due_week[order_id])

        total_lateness_penalty += weight * lateness

    total_setups = 0

    for line_id in schedule_df["line_id"].unique():
        line_df = schedule_df[schedule_df["line_id"] == line_id]
        week_emb = line_df.groupby("start_week")["embossing"].first().to_dict()
        weeks = sorted(week_emb.keys())

        for i in range(1, len(weeks)):
            if week_emb[weeks[i]] != week_emb[weeks[i - 1]]:
                total_setups += 1

    objective = total_lateness_penalty + total_setups

    return {
        "lateness": total_lateness_penalty,
        "setups": total_setups,
        "objective": objective
    }