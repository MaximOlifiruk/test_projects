import pandas as pd


def load_data(orders_path, lines_path, plates_path):
    orders = pd.read_csv(orders_path)
    lines = pd.read_csv(lines_path)
    plates = pd.read_csv(plates_path)

    return orders, lines, plates