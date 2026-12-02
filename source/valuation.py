def build_valuation(holdings_df, bond_prices_df, security_master_df):
    
    valuation_df = (holdings_df.merge(bond_prices_df, on=['date', 'bond_id'], how='left')
                    .merge(security_master_df, on='bond_id', how='left'))

    valuation_df["dirty_price"] = valuation_df["clean_price"] + valuation_df["accrued_interest_per_100"]
    valuation_df["clean_mkt_value"] = valuation_df["quantity_face"] * valuation_df["clean_price"] / 100
    valuation_df["accrued_int_value"] = valuation_df["quantity_face"] * valuation_df["accrued_interest_per_100"] / 100
    valuation_df["dirty_mkt_value"] = valuation_df["dirty_price"] * valuation_df["quantity_face"] / 100

    valuation_df["bond_mkt_value_total"] = valuation_df.groupby("date")["dirty_mkt_value"].transform("sum")
    valuation_df["bond_weight"] = valuation_df["dirty_mkt_value"] / valuation_df["bond_mkt_value_total"]

    return valuation_df

# valuation_df = build_valuation(holdings_df, bond_prices_df, security_master_df)
# print(valuation_df.loc[[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], 
#                 ["date", "bond_id", "clean_price", "dirty_price", "clean_mkt_value", 
#                  "accrued_int_value", "dirty_mkt_value"]])
# print(valuation_df.columns)