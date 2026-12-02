import pandas as pd
import pytest

from source.nav import calculate_nav

def test_calculate_nav():

    valuation_df = pd.DataFrame({"date": [pd.Timestamp("2025-01-31")], "dirty_mkt_value": [900000]})

    fund_balance_sheet_df = pd.DataFrame({"date": [pd.Timestamp("2025-01-31")], "cash_usd": [80000],
                                          "receivables_usd": [20000], "liabilities_usd": [0]})

    fund_flows_df = pd.DataFrame({"date": [pd.Timestamp("2025-01-31")], "net_flow_usd": [0]})
        
    result = calculate_nav(valuation_df, fund_balance_sheet_df, fund_flows_df)

    row = result.iloc[0]
        
    assert row["net_asset_value"] == pytest.approx(1000000)
    assert row["units_issued_redeemed"] == pytest.approx(0)
    assert row["units_outstanding"] == pytest.approx(2000000)
    assert row["nav_per_unit"] == pytest.approx(0.5)