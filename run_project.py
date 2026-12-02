import pandas as pd
from pathlib import Path

from source.data_loader import load_input_data
from source.valuation import build_valuation
from source.nav import calculate_nav
from source.performance import calculate_performance
from source.risk import calculate_risk
from source.exposures import calculate_exposures
from source.liquidity import calculate_liquidity
from source.controls import run_controls
from source.reporting import export_month_end_report

reporting_date = pd.Timestamp("2025-12-31")
OUTPUT_DIR = Path("output")

def main():
    data = load_input_data()

    valuation_df = build_valuation(data["holdings"], data["prices"], data["security_master"])
    nav_df = calculate_nav(valuation_df, data["balance_sheet"], data["flows"])
    performance_df = calculate_performance(nav_df, data["benchmark"])
    risk_df = calculate_risk(valuation_df)
    exposures = calculate_exposures(valuation_df, reporting_date)
    (liquidity_summary_df, liquidity_class_df, maturity_proximity_df) = calculate_liquidity(nav_df, valuation_df, reporting_date)
    controls_df = run_controls(data["holdings"], data["prices"], data["security_master"],
                               valuation_df, nav_df, performance_df, risk_df)
    if (controls_df["status"] == "FAIL").any():
        print(controls_df)
        raise ValueError("One or more controls failed. Review controls before reporting.")

    nav_report_df = nav_df.loc[nav_df["date"] == reporting_date].copy()
    performance_report_df = performance_df.loc[performance_df["date"] == reporting_date].copy()
    risk_report_df = risk_df.loc[risk_df["date"] == reporting_date].copy()
    bond_detail_df = valuation_df.loc[valuation_df["date"] == reporting_date].copy()
    
    maturity_profile_df = maturity_proximity_df.copy()
    maturity_profile_df["date"] = reporting_date

    liquidity_class_report_df = liquidity_class_df.copy()

    if "date" not in liquidity_class_report_df.columns:
        liquidity_class_report_df["date"] = reporting_date
    
    fund_summary_df = (nav_report_df[["date", "bond_mkt_value", "cash_usd", "receivables_usd",
                                      "liabilities_usd", "total_assets", "net_asset_value", "net_flow_usd",
                                      "units_outstanding", "nav_per_unit"]]
        .merge(performance_report_df[["date", "fund_return", "benchmark_return", "excess_return",
            "cumulative_fund_rtn", "cumulative_benchmark_rtn"]],
            on="date", how="left", validate="one_to_one")
        .merge(risk_report_df[["date", "portfolio_modified_duration", "portfolio_convexity", "portfolio_ytm_pct",
            "portfolio_dv01", "portfolio_spread_dv01", "est_price_return", "est_pnl"]],
            on="date", how="left", validate="one_to_one")
        .merge(liquidity_summary_df[["date", "cash_to_nav", "cash_to_total_assets"]],
            on="date", how="left", validate="one_to_one"))
 
    if len(fund_summary_df) != 1:
        raise ValueError("Fund Summary should contain exactly one row.")

    print("\n1. Valuation completed:")
    print("Valuation DataFrame Shape:", valuation_df.shape)
    print(valuation_df.head())

    print("\n2. NAV calculation completed:")
    print(nav_df[["date", "bond_mkt_value", "net_asset_value", "units_outstanding", "nav_per_unit"]].tail())

    print("\n3. Performance calculation completed:")
    print("Performance DataFrame Shape:", performance_df.shape)
    print(performance_df.tail())

    print("\n4. Risk calculation completed:")
    print("Risk DataFrame Shape:", risk_df.shape)
    print(risk_df.tail())

    print("\n5. Exposure calculations completed:")
    for exposure_name, exposure_df in exposures.items():
        print(f"\n{exposure_name.capitalize()} exposure:")
        print(exposure_df.head())

    print("\n6. Liquidity calculations completed:")
    print("\nLiquidity summary:")
    print(liquidity_summary_df)
    print("\nLiquidity classes:")
    print(liquidity_class_df)
    print("\nMaturity proximity:")
    print(maturity_proximity_df)

    print("\n7. Control results:")
    print(controls_df.to_string(index=False))

    print("\nReporting DataFrame Checks:-")

    print("Fund Summary:", fund_summary_df.shape)
    print("NAV Report:", nav_report_df.shape)
    print("Bond Detail:", bond_detail_df.shape)
    print("Liquidity Summary:", liquidity_summary_df.shape)
    print("Liquidity Classes:", liquidity_class_report_df.shape)
    print("Maturity Profile:", maturity_profile_df.shape)

    print("\nFund Summary columns:", fund_summary_df.columns.tolist())

    print("\nExposure DataFrame shapes:")
    for exposure_name, exposure_df in exposures.items():
        print(f"{exposure_name.capitalize()} exposure:", exposure_df.shape)

    output_file = export_month_end_report(reporting_date=reporting_date, output_dir=OUTPUT_DIR, fund_summary_df=fund_summary_df,
                                          nav_report_df=nav_report_df, performance_df=performance_df, risk_df=risk_df,
                                          exposures=exposures, liquidity_summary_df=liquidity_summary_df,
                                          liquidity_class_df=liquidity_class_report_df, maturity_profile_df=maturity_profile_df,
                                          bond_detail_df=bond_detail_df, controls_df=controls_df, nav_df=nav_df)
    
    print("\nExcel report created:", output_file)
    print("\nProject calculations completed.")        

if __name__ == "__main__":
    main()
