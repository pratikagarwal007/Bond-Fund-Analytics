# from valuation import build_valuation
# from data_loader import fund_balance_sheet_df, fund_flows_df, holdings_df, bond_prices_df, security_master_df

# valuation_df = build_valuation(holdings_df, bond_prices_df, security_master_df)

def calculate_nav(valuation_df, fund_balance_sheet_df, fund_flows_df):

    bond_value_by_date = (valuation_df.groupby("date")
            .agg(bond_mkt_value = ("dirty_mkt_value", "sum")).reset_index())

    nav_df = bond_value_by_date.merge(fund_balance_sheet_df, on="date", how="left", validate="one_to_one", indicator=True)
    # print(nav_df["_merge"].value_counts())
    nav_df = nav_df.drop(columns="_merge")

    nav_df["total_assets"] = (nav_df["bond_mkt_value"] + nav_df["cash_usd"] + nav_df["receivables_usd"])
    nav_df["net_asset_value"] = nav_df["total_assets"] - nav_df["liabilities_usd"]

    nav_df = nav_df.sort_values("date").reset_index(drop=True)
    nav_df = nav_df.merge(fund_flows_df[["date", "net_flow_usd"]], on="date", how="left", validate="one_to_one")

    baseline_units = 2000000
    baseline_nav_per_unit = nav_df.loc[0, "net_asset_value"] / baseline_units

    nav_df["units_issued_redeemed"] = 0.0
    nav_df["units_outstanding"] = 0.0
    nav_df["nav_per_unit"] = 0.0

    nav_df.loc[0, "units_outstanding"] = baseline_units
    nav_df.loc[0, "nav_per_unit"] = baseline_nav_per_unit

    for i in range(1, len(nav_df)):
        prior_units = nav_df.loc[i - 1, "units_outstanding"]
        prior_nav_per_unit = nav_df.loc[i - 1, "nav_per_unit"]
        net_flow = nav_df.loc[i, "net_flow_usd"]
        units_issued = net_flow / prior_nav_per_unit
        closing_units = (prior_units + units_issued)

        nav_df.loc[i, "units_issued_redeemed"] = units_issued
        nav_df.loc[i, "units_outstanding"]  = closing_units
        nav_df.loc[i, "nav_per_unit"] = nav_df.loc[i, "net_asset_value"] / closing_units

    return nav_df

# nav_df = calculate_nav(valuation_df, fund_balance_sheet_df, fund_flows_df)