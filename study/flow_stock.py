"""Compute product-and-origin weighted regulatory flow and stock; Python 3.9+."""
import csv
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(newline='') as f:return list(csv.DictReader(f))
def write(name, rows):
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)

def build():
    basket={(r['origin'],r['hts10_2017']):int(r['consumption_usd_2017']) for r in read('aluminum_weights.csv')}
    total=sum(basket.values())
    def weight(keys):
        return 50*(sum(basket[k] for k in keys)/total+len(keys)/len(basket))
    news=defaultdict(set)
    transitions=defaultdict(list)
    ledger=[]
    for e in read('aluminum_events.csv'):
        keys={k for k in basket if e['origin'] in ('ALL',k[0]) and k[1].startswith(e['hs_prefix'])}
        # Union overlapping provisions from the same instrument, on its public date.
        news[e['observed'],e['source']].update(keys)
        if e['effective']:
            transitions[e['effective']].append((e['layer'],int(e['state']),keys))
        ledger.append(dict(**e,product_origin_cells=len(keys),annual_baseline_usd=sum(basket[k] for k in keys),weight=weight(keys)))
    write('weighted_actions.csv',ledger)
    state=defaultdict(set)
    rows=[]
    for startyear in range(2015,2026):
        for q,m in enumerate((2,5,8,11),1):
            start=date(startyear,m,1)
            end=date(startyear+(m>=10),(m+2)%12+1,1)
            if end>date(2025,8,1):break
            flow=sum(weight(keys) for (d,_),keys in news.items() if start.isoformat()<=d<end.isoformat())
            day=start
            stocks=[]
            while day<end:
                for layer,value,keys in transitions[day.isoformat()]:
                    if value:state[layer].update(keys)
                    else:state[layer].difference_update(keys)
                stocks.append(sum(weight(keys) for keys in state.values()))
                day+=timedelta(days=1)
            covered=set().union(*state.values())
            rows.append(dict(period=f'FY{startyear+1} Q{q}',start=start,end=end-timedelta(days=1),
                             flow=round(flow,5),stock_mean=round(sum(stocks)/len(stocks),5),
                             stock_close=round(stocks[-1],5),active_cells_close=len(covered),
                             baseline_usd_covered_close=sum(basket[k] for k in covered),
                             baseline_usd_layers_close=sum(sum(basket[k] for k in keys) for keys in state.values())))
    write('flow_stock_quarters.csv',rows)
    return rows
if __name__=='__main__':build()
