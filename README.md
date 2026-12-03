# Bond Fund Portfolio Analytics
This project uses Python to analyse a hypothetical bond fund and generate a month-end Excel report.

It covers bond valuation, NAV calculation, performance against a benchmark, interest rate risk, portfolio exposures and liquidity analysis. It also includes data checks and reconciliations to validate the calculations before the report is generated.

I built this project to get more hands-on experience with Python and apply it to a practical finance use case. It brings together data manipulation, financial calculations and Excel report automation using libraries such as Pandas, NumPy and OpenPyXL.

All data is fictional and has been created for this project.

## What happens when you run it
python run_project.py does the following:
1.	Loads six CSVs: holdings, prices, security master, fund balance sheet, flows and benchmark returns. There are 12 bonds and 13 month-ends, Dec 2024 to Dec 2025.
2.	Values each position (clean price plus accrued interest gives the dirty price), then builds NAV and NAV per unit. Subscriptions and redemptions are converted to units at the prior month-end NAV per unit.
3.	Works out monthly and cumulative returns against the benchmark from NAV per unit, so investor flows don't show up as performance.
4.	Aggregates duration, convexity, yield and spread duration, calculates DV01, and estimates the effect of a -50bp parallel move.
5.	Splits the portfolio by sector, rating, country and maturity, and calculates cash ratios, liquidity classes and a maturity profile.
6.	Runs nine controls: no duplicate keys, dirty value = clean + accrued, NAV = assets - liabilities, NAV = units x NAV per unit, weights sum to 100%, benchmark return present each month, DV01 not negative. If one fails, the run stops with an error and no workbook is written.
7.	Writes a 15-tab workbook to output/.
A copy of the result is committed at output/bond_fund_month_end_20251231.xlsx, so you can look at it without running anything.

**Result for 31 Dec 2025**
- NAV / NAV per unit:    $57.69m / 28.4445
- Bond market value (dirty):    $54.60m
- Cash as % of NAV:	5.5%
- Fund vs benchmark, December:  -0.40% vs +0.60%
- Modified duration / yield:	3.30 years / 4.63%
- DV01:	$18,015 for every 1bp rise in yields
- Estimated move for -50bp:  +1.65%, about +$0.9m
- Controls:	9 of 9 pass

## A few choices worth explaining
- NAV uses dirty values. Using clean value would leave accrued interest out of the fund's assets.
- Returns come from NAV per unit, not from the change in NAV. Take a $1.0m fund with 100,000 units at $10.00 and a $100,000 subscription on day one. If NAV ends the month at $1,155,000, NAV per unit is $10.50 and the return is 5.0%. The change in NAV alone would say 15.5%.
- Conventions - DV01 represents the estimated dollar sensitivity of bond value to a 1 basis point (0.01%) change in yield. Exposure weights are calculated using total bond market value. Cash ratios are calculated using NAV.

## Running it
Needs Python 3.12 or later. Run everything from the project root.  
bash  
git clone https://github.com/pratikagarwal007/Bond-Fund-Analytics.git  
cd Bond-Fund-Analytics  
python -m venv .venv  
python -m pip install -r requirements.txt  
python run_project.py  
python -m pytest -q  
The reporting date is set at the top of run_project.py. Any month-end in the data works.  
data/            input CSVs (fictional)  
source/          one module per stage: valuation, nav, performance, risk,
                 exposures, liquidity, controls, reporting  
tests/           unit tests  
output/          generated Excel pack  
run_project.py   runs everything  

## Tests
There are two unit tests, one for dirty market value and one for NAV with unit issuance. The rest is checked at run time by the controls, not by tests, so coverage is thin.

## What it doesn't do
- Price bonds from cash flows or a curve. Yield, duration, convexity, spread duration and liquidity class are inputs that the code aggregates and reconciles.
- Interest rate scenarios. Estimates the impact of a 50bp decrease in yields using duration and convexity. It does not recalculate bond prices using revised yields and cash flows.
- Model dealing properly. Flows are a single start-of-month assumption, with one currency, one unit class and no fees.
-	Style the workbook. It is plain tables, with date formatting only.

## Author
Pratik Agarwal, CFA Level III cleared | linkedin.com/in/pratik-agarwal-a78446182 | pratik.agarwal8@gmail.com
