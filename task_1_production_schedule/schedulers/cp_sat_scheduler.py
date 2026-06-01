import pandas as pd
from ortools.sat.python import cp_model


def build_cp_sat_schedule(orders, lines, plates):
    max_week = max(
        orders["due_week"].max(),
        orders["ready_week"].max()
    )

    weeks = range(1, max_week + 1)

    order_ids = orders["order_id"].tolist()
    line_ids = lines["line_id"].tolist()
    embossings = orders["embossing"].unique().tolist()

    line_capacity = dict(zip(lines["line_id"], lines["capacity_m3_per_week"]))
    order_quantity = dict(zip(orders["order_id"], orders["quantity_m3"]))
    order_ready_week = dict(zip(orders["order_id"], orders["ready_week"]))
    order_due_week = dict(zip(orders["order_id"], orders["due_week"]))
    order_priority = dict(zip(orders["order_id"], orders["priority"]))
    order_embossing = dict(zip(orders["order_id"], orders["embossing"]))

    embossing_to_plates = plates.groupby("embossing")["plate_id"].apply(list).to_dict()
    embossing_plate_count = {
        embossing: len(embossing_to_plates.get(embossing, [])) for embossing in embossings
    }

    model = cp_model.CpModel()

    assignment = {}
    line_embossing = {}
    setup_change = {}

    for order_id in order_ids:
        for line_id in line_ids:
            for week in weeks:
                assignment[order_id, line_id, week] = model.NewBoolVar(f"assign_{order_id}_{line_id}_{week}")

    for line_id in line_ids:
        for week in weeks:
            for embossing in embossings:
                line_embossing[line_id, week, embossing] = model.NewBoolVar(f"emb_{line_id}_{week}_{embossing}")

    for line_id in line_ids:
        for week in weeks:
            if week > 1:
                setup_change[line_id, week] = model.NewBoolVar(f"setup_{line_id}_{week}")


    for order_id in order_ids:
        model.Add(sum(assignment[order_id, line_id, week] for line_id in line_ids for week in weeks) == 1)
    
    for order_id in order_ids:
        for line_id in line_ids:
            for week in weeks:
                if week < order_ready_week[order_id]:
                    model.Add(assignment[order_id, line_id, week] == 0)
    
    for line_id in line_ids:
        for week in weeks:
            model.Add(sum(order_quantity[order_id] * assignment[order_id, line_id, week] for order_id in order_ids) <= line_capacity[line_id])
    
    for order_id in order_ids:
        embossing = order_embossing[order_id]
        for line_id in line_ids:
            for week in weeks:
                model.Add(assignment[order_id, line_id, week] <= line_embossing[line_id, week, embossing])
    
    for line_id in line_ids:
        for week in weeks:
            model.Add(sum(line_embossing[line_id, week, embossing] for embossing in embossings) <= 1)
    
    for embossing in embossings:
        for week in weeks:
            model.Add(sum(line_embossing[line_id, week, embossing] for line_id in line_ids) <= embossing_plate_count[embossing])

    for line_id in line_ids:
        for week in weeks:
            for embossing in embossings:
                model.Add(line_embossing[line_id, week, embossing] <= sum(assignment[order_id, line_id, week] for order_id in order_ids
                if order_embossing[order_id] == embossing))

    for line_id in line_ids:
        for week in weeks:

            if week == 1:
                continue

            for embossing in embossings:
                model.Add(setup_change[line_id, week] >= line_embossing[line_id, week - 1, embossing] - line_embossing[line_id, week, embossing])
                model.Add(setup_change[line_id, week] >= line_embossing[line_id, week, embossing] - line_embossing[line_id, week - 1, embossing])

    objective_terms = []

    for order_id in order_ids:
        weight = 2 if order_priority[order_id] == "high" else 1
        due_week = order_due_week[order_id]

        for line_id in line_ids:
            for week in weeks:
                lateness = max(0, week - due_week)
                if lateness > 0:
                    objective_terms.append(weight * lateness * assignment[order_id, line_id, week])

    for line_id in line_ids:
        for week in weeks:
            if week > 1:
                objective_terms.append(setup_change[line_id, week]) 

    model.Minimize(sum(objective_terms))


    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 60
    solver.parameters.num_search_workers = 8

    status = solver.Solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print("No feasible solution found.")
        exit()

    rows = []
    used_plates = {}

    for order_id in order_ids:
        for line_id in line_ids:
            for week in weeks:
                if solver.Value(assignment[order_id, line_id, week]) == 1:
                    embossing = order_embossing[order_id]
                    quantity = order_quantity[order_id]
                    key = (embossing, week)

                    if key not in used_plates:
                        used_plates[key] = {}

                    available_plates = embossing_to_plates[embossing]
                    
                    if line_id not in used_plates[key]:
                        used_count = len(used_plates[key])
                        used_plates[key][line_id] = available_plates[used_count]

                    plate_id = used_plates[key][line_id]

                    rows.append({
                        "order_id": order_id,
                        "line_id": line_id,
                        "start_week": week,
                        "finish_week": week,
                        "embossing": embossing,
                        "quantity_m3": quantity,
                        "plate_id": plate_id
                    })

    schedule_df = pd.DataFrame(rows)
    schedule_df = schedule_df.sort_values(by=["start_week", "line_id"])

    setup_data = []

    for line_id in line_ids:
        line_df = schedule_df[schedule_df["line_id"] == line_id]

        week_emb = line_df.groupby("start_week")["embossing"].first().to_dict()
        weeks_sorted = sorted(week_emb.keys())

        for i in range(1, len(weeks_sorted)):
            setup_data.append({
                "line_id": line_id,
                "week": weeks_sorted[i],
                "setup": int(week_emb[weeks_sorted[i]] != week_emb[weeks_sorted[i - 1]])
            })

    setup_df = pd.DataFrame(setup_data)
        
    return schedule_df, setup_df
