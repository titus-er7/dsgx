"""Research exhibits used by the offline HTML report."""
import csv
import json
import re
from collections import Counter, defaultdict
from html import escape

def exhibits(root):
    with (root/'releases.csv').open() as f:
        dates=[row['published'] for row in csv.DictReader(f)]
    counts=Counter(d[:4] for d in dates)
    annual=''.join(f'<tr><th>{y}</th><td>{n}</td></tr>' for y,n in sorted(counts.items()))
    with (root/'changes.csv').open() as f:
        groups=defaultdict(list)
        for row in csv.DictReader(f):
            groups[row['revision'],row['code']].append(row)
    def plain(s):
        return re.sub(r'</?(?:sub|sup)>','',s)
    markup=sum(all(r['change']=='modified' and plain(r['previous'])==plain(r['current']) for r in g) for g in groups.values())
    matched=sum(d.startswith('2025') and d[5:]<='12-02' for d in dates)
    return f"""<h2>How much changed?</h2><p>Of {len(groups):,} flagged code–revision pairs, {markup:,} differed only in superscript or subscript markup after the initial cleaning. That leaves <strong>{len(groups)-markup:,} candidates for substantive review</strong>, including additions and deletions. One legal instrument can affect many codes. Renumbering, spelling and changed reporting detail still require judgment. A change in an unnumbered legal note can also escape this comparison.</p>
<details><summary>Annual U.S. tariff schedule publications, 2015–2026</summary><table><tr><th>Publication year</th><th>Dated editions in archive</th></tr>{annual}</table></details>
<p>The archive lists {counts['2024']} editions published in calendar 2024 and {counts['2025']} in 2025. Through December 2, the comparable counts were {matched} in 2025 and {counts['2026']} in 2026. Publication frequency varies markedly. This series counts archived releases, including basic editions, by publication date. Archive coverage varies historically. <a href="https://www.usitc.gov/harmonized_tariff_information/hts/archive/list">USITC archive</a></p>
<h2>What was the trade exposure?</h2><p>USITC measured monthly imports subject to Section 232 or 301 tariffs at $9.9bn to $25bn over the period it studied in 2018–21. Its separate series below tracks imports from China in product categories covered by Section 301, including years before those tariffs took effect. Values reflect changes in purchasing and sourcing as well as policy. <a href="https://www.usitc.gov/publications/332/pub5405.pdf">USITC publication 5405, pp. 52 and 137, table 6.2</a></p>
<table><tr><th>Year</th><th>U.S. imports from China in covered categories ($bn)</th></tr>{''.join(f'<tr><td>{y}</td><td>{v}</td></tr>' for y,v in enumerate([271.7,311.3,345.4,270.5,243.4,265.1],2016))}</table>
<p>For Descartes, changes in exclusions, origin and effective dates give customers a reason to refresh trade content. A customer might also import fewer goods or already receive all updates under a flat subscription. A financial test requires new bookings, renewal prices or usage for exposed customers and a comparable group with lower exposure. Consolidated reported services growth combines several businesses and acquisitions.</p>"""

def calculator():
    return """<h2>What would move quarterly revenue by 1%?</h2><p>At the July 2026 quarterly revenue base of $201.1m, a $400 monthly premium would require 1,676 paying customers active for the full quarter. Change either assumption below. Prices and customer counts are illustrative. The calculation assumes incremental fees, full collection and no churn or discounts.</p>
<label>Paying AI customers <input id="accounts" type="number" min="0" step="1" value="2000"></label>
<label>Monthly premium per customer ($) <input id="price" type="number" min="0" value="400"></label>
<p><output id="scenario" aria-live="polite"></output></p><script>
function scenario(){const a=document.getElementById('accounts'),p=document.getElementById('price'),o=document.getElementById('scenario');if(!a.value||!p.value||!a.validity.valid||!p.validity.valid){o.textContent='Enter a valid customer count and monthly price.';return}const monthly=a.valueAsNumber*p.valueAsNumber;o.textContent='Annual run rate $'+(monthly*12/1e6).toFixed(2)+'m · Full quarter $'+(monthly*3/1e6).toFixed(2)+'m · '+(100*monthly*3/201.1e6).toFixed(2)+'% of baseline quarterly revenue.'}
for(const id of ['accounts','price']) document.getElementById(id).addEventListener('input',scenario);scenario()</script>"""
