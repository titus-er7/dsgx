"""Reconstruct dated regulatory inputs from USITC's public archive."""
from datetime import datetime
from html import unescape
from pathlib import Path
from urllib.request import urlopen
import re,csv,time
root=Path(__file__).resolve().parent
events=set()
for page in range(10):
    url=f'https://www.usitc.gov/harmonized_tariff_information/hts/archive/list?page={page}'
    html=urlopen(url,timeout=45).read().decode()
    for block in html.split('views-field views-field-field-hts-arch-published-date')[1:]:
        match=re.search(r'<span class="field-content">([^<]*) \(([A-Za-z]+ \d+, \d{4})\)</span>',block)
        if not match:continue
        day=datetime.strptime(match[2],'%B %d, %Y').date().isoformat()
        if not '2015'<=day<='2026-12-02':continue
        for t,cite in re.findall(r'</svg>\s*([^<]+?)\s*\(<a [^>]+>([^<]+)</a>',block):
            events.add((day,unescape(match[1]),unescape(t).strip(),unescape(cite).strip(),url))
    time.sleep(1)
with (root/'regulatory_sources.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['date','edition','instrument','citation','archive']);w.writerows(sorted(events))
