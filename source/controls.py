import pandas as pd
import numpy as np

from source.data_loader import holdings_df, bond_prices_df, security_master_df, fund_balance_sheet_df, fund_flows_df
from source.valuation import build_valuation
from source.nav import calculate_nav
from source.performance import performance_df
from source.risk import risk_df

valuation_df = build_valuation(holdings_df, bond_prices_df, security_master_df)
nav_df = calculate_nav(valuation_df, fund_balance_sheet_df, fund_flows_df)

def add_controls(rows, name, passed, actual, expected, comment):
    rows.append({"control_name": name, "status": "PASS" if passed else "FAIL",
                 "actual_value": actual, "expected_value": expected, "comment": comment})

def run_controls(holdings_df, bond_prices_df, security_master_df, valuation_df, nav_df, performance_df, risk_df):
    rows= []
    dollar_tol = 0.01
    ratio_tol = 0.00000001

    holding_dupes = holdings_df.duplicated(["date", "bond_id"]).sum()
    
    add_controls(rows, "Unique holdings key", holding_dupes == 0, holding_dupes, 0,
                 "There must be 1 holding per date and bond")

    price_dupes = bond_prices_df.duplicated(["date", "bond_id"]).sum()

    add_controls(rows, "Unique price key", price_dupes == 0, price_dupes, 0,
                 "There must be one price per date and bond")

    master_dupes = security_master_df.duplicated(["bond_id"]).sum()

    add_controls(rows, "Unique security master key", master_dupes == 0, master_dupes, 0,
                 "There must be one reference row per bond")

    dirty_diff = (valuation_df["dirty_mkt_value"] - valuation_df["clean_mkt_value"] - valuation_df["accrued_int_value"]).abs().max()

    add_controls(rows, "Dirty Market Value Recon", dirty_diff <= dollar_tol, dirty_diff, 0,
                 "Dirty MV should equal clean MV plus accrued interest value")

    nav_diff = (nav_df["net_asset_value"] - (nav_df["total_assets"] - nav_df["liabilities_usd"])).abs().max()

    add_controls(rows, "NAV Reconciliation", nav_diff <= dollar_tol, nav_diff, 0,
                 "NAV should equal total assets minus liabilities")

    unit_diff = (nav_df["net_asset_value"] - nav_df["units_outstanding"] * nav_df["nav_per_unit"]).abs().max()

    add_controls(rows, "NAV per unit Recon", unit_diff <= dollar_tol, unit_diff, 0,
                 "NAV should equal units outstanding multiplied by NAV per unit")

    weight_total = valuation_df.groupby("date").agg(bonds_weight=("bond_weight", "sum")).reset_index()
    max_weight_diff = (weight_total["bonds_weight"] - 1).abs().max()

    add_controls(rows, "Portfolio Weights", max_weight_diff <= ratio_tol, max_weight_diff, 0,
                 f"Bond market value weights should sum to 100% by date")

    actual_months = performance_df["date"] > pd.Timestamp("2024-12-31")
    missing_benchmark = performance_df.loc[actual_months, "benchmark_return"].isna().sum()

    add_controls(rows, "Benchmark Returns", missing_benchmark == 0, missing_benchmark, 0,
                 "Every reporting month must have a benchmark return")

    negative_dv01 = (risk_df["portfolio_dv01"] < 0).sum()

    add_controls(rows, "Non negative DV01", negative_dv01 == 0, negative_dv01, 0,
                 "DV01 is reported as positive sensitivity under the chosen convention")

    return pd.DataFrame(rows)
    
controls_df = run_controls(holdings_df, bond_prices_df, security_master_df, valuation_df, nav_df, performance_df, risk_df)

# failed_controls = controls_df.loc[controls_df["status"] == "FAIL"]
# if not failed_controls.empty:
#     print(failed_controls)
#     raise ValueError("Controls failed! Review the controls output before reporting.")

# print(controls_df)