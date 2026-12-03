"""Build as-of-date indices and score the four specified models. Requires NumPy."""
import calendar
import csv
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
CUTOFF = date(2026, 2, 1)
SPECS = {'Baseline': ('volume',), 'A': ('volume','flow'), 'B': ('volume','stock'),
         'C': ('volume','flow','stock')}


def read(name):
    with (ROOT / name).open(newline='') as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (ROOT / name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def weights(events):
    dollars, cells = Counter(), Counter()
    for r in read('program_basket.csv'):
        group = r['basket']
        dollars[group] += int(r['usd_2017'])
        cells[group] += 1
    programs = defaultdict(set)
    for e in events:
        programs[e['program']].update(e['baskets'].split('|'))
    rows = []
    for program, groups in sorted(programs.items()):
        total = sum(dollars[g] for g in groups)
        count = sum(cells[g] for g in groups)
        for g in sorted(groups):
            weight = (dollars[g]/total + cells[g]/count)/2 if total else 1/len(groups)
            rows.append(dict(program=program,basket=g,usd_2017=dollars[g] or '',
                             positive_lines=cells[g] or '',weight=weight))
    save('program_weights.csv', rows)
    return {r['basket']: r['weight'] for r in rows}


def indices(origin, events, weight):
    prior = date(origin.year if origin.month>3 else origin.year-1,
                 (origin.month-4)%12+1, 1)
    active, flow = {}, Counter()
    for e in events:
        when = e['transition']
        if when >= origin:
            break
        for g in e['baskets'].split('|'):
            program = e['program']
            if when >= prior:
                flow[program] += weight[g]
            if e['active']:
                active[program,g,e['layer']] = int(e['active'])*weight[g]
    programs = sorted({e['program'] for e in events})
    return [dict(origin=origin,program=p,flow=100*flow[p]/len(programs),
                 stock=100*sum(v for (pg,_,_),v in active.items() if pg==p)/len(programs))
            for p in programs]


def build():
    events = read('program_events.csv')
    for e in events:
        e['transition'] = date.fromisoformat(max(e['effective'],e['public_by']))
    events.sort(key=lambda e:e['transition'])
    weight = weights(events)
    vintages = {r['origin']:r for r in read('program_import_vintages.csv')}
    contributions, panel = [], []
    for r in read('quarterly_services.csv'):
        if not r['customer_contribution_m']:
            continue
        origin = date(int(r['fy'])-1,3*int(r['q'])-1,1)
        if origin>CUTOFF:
            continue
        rows = indices(origin,events,weight)
        contributions.extend(rows)
        v = vintages[origin.isoformat()]
        year,month = map(int,re.search(r'/(20\d\d)-(\d\d)/',r['source']).groups())
        panel.append(dict(period=f"FY{r['fy']} Q{r['q']}",origin=origin,
                          available_by=date(year,month,calendar.monthrange(year,month)[1]),
                          organic=100*float(r['customer_contribution_m'])/float(r['prior_comparable_m']),
                          volume=100*(float(v['real_imports'])/float(v['year_ago_imports'])-1),
                          flow=sum(x['flow'] for x in rows),stock=sum(x['stock'] for x in rows)))
    save('program_quarters.csv',contributions)
    save('program_panel.csv',panel)
    return panel


def design(rows, cols):
    return np.array([[1,*[r[col] for col in cols]] for r in rows])


def score(panel):
    predictions, fits = [], []
    for i, target in enumerate(panel):
        train = [r for r in panel[:max(0,i-1)] if r['available_by'] < target['origin']]
        if len(train)<12:
            continue
        row = dict(period=target['period'],origin=target['origin'],train_n=len(train),
                   last_training_period=train[-1]['period'],actual=target['organic'])
        for model,cols in SPECS.items():
            x = design(train,cols)
            coef,_,rank,_ = np.linalg.lstsq(x,[r['organic'] for r in train],rcond=None)
            if rank != x.shape[1]:
                raise ValueError(f'Singular design: {target["period"]} {model}')
            fits.extend(dict(origin=target['origin'],model=model,term=term,coefficient=value)
                        for term,value in zip(('intercept',*cols),coef))
            row[model] = (design([target],cols)@coef).item()
        predictions.append(row)
    save('program_predictions.csv', predictions)
    save('program_fits.csv', fits)
    scores = []
    for model in SPECS:
        errors = np.array([r[model]-r['actual'] for r in predictions])
        baseline = np.array([r['Baseline']-r['actual'] for r in predictions])
        scores.append(dict(model=model,n=len(errors),mae=np.mean(abs(errors)),
                           rmse=np.sqrt(np.mean(errors**2)),wins_vs_baseline=int(sum(abs(errors)<abs(baseline)))))
    save('program_scores.csv',scores)


if __name__ == '__main__':
    score(build())
