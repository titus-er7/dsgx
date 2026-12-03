"""Build quarterly regressions and expanding-window forecast comparisons (NumPy)."""
import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean
import numpy as np

root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(newline='') as stream:
        return list(csv.DictReader(stream))
def write(name,rows):
    with (root/name).open('w',newline='') as stream:
        out=csv.DictWriter(stream,fieldnames=rows[0]);out.writeheader();out.writerows(rows)
def month(y,m):
    return 12*y+m-1
def date_month(s):
    return month(int(s[:4]),int(s[5:7]))
def series(name,key,field):
    return {date_month(r[key]):float(r[field]) for r in read(name) if r[field]}
def yoy(series,start):
    return 100*(mean(series[i] for i in range(start,start+3))/mean(series[i-12] for i in range(start,start+3))-1)

volume=series('world_trade_volume.csv','month','volume_index')
fx=series('model_dollar.csv','observation_date','TWEXBGSMTH')
titles=defaultdict(set)
rules=defaultdict(set)
for r in read('regulatory_sources.csv'):
    # Deduplicate Federal Register citations within each fiscal quarter.
    citation=' '.join(r['citation'].lower().split())
    if re.search(r'\d+\s+fed\.?\s+reg',citation):
        rules[date_month(r['date'])].add(citation)
        titles[date_month(r['date']),citation].add(r['instrument'].lower())
release_dates=[date_month(r['published']) for r in read('releases.csv')]
panel=[]
for r in read('quarterly_services.csv'):
    fy,q=int(r['fy']),int(r['q'])
    start=month(fy-1,2)+3*(q-1)
    prior=float(r['prior_comparable_m'])
    row=dict(period=f'FY{fy} Q{q}',quarter_id=start//3,
             reported=100*(float(r['services_m'])/prior-1),
             organic=100*float(r['customer_contribution_m'])/prior if r['customer_contribution_m'] else None,
             volume=yoy(volume,start),volume_l2=yoy(volume,start-6),fx=yoy(fx,start))
    for lag in (0,1,2):
        begin=start-3*lag
        row[f'c{lag}']=len(set.union(set(),*(rules[m] for m in range(begin,begin+3)))) if begin>=month(2018,2) else None
    row['publications']=sum(start-3<=m<start for m in release_dates) if start-3>=month(2015,1) else None
    row['brexit']=int(fy==2022)
    panel.append(row)
# Fixed calibration from the first eight complete fiscal quarters.
# Count named jurisdictions with a documented dictionary, and explicit
# implementation provisions in instrument titles. Counts reflect archive text.
areas={'China':r'china|chinese', 'Canada':r'canad', 'Mexico':r'mexic',
 'EU':r'european union', 'UK':r'united kingdom|british', 'Korea':r'korea',
 'Japan':r'japan', 'India':r'\bindia', 'Russia':r'russia', 'Brazil':r'brazil',
 'Turkey':r'turk(?:ey|iye)', 'Argentina':r'argentin', 'Australia':r'australi',
 'Ukraine':r'ukrain', 'Vietnam':r'viet\s?nam', 'Indonesia':r'indones',
 'Switzerland':r'swiss|switzerland', 'Israel':r'israel', 'Taiwan':r'taiwan'}
def components(start):
    citations=set.union(set(),*(rules[m] for m in range(start,start+3)))
    text=[' '.join(set.union(set(),*(titles[m,c] for m in range(start,start+3)))) for c in citations]
    return [len(citations),sum(any(re.search(p,t) for t in text) for p in areas.values()),
            sum(bool(re.search('exclusion|exception|exemption|extension|suspension|quota|staged|delay',t)) for t in text)]
base=month(2018,2)
scale=np.mean([components(base+3*i) for i in range(8)],axis=0)
for row in panel:
    start=row['quarter_id']*3+1
    for lag in (0,1,2):
        begin=start-3*lag
        vals=components(begin)
        row['raw_instruments_l'+str(lag)]=row['c'+str(lag)]
        if lag==1:
            row['named_jurisdictions_l1'],row['implementation_instruments_l1']=vals[1:] if begin>=base else (None,None)
        row['c'+str(lag)]=float(np.mean(vals/scale)) if begin>=base else None
write('quarterly_panel.csv',panel)

def fit(rows,y,fields):
    x=np.array([[1,*[r[k] for k in fields]] for r in rows],float)
    g=np.array([r[y] for r in rows])
    beta=np.linalg.lstsq(x,g,rcond=None)[0]
    residual=g-x@beta
    scores=x*residual[:,None]
    cov=scores.T@scores
    for lag in range(1,5):
        cross=scores[lag:].T@scores[:-lag];cov+=(1-lag/5)*(cross+cross.T)
    inv=np.linalg.inv(x.T@x)
    se=np.sqrt(np.maximum(0,np.diag(inv@cov@inv)*len(rows)/(len(rows)-len(beta))))
    return beta,se
def usable(y,fields):
    return [r for r in panel if all(r[k] is not None for k in [y,*fields])]
results=[]
for label,y,fields in [
    ('Primary','organic',['volume','c1']),('FX and Brexit','organic',['volume','fx','brexit','c1']),
    ('Without FY2022','organic',['volume','c1']),('Contemporaneous','organic',['volume','c0']),
    ('Two-quarter lag','organic',['volume','c2']),('Reported services','reported',['volume','c1']),
    ('Instrument count only','organic',['volume','raw_instruments_l1']),('Publication-count proxy','reported',['volume','publications'])]:
    data=usable(y,fields)
    if label=='Without FY2022':data=[r for r in data if not r['brexit']]
    b,se=fit(data,y,fields)
    results.append(dict(model=label,n=len(data),first=data[0]['period'],last=data[-1]['period'],
      intercept=b[0],beta_volume=b[1],beta_complexity=b[-1],lower=b[-1]-1.96*se[-1],upper=b[-1]+1.96*se[-1],
      approximate_p=math.erfc(abs(b[-1]/se[-1])/math.sqrt(2))))
write('quarterly_estimates.csv',results)
predictions=[]
for y in ['organic','reported']:
    data=usable(y,['volume_l2','c1'])
    for target in data:
        train=[r for r in data if r['quarter_id']<=target['quarter_id']-2]
        if len(train)<(12 if y=='organic' else 20):continue
        record=dict(target=y,period=target['period'],n_train=len(train),actual=target[y])
        for key,fields in [('volume_only',['volume_l2']),('with_complexity',['volume_l2','c1'])]:
            b,_=fit(train,y,fields)
            record[key]=float(np.dot(b,[1,*[target[k] for k in fields]]))
        predictions.append(record)
write('quarterly_predictions.csv',predictions)
scores=[]
for y in ('organic','reported'):
    rows=[r for r in predictions if r['target']==y]
    for model in ('volume_only','with_complexity'):
        errors=np.array([r[model]-r['actual'] for r in rows])
        scores.append(dict(outcome=y,model=model,n=len(rows),first=rows[0]['period'],last=rows[-1]['period'],
                           mae=float(np.mean(abs(errors))),rmse=float(np.mean(errors**2)**.5)))
write('quarterly_forecast_scores.csv',scores)
