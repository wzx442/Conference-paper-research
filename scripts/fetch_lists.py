"""Cache the eight public research-paper lists. Run from repository root."""
from pathlib import Path
import requests, concurrent.futures as cf
from datetime import datetime, timezone
out=Path("work/lists")
sites={
'ccs25':'https://www.sigsac.org/ccs/CCS2025/assets/accepted-papers.json',
'ccs26':'https://www.sigsac.org/ccs/CCS2026/program/accepted-papers.html',
'nd25':'https://www.ndss-symposium.org/ndss2025/accepted-papers/',
'nd26':'https://www.ndss-symposium.org/ndss2026/accepted-papers/',
'sp25':'https://www.sp2025.ieee-security.org/accepted-papers.html',
'sp26':'https://sp2026.ieee-security.org/accepted-papers.html',
'us25':'https://www.usenix.org/conference/usenixsecurity25/technical-sessions',
'us26':'https://www.usenix.org/conference/usenixsecurity26/technical-sessions'}
def fetch(key):
    try:
        res=requests.get(sites[key],timeout=55)
        res.raise_for_status()
        assert len(res.content)>20000
        (out/(key+(".json" if key=="ccs25" else ".html"))).write_bytes(res.content)
        print(key,res.status_code,len(res.content),res.url,flush=True)
    except Exception as err:
        print(key,str(err)[:180],flush=True)
        return False
    return True
if __name__=='__main__':
    out.mkdir(parents=True,exist_ok=True)
    with cf.ThreadPoolExecutor(4) as pool:
        if not all(list(pool.map(fetch,sites))): raise SystemExit(1)
