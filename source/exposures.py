import pandas as pd

from source.data_loader import holdings_df, bond_prices_df, security_master_df
from source.valuation import build_valuation

valuation_df = build_valuation(holdings_df, bond_prices_df, security_master_df)

def calculate_category_exposure(valuation_df, reporting_date, category):
    selected = valuation_df.loc[valuation_df["date"] == pd.Timestamp(reporting_date)].copy()

    if selected.empty:
        raise ValueError("No holdings found for the selected date.")

    if selected[category].isna().any():
        raise ValueError(f"{category} has missing values.")

    total_bond_mv = selected["dirty_mkt_value"].sum()

    exposure_df = selected.groupby(category).agg(market_value=("dirty_mkt_value", "sum")).reset_index()
    exposure_df["weight"] = exposure_df["market_value"] / total_bond_mv

    exposure_df = exposure_df.sort_values("market_value", ascending=False).reset_index(drop=True)
    return exposure_df

# sector_exposure = calculate_category_exposure(valuation_df, "2025-12-31", "sector")
# rating_exposure = calculate_category_exposure(valuation_df, "2025-12-31", "rating")
# print(sector_exposure)

def add_maturity_buckets(valuation_df):
    result = valuation_df.copy()
    
    result["days_to_maturity"] = (result["maturity_date"] - result["date"]).dt.days
    result["years_to_maturity"] = result["days_to_maturity"] / 365

    bins = [-float("inf"), 0, 1, 3, 5, 10, float("inf")]
    maturity_buckets = ["Matured", "0-1 year", "1-3 years", "3-5 years", "5-10 years", "Over 10 years"]

    result["maturity_bucket"] = pd.cut(result["years_to_maturity"], bins=bins, labels=maturity_buckets, right=False)
    return result

# valuation_with_buckets = add_maturity_buckets(valuation_df)

# sel_date = "2025-12-31"
# selected_maturity = valuation_with_buckets.loc[valuation_with_buckets["date"] == pd.Timestamp(sel_date)]
# maturity_exposure = selected_maturity.groupby("maturity_bucket").agg(market_value=("dirty_mkt_value", "sum")).reset_index()
# maturity_total = selected_maturity["dirty_mkt_value"].sum()
# maturity_exposure["weight"] = maturity_exposure["market_value"] / maturity_total
# print(maturity_exposure)

def calculate_exposures(valuation_df, reporting_date):
    sector_exposure = calculate_category_exposure(valuation_df, reporting_date, "sector")
    rating_exposure = calculate_category_exposure(valuation_df, reporting_date, "rating")
    country_exposure = calculate_category_exposure(valuation_df, reporting_date, "country")

    valuation_with_buckets = add_maturity_buckets(valuation_df)
    maturity_exposure = calculate_category_exposure(valuation_with_buckets, reporting_date, "maturity_bucket")

    return{"sector": sector_exposure,
           "rating": rating_exposure,
           "country": country_exposure,
           "maturity": maturity_exposure}

# for name, exposure in calculate_exposures(valuation_df, "2025-06-30").items():
#     print(name, "wise details:\n", exposure)

# for name, exposure in calculate_exposures(valuation_df, "2025-06-30").items():
#     print(f"\n{name.upper()} EXPOSURE")
#     print(exposure.to_string(index=False))   