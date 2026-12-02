import pandas as pd
import numpy as np

from source.nav import calculate_nav
from source.data_loader import benchmark_returns_df, fund_balance_sheet_df, fund_flows_df
from source.exposures import valuation_df

nav_df = calculate_nav(valuation_df, fund_balance_sheet_df, fund_flows_df)

def calculate_performance(nav_df, benchmark_returns_df):
    performance_df = nav_df[["date", "nav_per_unit"]].sort_values("date").reset_index(drop=True)
    performance_df["fund_return"] = performance_df["nav_per_unit"].pct_change()

    performance_df = performance_df.merge(benchmark_returns_df, on="date", how="left", validate="one_to_one")

    baseline_date = pd.Timestamp("2024-12-31")
    performance_df.loc[performance_df["date"] == baseline_date, "benchmark_return"] = None

    performance_df["excess_return"] = performance_df["fund_return"] - performance_df["benchmark_return"]
    performance_df["cumulative_fund_rtn"] = (1 + performance_df["fund_return"]).cumprod() - 1
    performance_df["cumulative_benchmark_rtn"] = (1 + performance_df["benchmark_return"]).cumprod() - 1
    performance_df["cumulative_excess_rtn"] = performance_df["cumulative_fund_rtn"] - performance_df["cumulative_benchmark_rtn"]

    return performance_df

performance_df = calculate_performance(nav_df, benchmark_returns_df)
# print(performance_df)