def validate_schedule(schedule_df, orders, lines, plates):
    errors = []

    line_capacity = dict(zip(lines["line_id"], lines["capacity_m3_per_week"]))
    embossing_to_plates = plates.groupby("embossing")["plate_id"].apply(list).to_dict()

    expected_orders = set(orders["order_id"].unique())
    actual_orders = set(schedule_df["order_id"].unique())

    missing_orders = expected_orders - actual_orders
    extra_orders = actual_orders - expected_orders

    if missing_orders:
        errors.append(f"Missing orders in schedule: {sorted(missing_orders)}")

    if extra_orders:
        errors.append(f"Extra orders in schedule: {sorted(extra_orders)}")

    if schedule_df["order_id"].nunique() != len(schedule_df):
        errors.append("Order assigned more than once or missing assignment")

    merged = schedule_df.merge(
        orders[["order_id", "ready_week"]],
        on="order_id",
        how="left"
    )
    violations = merged[merged["start_week"] < merged["ready_week"]]
    for _, row in violations.iterrows():
        errors.append(f"Order {row['order_id']} starts before ready_week")

    for (line, week), group in schedule_df.groupby(["line_id", "start_week"]):
        total = group["quantity_m3"].sum()
        if total > line_capacity[line]:
            errors.append(f"Capacity exceeded on {line}, week {week}")

    for (line, week), group in schedule_df.groupby(["line_id", "start_week"]):
        if group["embossing"].nunique() > 1:
            errors.append(f"Multiple embossings on {line}, week {week}")

    for (emb, week), group in schedule_df.groupby(["embossing", "start_week"]):
        lines_using = group["line_id"].nunique()
        max_allowed = len(embossing_to_plates.get(emb, []))
        if lines_using > max_allowed:
            errors.append(f"Plate limit exceeded for {emb} in week {week}")

    for week, group in schedule_df.groupby("start_week"):
        oak_lines = group[group["embossing"] == "E04_OAK"]["line_id"].nunique()
        if oak_lines > 2:
            errors.append(f"E04_OAK exceeds 2 lines in week {week}")

    is_valid = len(errors) == 0

    return is_valid, {
        "is_valid": is_valid,
        "errors": errors
    }