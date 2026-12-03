"""Exploratory associations, slopes per 100 index points with lag-4 HAC intervals."""
import numpy as np
from flow_stock import read, write
quarters=read('flow_stock_quarters.csv')
current={r['period']:r for r in quarters}
previous={b['period']:a for a,b in zip(quarters,quarters[1:])}
panel=[r for r in read('quarterly_panel.csv') if r['organic'] and r['period'] in previous]
results=[]
for i,r in enumerate(panel):
    r['trend']=i
for controls in (['volume'],['volume','fx','brexit'],['volume','fx','brexit','trend']):
    for timing in ('current','previous'):
        x=[];y=[]
        for r in panel:
            p=r['period'];news=(current if timing=='current' else previous)[p]
            x.append([1,*[float(r[k]) for k in controls],float(news['flow'])/100,float(previous[p]['stock_mean'])/100])
            y.append(float(r['organic']))
        x=np.array(x);y=np.array(y)
        inv=np.linalg.inv(x.T@x)
        b=np.linalg.lstsq(x,y,rcond=None)[0]
        scores=x*(y-x@b)[:,None];cov=scores.T@scores
        for lag in range(1,5):
            cross=scores[lag:].T@scores[:-lag]
            cov+=(1-lag/5)*(cross+cross.T)
        se=np.sqrt(np.diag(inv@cov@inv)*len(y)/(len(y)-len(b)))
        for idx,term in [(-2,'flow'),(-1,'stock')]:
            results.append(dict(controls='+'.join(controls),flow_timing=timing,stock_timing='previous',
                component=term,n=len(y),slope=b[idx],lower=b[idx]-1.96*se[idx],upper=b[idx]+1.96*se[idx]))
write('flow_stock_estimates.csv',results)
