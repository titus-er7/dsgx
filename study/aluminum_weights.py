"""Extract the fixed 2017 basket. Pass the December 2017 Census IMDB ZIP."""
import csv
from collections import Counter
from pathlib import Path
import sys
from zipfile import ZipFile

headings = {'7601', '7604', '7605', '7606', '7607', '7608', '7609'}
values = Counter()
with ZipFile(sys.argv[1]) as archive, archive.open('IMP_DETL.TXT') as detail:
    for row in detail:
        code, origin = row[:10].decode(), row[10:14].decode()
        if origin in ('1220','2010') and code[:4] in headings:
            if row[22:28] != b'201712':
                raise ValueError('Unexpected snapshot month')
            values[origin,code] += int(row[403:418])
with Path(__file__).with_name('aluminum_weights.csv').open('w',newline='') as f:
    w=csv.writer(f); w.writerow(['origin','hts10_2017','consumption_usd_2017'])
    for (origin,code),value in sorted(values.items()):
        if value>0: w.writerow([{'1220':'CA','2010':'MX'}[origin],code,value])
