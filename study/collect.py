"""Fetch the 2025 HTS archive with the standard library."""
import gzip
import re
import time
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urljoin

root = Path(__file__).resolve().parent / "data"
base = "https://www.usitc.gov"
archive = base + "/harmonized_tariff_information/hts/archive/list"
for page in range(3):
    html = urlopen(f"{archive}?year=2025&page={page}", timeout=45).read().decode()
    links = re.findall(r'href="([^"]+\.csv)"', html)
    for link in links:
        match = re.search(r'2025_(?:revision_(\d+)|basic_edition)_csv', link)
        if not match:
            continue
        path = root / f"hts_2025_rev{int(match[1] or 0)}.csv.gz"
        if path.exists():
            continue
        time.sleep(1)
        data = urlopen(urljoin(base, link), timeout=45).read()
        if b'HTS Number' not in data[:60]:
            raise ValueError(link)
        path.write_bytes(gzip.compress(data, mtime=0))
