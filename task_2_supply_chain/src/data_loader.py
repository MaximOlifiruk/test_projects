import pandas as pd


def load_data(path):
    df = pd.read_csv(path)
    df["dt"] = pd.to_datetime(df["dt"])
    return df


def save_df(df, path):
    df.to_csv(path, index=False)