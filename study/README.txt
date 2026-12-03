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
