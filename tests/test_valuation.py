import pandas as pd
import pytest

from source.valuation import build_valuation

def test_dirty_market_value():
    holdings_df = pd.DataFrame({"date": [pd.Timestamp("2025-01-31")],
                               "bond_id": ["BOND001"],
                               "quantity_face": [1000000]})

    bond_prices_df = pd.DataFrame({"date": [pd.Timestamp("2025-01-31")],
                                   "bond_id": ["BOND001"], "clean_price": [99.25],
                                   "accrued_interest_per_100": [0.35]})
                                   
    security_master_df = pd.DataFrame({"bond_id": ["BOND001"]})

    result = build_valuation(holdings_df, bond_prices_df, security_master_df)

    assert result.loc[0, "dirty_price"] == pytest.approx(99.60)
    assert result.loc[0, "dirty_mkt_value"] == pytest.approx(996000)
