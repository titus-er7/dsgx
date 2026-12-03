"""Render the lag, product attribution and forecast benchmark evidence."""
import csv
from html import escape


def exhibit(root):
    def read(name):
        with (root/name).open(newline='') as f:
            return list(csv.DictReader(f))

    def table(headers, rows):
        h = ''.join(f'<th>{escape(s)}</th>' for s in headers)
        body = ''.join('<tr>'+''.join(f'<td>{escape(str(c))}</td>' for c in row)+'</tr>' for row in rows)
        return f'<table><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'

    names = dict(mean='Expanding historical average',persistence='Latest public growth rate',
                 ar1='AR(1)',ar2='AR(2)',volume='Trade volume',flow='Trade volume + flow',
                 distributed='Trade volume + distributed flow')
    scores = table(['Forecast','Mean absolute error (pp)','RMSE (pp)'],
                   [(names[r['model']],f"{float(r['mae']):.2f}",f"{float(r['rmse']):.2f}")
                    for r in read('lag_scores.csv')])
    terms = {'L1':'1 quarter','delayed':'2–6 quarters (common slope)'}
    estimates = table(['Specification','Time since rule change','Growth effect (pp)','Approx. 95% interval'],
                      [(r['model'],terms[r['term']],f"{float(r['estimate']):+.2f}",
                        f"{float(r['lower']):+.2f} to {float(r['upper']):+.2f}")
                       for r in read('lag_estimates.csv') if r['model']!='Unrestricted' and r['term'] in terms])
    analyst = table(['Quarter','Snapshot date','Evidence','Analysts ($m)','Flow model ($m)',
                     'Repeat prior YoY growth ($m)','Actual ($m)'],
                    [(r['period'],r['publication'],r['snapshot_type'],r['services_estimate_m'],
                      r['flow_services_m'],r['repeat_prior_yoy_m'],r['actual_m']) for r in read('analyst_comparison.csv')])
    product = read('product_attribution.csv')
    sources = {r['report']:escape(r['source'],quote=True) for r in product}
    return f'''<h2 id="lag-tests">Does regulatory flow add information beyond recent growth?</h2>
<p>Across seven quarter-start forecasts, repeating Descartes’ latest public customer-driven services growth rate produced a 2.78-point mean absolute error. The single-lag flow model had a 3.74-point error and the distributed-lag model had a 5.92-point error. Both autoregressive forecasts also beat the regulatory models on both metrics. The evidence favors a growth-history benchmark for projections.</p>
{scores}
<p>All forecasts target the same seven quarters, FY2025 Q3–FY2027 Q1. At each origin 12–18 outcomes were available. The most recent public growth observation was two fiscal quarters behind the target. The AR models fit one or two historical growth lags and forecast recursively through that gap. The regulatory models retain the original index weights and vintage real-import series. Seven observations give little precision for ranking close scores. <a href="lag_predictions.csv">Forecasts by quarter</a></p>
<h3>Short-run and delayed effects</h3>
<p>The primary regression uses all 20 disclosed outcomes, an intercept, trade volume, last quarter’s flow and the sum of flow two through six quarters earlier. Reconstructing earlier flow from the existing ledger preserves the first five outcomes. Each slope below is the estimated change in customer-driven growth following a 10-point flow increase in one quarter. The grouped model assumes the same effect at each delayed horizon. The preceding quarter is the near-term horizon available at the forecast date.</p>
{estimates}
<p>The primary model shows a near-term drag and an imprecise negative delayed effect. Adding a linear trend changes both signs. When each lag gets its own coefficient, lag two is slightly positive and lags three through six are negative. The proposed reversal depends on specification and does not emerge as a stable pattern. Estimates describe associations. The intervals use four-lag Newey–West errors with a residual degrees-of-freedom correction and normal critical values. They are approximate in this small sample, and individual-lag intervals are unadjusted for multiple comparisons. <a href="lag_estimates.csv">All coefficients and intervals</a> · <a href="lag_panel.csv">Lagged inputs</a></p>
<h3>What can be isolated in customs and trade intelligence?</h3>
<p>Descartes reports one operating segment. Its filings provide two narrower pieces of evidence for a compliance revenue channel.</p>
<ul><li>In FY2022 Q2, new and existing customers contributed $3.6m of sequential services growth. Management identified Brexit solutions and global trade content as the primary drivers. The annual filing also directly links Brexit to increased UK customs filing transactions and resulting revenue. The $3.6m covers the entire customer-growth bridge. <a href="{sources['FY2022 Q2']}">Q2 shareholder report</a> · <a href="{sources['FY2022 Q4']}">Annual report</a></li>
<li>In FY2025 Q1, OCR and ASD contributed $2.0m of recognized revenue after acquisition. Both are trade compliance businesses. This gives a directly measured partial-quarter contribution for two businesses. The following filing grouped them with BoxTop, ending the comparable series. <a href="{sources['FY2025 Q1']}">Acquisition note</a> · <a href="https://www.sec.gov/Archives/edgar/data/1050140/000110465924097047/R11.htm">Subsequent combined disclosure</a></li></ul>
<p>Across the 20 reports matched to the model, three FY2022 reports highlight Brexit, four FY2023 reports name global trade intelligence, and the subsequent 13 also name routing or transportation management. These are management attributions, often for overlapping year-to-date periods. Their frequency cannot be converted into product revenue shares. The filings reviewed do not provide the separate quarterly organic revenue series needed to estimate product-specific lag slopes. <a href="product_attribution.csv">Product drivers, disclosure windows and filings</a></p>
<h3>What did analysts expect?</h3>
<p>The dated public snapshots located cover reported services revenue. None establishes quarter-start consensus for customer-driven organic growth. A separate comparison uses the published dollar target. At the article date, the flow model uses quarter-open macro and index inputs, updates its fit through the most recent reported quarter, and carries forward the latest difference between reported and organic year-over-year growth. This last assumption estimates acquisition, FX and other effects. The simple benchmark repeats the prior quarter’s reported year-over-year growth.</p>
{analyst}
<p>The November 27 preview preceded the December 3 results. Its $6.62m miss compares with $2.13m for the flow estimate and $2.91m for the simple benchmark. The other articles report analyst averages alongside actual results. They document expectations retrospectively and cannot establish when those averages were observable. One verified pre-release comparison is insufficient to claim an advantage over consensus. <a href="analyst_comparison.csv">Dates, sources, forecasts and errors</a></p>'''
