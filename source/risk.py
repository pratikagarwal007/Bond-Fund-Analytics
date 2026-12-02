import pandas as pd

from source.valuation import build_valuation
from source.data_loader import holdings_df, bond_prices_df, security_master_df

valuation_df = build_valuation(holdings_df, bond_prices_df, security_master_df)

def calculate_risk(valuation_df):

    valuation_df["weighted_duration"] = valuation_df["bond_weight"] * valuation_df["modified_duration"]
    valuation_df["weighted_convexity"] = valuation_df["bond_weight"] * valuation_df["convexity"]
    valuation_df["weighted_ytm"] = valuation_df["bond_weight"] * valuation_df["ytm_pct"]
    valuation_df["weighted_spread_duration"] = valuation_df["bond_weight"] * valuation_df["spread_duration"]

    risk_df = (valuation_df.groupby("date")
        .agg(portfolio_modified_duration = ("weighted_duration", "sum"),
            portfolio_convexity = ("weighted_convexity", "sum"),
            portfolio_ytm_pct = ("weighted_ytm", "sum"),
            portfolio_spread_duration = ("weighted_spread_duration", "sum"),
            bond_mkt_value = ("dirty_mkt_value", "sum"))
        .reset_index())

    valuation_df["bond_dv01"] = valuation_df["dirty_mkt_value"] * valuation_df["modified_duration"] * 0.0001
    valuation_df["bond_spread_dv01"] = valuation_df["dirty_mkt_value"] * valuation_df["spread_duration"] * 0.0001

    dv01_df = (valuation_df
            .groupby("date")
            .agg(portfolio_dv01 = ("bond_dv01", "sum"),
                portfolio_spread_dv01 = ("bond_spread_dv01", "sum"))
            .reset_index())

    risk_df = risk_df.merge(dv01_df, on="date", how="left", validate="one_to_one")

    # estimated_return = (-modified_duration * yield_change + 0.5 * convexity * (yield_change ** 2))
    shock_bp = -50
    yield_change = shock_bp * 0.01/100            # +50bp = 0.005 in decimal yield terms

    risk_df["est_price_return"] = (-risk_df["portfolio_modified_duration"] * yield_change + 
                                (0.5 * risk_df["portfolio_convexity"] * (yield_change ** 2)))
    risk_df["est_pnl"] = risk_df["bond_mkt_value"] * risk_df["est_price_return"]

    return risk_df

risk_df = calculate_risk(valuation_df)
# print(risk_df)