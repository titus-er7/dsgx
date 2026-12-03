"""Catalog dated USITC releases and their linked policy documents."""
from datetime import datetime
from html import unescape
from pathlib import Path
from urllib.request import urlopen
import csv
import re
import time

root = Path(__file__).resolve().parent
rows = {}
for page in range(12):
    url = f"https://www.usitc.gov/harmonized_tariff_information/hts/archive/list?page={page}"
    html = urlopen(url, timeout=40).read().decode()
    blocks = html.split('views-field views-field-field-hts-arch-published-date')[1:]
    if not blocks:
        break
    for block in blocks:
        entry = re.search(r'<span class="field-content">([^<]*) \(([A-Za-z]+ \d+, \d{4})\)</span>', block)
        if not entry:
            continue
        title, date = entry.groups()
        day = datetime.strptime(date,'%B %d, %Y').date().isoformat()
        if '2015-01-01' <= day <= '2026-12-02':
            rows[(day,title)] = url
    if entry and day < '2015':
        break
    time.sleep(1)
with (root/'releases.csv').open('w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['published','edition','archive'])
    for (day,title),url in sorted(rows.items()):
        writer.writerow([day,unescape(title),url])
