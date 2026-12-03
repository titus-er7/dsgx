"""Retrospective Section 301 list-launch index and fiscal-year comparisons."""
import csv
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
NAMES = ['actions','reporting_line_events','baseline_usd_bn','origins','implementation_checks']
def read(file):
    with (ROOT/file).open(newline='') as f:
        return list(csv.DictReader(f))
def write(file, rows):
    with (ROOT/file).open('w', newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def build():
    actions=read('trade_actions.csv')
    series={r['observation_date']:float(r['A255RX1Q020SBEA']) for r in read('real_goods_imports.csv')}
    def volume(year):
        # Calendar Q1-Q4 overlap eleven months of the Feb-Jan fiscal year.
        return mean(series[f'{year}-{m:02}-01'] for m in (1,4,7,10))
    panels=[]
    for year in (2018,2019):
        selected=[a for a in actions if f'{year}-02' <= a['date'] < f'{year+1}-02']
        values=[len(selected),sum(int(a['affected_reporting_lines']) for a in selected),
                sum(float(a['baseline_imports_usd_bn']) for a in selected),len({a['origin'] for a in selected}),
                sum(int(a[k]) for a in selected for k in ('origin_test','entry_date_test','product_exclusion_process'))]
        if not panels:
            baseline=values
        ratios=[v/b for v,b in zip(values,baseline)]
        panels.append(dict(fiscal_year=year+1,**dict(zip(NAMES,values)),
                           index=round(100*mean(ratios),1),
                           exposure_only=round(100*ratios[2],1),
                           exclude_implementation=round(100*mean(ratios[:4]),1),
                           real_import_yoy_pct=round(100*(volume(year)/volume(year-1)-1),2)))
    write('trade_index.csv',panels)
    # Company-disclosed new/existing customer contribution divided by prior services.
    bridge=[]
    for fy,prev,current,contribution in [(2025,520.9,590.2,29.7),(2026,590.2,677.2,37.0)]:
        bridge.append(dict(fiscal_year=fy,services_usd_m=current,reported_yoy_pct=round(100*(current/prev-1),2),
                           customer_growth_usd_m=contribution,customer_growth_pct=round(100*contribution/prev,2),
                           real_import_yoy_pct=round(100*(volume(fy-1)/volume(fy-2)-1),2)))
    write('services_bridge.csv',bridge)
    return panels,bridge

def exhibit():
    panel,bridge=build()
    rows=''.join('<tr>'+''.join(f'<td>{v}</td>' for v in [p['fiscal_year'],*[p[k] for k in NAMES],p['index'],p['real_import_yoy_pct']])+'</tr>' for p in panel)
    recent=''.join('<tr>'+''.join(f'<td>{v}</td>' for v in p.values())+'</tr>' for p in bridge)
    return f"""<h2>Trade complexity and Descartes revenue</h2><p><strong>Historical pilot · U.S. Section 301 tariffs on Chinese goods.</strong> Four list launches provide a comparable set of actions with observed product coverage and published import values. The index measures the new implementation workload associated with those launches. Continuing compliance, later rate changes, renewals and reversals fall outside this cohort.</p>
<table><caption>List launches by Descartes fiscal year ending January 31</caption><tr><th>FY</th><th>Actions</th><th>Product line events</th><th>Baseline imports ($bn)</th><th>Origins</th><th>Implementation checks</th><th>Index</th><th>Real imports YoY (%)¹</th></tr>{rows}</table>
<p>Each action introduced a duty on an enumerated list. Product coverage counts affected statistical reporting lines with baseline trade. Exposure uses average annual imports from China in 2016–17, holding the valuation period fixed. List 3 combines both rows of USITC table 6.1. Exposure is gross baseline value at launch, before individual exclusions. An origin counts once per fiscal year. Each list earns one implementation check each for an origin condition, entry-date condition and product exclusion process. Reviews of multiple exclusions within a list receive the same weight as a single process. <a href="https://www.usitc.gov/publications/332/pub5405.pdf#page=162">USITC, table 6.1</a> · <a href="https://ustr.gov/sites/default/files/files/reports/2025/USTR%202025%20Trade%20Enforcement%20Priorities%20Report%20FINAL.pdf">USTR list and exclusion history</a></p>
<p>Each of the five columns is divided by its FY2019 value and equally weighted, with FY2019 set to 100. FY2020 scores {panel[1]['index']}. Weighting only dollars gives {panel[1]['exposure_only']}. Dropping the implementation component gives {panel[1]['exclude_implementation']}. Geography is constant in this cohort and the check count moves with frequency. The index measures a smaller second wave of launches while earlier tariffs remained in force.</p>
<p><strong>Same-period revenue comparison.</strong> FY2020 services revenue rose $43.2m, from $241.5m to $284.7m, while the launch index fell. Descartes attributed about $29.4m of the increase to FY2020 acquisitions. The remaining $13.8m (5.7% of prior services revenue) includes the full-year contribution of earlier deals. ¹Real U.S. goods import growth was {panel[1]['real_import_yoy_pct']}% in calendar 2019. Calendar years overlap eleven months of the fiscal year. The volume measure uses the average of four BEA seasonally adjusted quarterly levels in chained dollars. Two fiscal years and a partial acquisition bridge cannot identify a tariff coefficient. <a href="https://www.descartes.com/content/media/documents/2021-03/FY2021%20Q4.pdf">Descartes annual report, revenue by type</a> · <a href="https://fred.stlouisfed.org/series/A255RX1Q020SBEA">BEA real goods imports via FRED</a></p>
<h3>What management attributed to customer growth</h3><table><tr><th>FY</th><th>Services ($m)</th><th>Reported YoY (%)</th><th>New/existing customer contribution ($m)</th><th>Contribution / prior services (%)</th><th>Real imports YoY (%)¹</th></tr>{recent}</table><p>Descartes attributed $37m of FY2026 services growth to new and existing customers and named global trade intelligence and transportation management as drivers. The company separately identified $26.6m from the full-year effect of FY2025 acquisitions. The customer contribution gives a closer proxy for organic growth, although it combines products and lacks a constant-currency adjustment. The share attributable to tariffs remains undisclosed. <a href="https://www.descartes.com/sites/default/files/media/documents/2026-03/Q4FY26%20Shareholder%20Report%20Final.pdf">Descartes FY2026 shareholder report, pp. 10–11</a></p>
<p><strong>Stock-pitch implication.</strong> The company links trade intelligence sales to services growth. The launch cohort shows that large dollar exposure can coincide with slower new regulatory activity. Estimating incremental demand requires quarterly coverage across origins and programs, consistent acquisition and FX bridges, and a lagged comparison against a volume-only forecast. The 2025 schedule flags below lack comparable import-dollar mappings, so their scale cannot be spliced onto the historical index.</p>"""
