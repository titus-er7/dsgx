import csv
from html import escape


def exhibit(root):
    def read(name):
        with (root/name).open(newline='') as f:
            return list(csv.DictReader(f))

    scores = read('program_scores.csv')
    predictions = read('program_predictions.csv')
    weights = read('program_weights.csv')
    events = read('program_events.csv')
    fits = [float(r['coefficient']) for r in read('program_fits.csv')
            if r['model']=='A' and r['term']=='flow']

    def table(headers, rows):
        header = ''.join(f'<th>{escape(h)}</th>' for h in headers)
        body = ''.join('<tr>'+''.join(f'<td>{escape(str(x))}</td>' for x in r)+'</tr>' for r in rows)
        return f'<table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>'

    model_names = {'Baseline':'Trade volume','A':'Volume + flow','B':'Volume + stock','C':'Volume + flow + stock'}
    leaderboard = table(['Model','Predictors','MAE (pp)','RMSE (pp)','Quarters beating baseline'],
                        [(r['model'],model_names[r['model']],f"{float(r['mae']):.2f}",f"{float(r['rmse']):.2f}",
                          '—' if r['model']=='Baseline' else r['wins_vs_baseline']+' / '+r['n']) for r in scores])
    detail = table(['Target','Forecast date','Training quarters','Actual %','Baseline %','A %','B %','C %'],
                   [(r['period'],r['origin'],r['train_n'],*[f'{float(r[k]):.2f}' for k in ['actual','Baseline','A','B','C']]) for r in predictions])
    coverage = {
        '301':'China List 1 gross scope and the electric vehicle rate increase. Product exclusions and Lists 2–4 are outside the basket.',
        '232':'Canadian and Mexican aluminum in seven headings and hot-rolled flat steel in heading 7208. Includes selected origin and reporting obligations.',
        'Reciprocal':'Vietnamese cotton T-shirts and similar articles (6109.10). The ledger tracks the base rate, country rate, pause, extension and revised rate.',
        'USMCA':'Canada and Mexico passenger vehicles (8703 proxy), standard regional value threshold. Alternative staging plans and actual preference claims are unobserved.',
        'Brexit':'Selected EU-to-Great Britain declaration, certification, border check and entry summary requirements. Geographic and product exceptions limit their reach.',
        'Sanctions/export':'Russian energy import ban and China advanced-computing export controls. Equal jurisdiction weights.',
        'AD/CVD':'China hardwood plywood paired AD/CVD orders and their sunset continuation. One active layer across the two linked orders.'}
    scope = []
    for program,label in coverage.items():
        sub = [r for r in weights if r['program']==program and r['usd_2017']]
        dollars = sum(int(r['usd_2017']) for r in sub)
        scope.append((program,label,f'${dollars/1e9:.3f}bn' if sub else 'Unweighted scope proxy',
                      sum(int(r['positive_lines']) for r in sub) if sub else '—'))
    scopes = table(['Program','Tracked scope','Gross 2017 basket','Positive HTS10–origin lines'],scope)
    delta = float(scores[0]['mae']) - float(scores[1]['mae'])
    return f'''<h2>Does regulatory complexity improve a quarter-ahead forecast?</h2>
<p>Adding regulatory flow lowered mean absolute error by {delta:.2f} percentage points. The improvement in RMSE was smaller. Adding regulatory stock increased both errors. The flow coefficient was negative in all {len(fits)} expanding-window fits ({min(fits):.3f} to {max(fits):.3f} growth points per index point). Flow helped the model anticipate softer growth in part of the holdout. These results give no basis for adding the earlier +2.86 coefficient to a revenue forecast.</p>
{leaderboard}
<p>Forecasts span FY2025 Q3 through FY2027 Q1. Each predicts the customer-driven contribution to services revenue growth for the quarter beginning on the forecast date. All four use an intercept, the same real U.S. import growth measure, the same available company outcomes and the same dates. The dependent variable removes separately disclosed acquisition and currency contributions. U.S. real imports of goods and services proxy trade volume for a company with global operations. The seven forecasts overlap in training history, and the regulatory cases were selected retrospectively. The measured difference is preliminary.</p>
<details open><summary>Quarterly forecasts and actual growth</summary>{detail}</details>
<h3>What the two indices measure</h3>
<p>The ledger contains {len(events)} dated provisions and updates across seven programs. Flow measures implementation work during the preceding fiscal quarter, including scheduled increases and reversals. Stock measures the requirements in force immediately before the forecast. Raising a tariff rate creates flow while leaving one duty layer in force. A new certificate can add both flow and a stock layer.</p>
{scopes}
<p>Each program has the same headline weight. Within four U.S. import baskets, weights average the share of 2017 import dollars and the share of positive product–origin lines. A single-basket program receives its full program weight when that basket changes. The other three programs use explicit scope proxies. The index therefore measures activity in these selected cases. It cannot estimate Descartes’ customer exposure, retention or total regulated trade.</p>
<p>The backtest uses 20 quarters with a disclosed customer contribution. At each origin it fits at least 12 observations and withholds results through the report’s upload month. The previous fiscal quarter is always embargoed. The volume predictor uses the latest available quarter and its year-earlier comparison from the prior calendar month’s vintage. The event ledger ends January 31, 2026, so the final scored forecast is February 1. Earlier exhibits below document the predecessor models and their different coverage.</p>
<p><a href="program_protocol.txt">Scoring rules</a> · <a href="program_events.csv">Dated measures and sources</a> · <a href="program_weights.csv">Economic weights</a> · <a href="program_quarters.csv">Quarterly program contributions</a> · <a href="program_predictions.csv">Individual forecasts</a> · <a href="program_fits.csv">Coefficients at each origin</a> · <a href="https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/real-time-data-set-for-macroeconomists">Philadelphia Fed vintage archive</a></p>'''
