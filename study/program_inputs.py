"""Prepare the fixed basket and vintage extracts from official source downloads.
Usage: python program_inputs.py IMDB1712.ZIP rimpMvQd.xlsx list1-pdf-text.txt
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent


def write(name, columns, rows):
    with (ROOT / name).open('w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(columns)
        writer.writerows(rows)


def build(census, fed, list_text):
    text = Path(list_text).read_text().split('subheadings:', 1)[-1]
    text = text[text.index('2845.90.00 8411.99.10'):].split('ANNEX B')[0]
    codes = {v.replace('.', '') for v in re.findall(r'\b\d{4}\.\d{2}\.\d{2}\b', text)}
    # The final Annex A entry is the whole six-digit subheading 9033.00.
    assert len(codes) == 817 and '9033.00' in text
    values = Counter()
    with ZipFile(census) as archive, archive.open('IMP_DETL.TXT') as detail:
        for row in detail:
            hs, origin = row[:10].decode(), row[10:14].decode()
            if origin == '5700' and (hs[:8] in codes or hs.startswith('903300')):
                group = '301_EV' if hs.startswith('870380') else '301_other'
            elif origin in ('1220', '2010') and hs[:4] in {'7208','7601','7604','7605','7606','7607','7608','7609','8703'}:
                country = 'CA' if origin == '1220' else 'MX'
                family = 'vehicles' if hs.startswith('8703') else ('steel' if hs.startswith('7208') else ('al760110' if hs.startswith('760110') else 'alother'))
                group = country + '_' + family
            elif origin == '5520' and hs.startswith('610910'):
                group = 'VN_shirts'
            else:
                continue
            assert row[22:28] == b'201712'
            values[group, hs] += int(row[403:418])
    write('program_basket.csv', ['basket','hts10','usd_2017'], [(g,h,v) for (g,h),v in sorted(values.items()) if v>0])
    matrix = list(load_workbook(fed, read_only=True, data_only=True).active.values)
    sources = list(csv.DictReader((ROOT/'quarterly_services.csv').open()))
    out = []
    for r in sources:
        if not r['customer_contribution_m']:
            continue
        year, month = int(r['fy'])-1, 3*int(r['q'])-1
        vintage = f'RIMP{year%100:02}M{month-1}'
        col = matrix[0].index(vintage)
        i = max(i for i in range(1,len(matrix)) if isinstance(matrix[i][col], (float,int)))
        out.append((f'{year}-{month:02}-01', vintage, matrix[i][0], matrix[i][col], matrix[i-4][0], matrix[i-4][col]))
    write('program_import_vintages.csv',['origin','vintage','latest_quarter','real_imports','year_ago_quarter','year_ago_imports'],out)


if __name__ == '__main__':
    build(*sys.argv[1:])
