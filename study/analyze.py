"""Rebuild offline exhibits from the adjacent USITC releases and DOT snapshot."""
from pathlib import Path
from collections import Counter
import csv
import gzip
import hashlib
from html import unescape
import json
import random
import re

root = Path(__file__).resolve().parent
data = root / "data"
fields = ["Description","General Rate of Duty","Special Rate of Duty","Column 2 Rate of Duty","Additional Duties"]
def normalized(value):
    plain = re.sub(r"</?(?:i|il|b|em|strong|u)>", "", value, flags=re.I)
    return " ".join(unescape(plain).split())

def schedule(path):
    result = {}
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            code = row["HTS Number"].strip()
            if not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}(?:\.\d{2})?", code):
                continue
            if code in result:
                raise ValueError(f"Duplicate code {code} in {path}")
            result[code] = {f:normalized(row[f]) for f in fields}
    return result

paths = sorted(data.glob("hts_2025_rev*.csv.gz"),key=lambda p:int(re.search(r'rev(\d+)',p.name)[1]))
previous = {}
counts = Counter()
with (root/"changes.csv").open("w",newline="") as stream:
    out = csv.writer(stream)
    out.writerow(["revision","code","change","field","previous","current"])
    last = None
    for path in paths:
        rev = int(re.search(r'rev(\d+)',path.name)[1])
        current = schedule(path)
        if last == rev-1:
            for code in sorted(previous.keys() | current.keys()):
                old, new = previous.get(code), current.get(code)
                change = "added" if old is None else "removed" if new is None else "modified"
                if old == new:
                    continue
                counts[(rev,change)] += 1
                for f in fields:
                    before, after = (old or {}).get(f,""), (new or {}).get(f,"")
                    if before != after or (change!="modified" and f=="Description"):
                        out.writerow([rev,code,change,f,before,after])
        previous, last = current, rev

brokers = {r["usdot_number"]:r for r in json.loads((data/"brokers.json").read_text())}
sample = random.Random(42).sample(sorted(brokers,key=int),100)
with (root/"sample.csv").open("w",newline="") as stream:
    out = csv.writer(stream)
    out.writerow(["draw","usdot","legal_name","city","state"])
    for i,k in enumerate(sample,1):
        r=brokers[k]
        out.writerow([i,k,r["legal_name"],r.get("bus_city",""),r.get("bus_state_code","")])

summary = {"unique_us_brokers":len(brokers),"revisions":[p.name for p in paths],
           "code_events":{f"{r}/{kind}":n for (r,kind),n in sorted(counts.items())},
           "sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [*paths,data/"brokers.json"]}}
(root/"summary.json").write_text(json.dumps(summary,indent=2))
print("Schedules:",len(paths),"code events:",sum(counts.values()),"by type:",{s:sum(n for (_,k),n in counts.items() if k==s) for s in ("added","removed","modified")})
