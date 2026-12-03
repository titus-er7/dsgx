Open results.html locally to read the report and search the exhibits.
With Python 3.9 or later, run python3 analyze.py then python3 report.py
from this folder to rebuild the report offline. No package installation is required.
collect.py retrieves missing 2025 schedules from the official USITC archive.
Revision 0 denotes the basic edition. summary.json contains snapshot hashes.
DOT snapshot: resource inys-ebih, select usdot_number,legal_name,bus_city,bus_state_code
where op_auth_status='Active' AND op_auth_type='Broker of Property (Except Household Goods)'
AND bus_ctry_code='US' AND usdot_number IS NOT NULL, limit 50000. Snapshot December 2, 2026.
Source assessments and qualitative evidence are editorial text in report.py.

Quarterly revenue model
Run python3 quarterly_model.py with NumPy installed, then python3 report.py.
quarterly_services.csv records the source URL for each outcome. Fourth-quarter
customer contributions are annual minus nine-month contributions with both
sources listed. world_trade_volume.csv is trade_out / tgz_w1_qnmi_sn from CPB's
September 2026 workbook. model_dollar.csv contains Federal Reserve TWEXBGSMTH.
collect_quarterly_rules.py reconstructs the archive citation ledger from USITC.
quarterly_panel.csv, quarterly_estimates.csv, quarterly_predictions.csv and
quarterly_forecast_scores.csv are the model outputs. Growth rates, errors and
coefficient intervals are in percentage points. Missing organic values are blank.

Regulatory flow and stock
aluminum_weights.py reads the Census IMDB December 2017 archive (IMDB1712.ZIP)
and sums the year-to-date consumption value by ten-digit code and origin.
Raw source https://www.census.gov/trade/downloads/2017/Merch/im_m/IMDB1712.ZIP
The resulting compact weights are included. Run python3 flow_stock.py,
then python3 flow_stock_model.py (NumPy), then python3 report.py.
weighted_actions.csv identifies dates, scope, weights and sources for each
provision. flow_stock_quarters.csv contains 42 fiscal quarters. Stock coverage
dollars count distinct cells; dollar-layers count a cell once per active duty
or filing requirement. flow_stock_estimates.csv includes alternative lags.

Seven-program comparison (December 3, 2026)
Run python3 program_forecasts.py (NumPy), then python3 report.py from study/.
The compact extracts are supplied. See program_protocol.txt for scoring and
timing conventions. program_events.csv contains dated source citations;
program_basket.csv contains the fixed 2017 import basket by line;
program_import_vintages.csv preserves the two observations used at each origin.
program_quarters.csv gives each program's contribution to the aggregate.
program_panel.csv, program_fits.csv, program_predictions.csv and
program_scores.csv contain the as-of panel, coefficients, forecasts and scores.
To regenerate the input extracts, use program_inputs.py (openpyxl) with
the Census ZIP, the Fed workbook and the plain text of Annex A from the
June 20, 2018 Federal Register notice (space-separated HTS columns).
https://www.census.gov/trade/downloads/2017/Merch/im_m/IMDB1712.ZIP
https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/xlsx/rimpMvQd.xlsx
https://www.govinfo.gov/content/pkg/FR-2018-06-20/pdf/2018-13248.pdf

Distributed lags and forecasting benchmarks
Run python3 lag_benchmarks.py (NumPy) after program_forecasts.py; then run
python3 report.py. The index ledger and quarter-start evaluation dates are
fixed. lag_panel.csv measures each implementation quarter's flow in units of
10 points. L1 is the fiscal quarter before the target. The delayed regressor
adds L2 through L6. lag_estimates.csv contains grouped, trend-adjusted and
unrestricted fits. lag_scores.csv and lag_predictions.csv contain expanding
window forecasts and matched results. product_attribution.csv describes the
reporting window and source for management's named growth drivers.
analyst_snapshots.csv records dated publications; analyst_comparison.csv scores
reported services dollar forecasts on the separate publication-date basis.
