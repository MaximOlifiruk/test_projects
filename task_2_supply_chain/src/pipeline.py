from collections import defaultdict, deque
import pandas as pd


def build_balances(stock):
    rows = []

    for org, products in stock.items():
        for (sku, series), lots in products.items():

            balance = sum(lot["qty"] for lot in lots)

            if balance > 0:
                rows.append({
                    "Организация": org,
                    "Товар": sku,
                    "Серия": series,
                    "Количество в остатке": balance
                })

    return pd.DataFrame(rows).sort_values(["Организация"]).reset_index(drop=True)


def process_movements(df):
    df = df.sort_values("dt")

    stock = defaultdict(lambda: defaultdict(deque))

    for row in df.itertuples(index=False):

        from_org = row.from_org
        to_org = row.to_org
        sku = row.sku
        series = row.series
        qty = row.qty

        key = (sku, series)
        available_lots = stock[from_org][key]

        remaining = qty
        incoming = []

        if not available_lots:

            incoming.append({
                "qty": qty,
                "origin": from_org,
                "dealer_1": to_org,
                "path": [from_org, to_org]
            })

        else:

            total_available = sum(lot["qty"] for lot in available_lots)

            if total_available < qty:
                raise ValueError("Not enough stock")

            while remaining > 0:

                lot = available_lots[0]
                used = min(remaining, lot["qty"])

                incoming.append({
                    "qty": used,
                    "origin": lot["origin"],
                    "dealer_1": lot["dealer_1"],
                    "path": lot["path"] + [to_org]
                })

                lot["qty"] -= used
                remaining -= used

                if lot["qty"] == 0:
                    available_lots.popleft()

        for lot in incoming:
            stock[to_org][key].append(lot)

    return stock


def build_chains(stock):
    rows = []

    for org, products in stock.items():
        for (sku, series), lots in products.items():
            for lot in lots:

                rows.append({
                    "Организация": org,
                    "Товар": sku,
                    "Серия": series,
                    "Количество": lot["qty"],
                    "Цепочка": " -> ".join(list(reversed(lot["path"])))
                })

    return pd.DataFrame(rows).sort_values(["Организация"]).reset_index(drop=True)


def build_dealer_report(stock):
    rows = []
    chain_id = 0

    for org, products in stock.items():
        for (sku, series), lots in products.items():
            for lot in lots:

                chain_id += 1

                rows.append({
                    "Дилер 1 уровня": lot["dealer_1"],
                    "Товар": sku,
                    "Серия": series,
                    "Номер цепочки": chain_id,
                    "Цепочка": " -> ".join(list(reversed(lot["path"]))),
                    "Количество остатка в цепочке": lot["qty"]
                })

    return pd.DataFrame(rows).sort_values(["Дилер 1 уровня"]).reset_index(drop=True)