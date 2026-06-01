from pathlib import Path

from src.data_loader import load_data, save_df
from src.pipeline import process_movements, build_balances, build_chains, build_dealer_report


def main():
    Path("outputs").mkdir(exist_ok=True)

    df = load_data("data/test_movements_dataset.csv")

    stock = process_movements(df)

    balances = build_balances(stock)
    chains = build_chains(stock)
    dealers = build_dealer_report(stock)

    save_df(balances, "outputs/balances.csv")
    save_df(chains, "outputs/chains.csv")
    save_df(dealers, "outputs/dealers.csv")


if __name__ == "__main__":
    main()