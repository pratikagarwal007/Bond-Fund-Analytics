from pathlib import Path
 
import pandas as pd
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter

def export_month_end_report(reporting_date, output_dir, fund_summary_df, nav_report_df, performance_df, risk_df,
                            exposures, liquidity_summary_df, liquidity_class_df, maturity_profile_df,
                            bond_detail_df, controls_df, nav_df):
    report_date = pd.Timestamp(reporting_date)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
 
    output_file = output_dir / (f"bond_fund_month_end_{report_date:%Y%m%d}.xlsx")
    
    performance_report_df = performance_df.loc[performance_df["date"] == report_date].copy()
    risk_report_df = risk_df.loc[risk_df["date"] == report_date].copy()
    
    controls_report_df = controls_df.copy()
    if "date" in controls_report_df.columns:
        controls_report_df = controls_report_df.loc[controls_report_df["date"] == report_date].copy()

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        fund_summary_df.to_excel(writer, sheet_name="Fund Summary", index=False)

        nav_report_df.to_excel(writer, sheet_name="NAV", index=False)
        
        performance_report_df.to_excel(writer, sheet_name="Performance", index=False)
        
        risk_report_df.to_excel(writer, sheet_name="Risk", index=False)
        
        exposures["sector"].to_excel(writer, sheet_name="Sector Exposure", index=False)
        exposures["rating"].to_excel(writer, sheet_name="Rating Exposure", index=False)
        exposures["country"].to_excel(writer, sheet_name="Country Exposure", index=False)
        exposures["maturity"].to_excel(writer, sheet_name="Maturity Exposure", index=False)
        
        liquidity_summary_df.to_excel(writer, sheet_name="Liquidity Summary", index=False)
        
        liquidity_class_df.to_excel(writer, sheet_name="Liquidity Classes", index=False)
        
        maturity_profile_df.to_excel(writer, sheet_name="Maturity Profile", index=False)
        
        bond_detail_df.to_excel(writer, sheet_name="Bond Detail", index=False)
        
        controls_report_df.to_excel(writer, sheet_name="Controls", index=False)
        
        nav_df.to_excel(writer, sheet_name="NAV History", index=False)
        
        performance_df.to_excel(writer, sheet_name="Performance History", index=False)

        for worksheet in writer.sheets.values():
            for cell in worksheet[1]:
                if cell.value == "date":
                    date_column = cell.column

                    for row in range(2, worksheet.max_row + 1):
                        worksheet.cell(row=row, column=date_column).number_format = "DD-MMM-YYYY"

    return output_file


    
       


