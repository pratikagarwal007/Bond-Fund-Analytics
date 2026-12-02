import pandas as pd

holdings_df = pd.read_csv("data/holdings.csv")
benchmark_returns_df = pd.read_csv("data/benchmark_returns.csv")
bond_prices_df = pd.read_csv("data/bond_prices.csv")
fund_balance_sheet_df = pd.read_csv("data/fund_balance_sheet.csv")
fund_flows_df = pd.read_csv("data/fund_flows.csv")
security_master_df = pd.read_csv("data/security_master.csv")

# print(holdings_df.duplicated(subset=["date", "bond_id"]).sum())
# print(benchmark_returns_df.duplicated(subset=["date"]).sum())
# print(bond_prices_df.duplicated(subset=["date", "bond_id"]).sum())
# print(fund_balance_sheet_df.duplicated(subset=["date"]).sum())
# print(fund_flows_df.duplicated(subset=["date"]).sum())
# print(security_master_df.duplicated(subset=["bond_id"]).sum())

holdings_df["date"] = pd.to_datetime(holdings_df["date"])
security_master_df["maturity_date"] = pd.to_datetime(security_master_df["maturity_date"])
benchmark_returns_df["date"] = pd.to_datetime(benchmark_returns_df["date"])
bond_prices_df["date"] = pd.to_datetime(bond_prices_df["date"])
fund_balance_sheet_df["date"] = pd.to_datetime(fund_balance_sheet_df["date"])
fund_flows_df["date"] = pd.to_datetime(fund_flows_df["date"])

# holdings_price_check = holdings_df.merge(bond_prices_df[["date", "bond_id"]], on=(["date", "bond_id"]), how='left', indicator=True)
# holdings_security_check = holdings_df.merge(security_master_df[["bond_id"]], on='bond_id', how='left', indicator=True)
# print(holdings_security_check['_merge'].value_counts())

def load_input_data():
    return{"benchmark": benchmark_returns_df,
           "prices": bond_prices_df,
           "balance_sheet": fund_balance_sheet_df,
           "flows": fund_flows_df,
           "holdings": holdings_df,
           "security_master": security_master_df}
