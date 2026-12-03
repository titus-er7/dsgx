"""Fixed-index distributed lags, expanding forecasts and dated services estimates."""
from datetime import date
import numpy as np
from program_forecasts import read, save, indices, design


def quarter(origin, offset):
    m = origin.year * 12 + origin.month - 1 + offset * 3
    return date(m // 12, m % 12 + 1, 1)


def build_panel():
    events = read('program_events.csv')
    for e in events:
        e['transition'] = date.fromisoformat(max(e['public_by'], e['effective']))
    events.sort(key=lambda e: e['transition'])
    weights = {r['basket']: float(r['weight']) for r in read('program_weights.csv')}
    rows = []
    for t, r in enumerate(read('program_panel.csv')):
        origin = date.fromisoformat(r['origin'])
        row = dict(period=r['period'], origin=r['origin'], available_by=r['available_by'],
                   organic=float(r['organic']), volume=float(r['volume']), trend=t)
        for lag in range(1, 7):
            components = indices(quarter(origin, 1-lag), events, weights)
            row[f'L{lag}'] = sum(c['flow'] for c in components)/10
        assert np.isclose(row['L1']*10, float(r['flow']))
        row['delayed'] = sum(row[f'L{k}'] for k in range(2,7))
        rows.append(row)
    return rows


def ols(x, y):
    b, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != x.shape[1]:
        raise ValueError('Rank-deficient model')
    return b


def inference(rows):
    results = []
    for model, terms in [('Grouped',['volume','L1','delayed']),
                         ('Grouped with trend',['volume','trend','L1','delayed']),
                         ('Unrestricted',['volume',*[f'L{i}' for i in range(1,7)]])]:
        x = design(rows, terms)
        y = np.array([r['organic'] for r in rows])
        b = ols(x,y)
        n,k = x.shape
        scores = x*(y-x@b)[:,None]
        meat = scores.T@scores
        for lag in range(1,5):
            cross = scores[lag:].T@scores[:-lag]
            meat += (1-lag/5)*(cross+cross.T)
        bread = np.linalg.inv(x.T@x)
        cov = n/(n-k)*bread@meat@bread
        for name, v in zip(['intercept',*terms],np.eye(k)):
            se = np.sqrt(v@cov@v)
            results.append(dict(model=model,term=name,n=n,estimate=v@b,
                                lower=v@b-1.96*se,upper=v@b+1.96*se))
    save('lag_estimates.csv',results)


def ar(history, order, steps):
    x = [[1,*history[i-order:i][::-1]] for i in range(order,len(history))]
    coef = ols(np.array(x),history[order:])
    history = list(history)
    for _ in range(steps):
        history.append(coef @ [1,*history[-order:][::-1]])
    return history[-1]


def backtest(rows):
    previous = {r['period']:r for r in read('program_predictions.csv')}
    predictions = []
    for i,r in enumerate(rows):
        if r['period'] not in previous:
            continue
        train = [h for h in rows[:i-1] if h['available_by']<r['origin']]
        assert train == rows[:len(train)]
        history = [h['organic'] for h in train]
        steps = i+1-len(history)
        p = dict(period=r['period'],origin=r['origin'],train_n=len(train),
                 steps_from_latest=steps,actual=r['organic'],mean=np.mean(history),
                 persistence=history[-1],ar1=ar(history,1,steps),ar2=ar(history,2,steps))
        for name,terms in [('volume',['volume']),('flow',['volume','L1']),
                           ('distributed',['volume','L1','delayed'])]:
            p[name] = (design([r],terms) @ ols(design(train,terms),history)).item()
        assert np.isclose(p['flow'],float(previous[r['period']]['A']))
        predictions.append(p)
    save('lag_predictions.csv',predictions)
    rows_out = []
    for name in list(predictions[0])[5:]:
        errors = [abs(r[name]-r['actual']) for r in predictions]
        rows_out.append(dict(model=name,n=len(errors),mae=np.mean(errors),
                             rmse=np.sqrt(np.mean(np.square(errors))),
                             wins_vs_flow=sum(e<abs(r['flow']-r['actual'])-1e-10 for e,r in zip(errors,predictions))))
    save('lag_scores.csv',rows_out)


def consensus(panel):
    services = {f"FY{r['fy']} Q{r['q']}":r for r in read('quarterly_services.csv')}
    out = []
    for r in read('analyst_snapshots.csv'):
        company = services[r['period']]
        actual = float(company['services_m'])
        fy,q = int(company['fy']),int(company['q'])
        previous = services[f"FY{fy if q>1 else fy-1} Q{q-1 if q>1 else 4}"]
        # The preceding quarter was public by all three article dates.
        prior_growth = float(previous['services_m'])/float(previous['prior_comparable_m'])
        repeat_growth = float(company['prior_comparable_m'])*prior_growth
        target_index = next(i for i,t in enumerate(panel) if t['period']==r['period'])
        target = panel[target_index]
        train = [h for h in panel[:target_index] if h['available_by'] < r['publication']]
        assert train[-1] == panel[target_index-1]
        # Update the fit at the article date, retaining quarter-open trade predictors.
        terms = ['volume','L1']
        organic_hat = (design([target],terms) @ ols(design(train,terms),[h['organic'] for h in train])).item()
        ex_organic_pp = 100*(prior_growth-1)-train[-1]['organic']
        flow_services = float(company['prior_comparable_m'])*(1+(organic_hat+ex_organic_pp)/100)
        out.append(dict(**r,actual_m=actual,flow_services_m=round(flow_services,2),
                        actual_less_flow_m=round(actual-flow_services,2),repeat_prior_yoy_m=round(repeat_growth,2),
                        actual_less_repeat_m=round(actual-repeat_growth,2),actual_less_consensus_m=round(actual-float(r['services_estimate_m']),2),
                        report=company['source']))
    save('analyst_comparison.csv',out)


if __name__ == '__main__':
    panel = build_panel()
    save('lag_panel.csv',panel)
    inference(panel)
    backtest(panel)
    consensus(panel)
