import pandas as pd
from source.nav import calculate_nav
from source.valuation import build_valuation
from source.data_loader import holdings_df, bond_prices_df, security_master_df, fund_balance_sheet_df, fund_flows_df

valuation_df = build_valuation(holdings_df, bond_prices_df, security_master_df)
nav_df = calculate_nav(valuation_df, fund_balance_sheet_df, fund_flows_df)

def calculate_liquidity(nav_df, valuation_df, reporting_date):
    report_date = pd.Timestamp(reporting_date)

    fund_row = nav_df.loc[nav_df["date"] == report_date].copy()
    cash_usd = fund_row["cash_usd"].iloc[0]
    nav = fund_row["net_asset_value"].iloc[0]
    total_assets = fund_row["total_assets"].iloc[0]

    cash_nav_ratio = cash_usd / nav
    cash_assets_ratio = cash_usd / total_assets

    selected = valuation_df.loc[valuation_df["date"] == report_date].copy()
    if selected.empty:
        raise ValueError("No bond holdings found for the reporting date.")

    liquidity_class_df = selected.groupby("liquidity_class").agg(market_value=("dirty_mkt_value", "sum")).reset_index()
    bond_total = selected["dirty_mkt_value"].sum()
    liquidity_class_df["bonds_weight"] = liquidity_class_df["market_value"] / bond_total

    selected["years_to_maturity"] = (selected["maturity_date"] - selected["date"]).dt.days / 365

    bins = [-float("inf"), 0, 1, 3, 5, 10, float("inf")]
    maturity_buckets = ["Matured", "0-1 year", "1-3 years", "3-5 years", "5-10 years", "Over 10 years"]

    selected["maturity_proximity"] = pd.cut(selected["years_to_maturity"], bins=bins, labels=maturity_buckets, right=False)

    maturity_proximity_df = selected.groupby("maturity_proximity").agg(market_value=("dirty_mkt_value", "sum")).reset_index()
    maturity_proximity_df["bonds_weight"] = maturity_proximity_df["market_value"] / bond_total

    liquidity_summary_df = pd.DataFrame([{"date": report_date, "cash_usd": cash_usd,
                                          "nav": nav, "total_assets": total_assets,
                                          "cash_to_nav": cash_nav_ratio, "cash_to_total_assets": cash_assets_ratio}])
    
    return (liquidity_summary_df, liquidity_class_df, maturity_proximity_df)

summary, liquidity_class, maturity = calculate_liquidity(nav_df, valuation_df, "2025-12-31")

# print(summary)
# print()
# print(liquidity_class)
# print()
# print(maturity)