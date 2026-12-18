"""Extract main-track records. Keep source bylines, including affiliations where provided."""
from collections import Counter
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import urljoin,quote
from fetch_lists import out,sites
from datetime import datetime,timezone
import json,re,unicodedata,csv
def clean(s):
    return ' '.join(s.replace('\u200b','').replace('\xad','').split())
def txt(x):
    return clean(x.get_text(' ')) if x else ''
def norm(t):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',t).lower().replace('∞','infinity'))
def write(name,rows):
    with Path(name).open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def extract(k):
    src=sites[k]
    meta=out/(k+('.json' if k=='ccs25' else '.html'))
    raw=meta.read_text(encoding='utf-8-sig')
    if k=='ccs25':
        for cycle,li in json.loads(raw).items():
            for item in li:
                yield cycle,re.sub(r'^\(#\d+\)\s*','',item['title']),item['full'],item['url']
        return
    doc=BeautifulSoup(raw,'lxml')
    if k=='ccs26':
        for table in doc.select('table'):
            for tr in table.select('tr'):
                cells=tr.select('td')
                if len(cells)==2:
                    yield txt(table.find_previous(['h2','h3'])),txt(cells[0]),clean(', '.join(cells[1].stripped_strings)),None
    elif k.startswith('nd'):
        for a in doc.select('h2 a[href*="/ndss-paper/"]'):
            yield '',txt(a),txt(a.parent.parent.select_one('.pt-cv-ctf-value')),a['href']
    elif k.startswith('sp'):
        for block in doc.select('.list-group-item'):
            a=block.select_one('a[aria-expanded]')
            pane=block.find_parent(class_='tab-pane')
            byline=block.select_one('.authorlist')
            if byline:
                for x in byline.select('sup'): x.decompose()
                if byline.br:
                    for x in list(byline.br.next_siblings):x.extract()
            yield pane['id'] if pane else 'Accepted Cycle 1 2025',txt(a),txt(byline).replace(' ,',','),None
    elif k.startswith('us'):
        for session in doc.select('article.node-session'):
            name=txt(session.h2)
            if name.startswith(('Enigma Track','Discussion with the Winners')):continue
            for paper in session.select('article.node-paper'):
                a=paper.h2.a
                yield name,txt(a),txt(paper.select_one('.field-name-field-paper-people-text')),urljoin(src,a['href'])
if __name__=='__main__':
    rows=[];audit=[]
    for k,src in sites.items():
        conf={'cc':'CCS','nd':'NDSS','us':'USENIX Security','sp':'IEEE S&P'}[k[:2]]
        year=int('20'+k[-2:])
        items=list(extract(k))
        print(k,len(items),len(set(norm(i[1]) for i in items)),sum(not i[2] for i in items),items[0][0],items[-1][0])
        audit.append(dict(conference=conf,year=year,count=len(items),source=src,accessed_utc=datetime.fromtimestamp((out/(k+('.json' if k=='ccs25' else '.html'))).stat().st_mtime,timezone.utc).isoformat()))
        for idx,(group,title,byline,url) in enumerate(items,1):
            title=clean(title)
            link=url or src+'#:~:text='+quote(title,safe='').replace('-','%2D')
            rows.append(dict(id=k+'-'+str(idx).zfill(3),conference=conf,year=year,title=title,authors=clean(byline),cycle_or_session=group,link=link,link_type='论文页' if url else '官网清单',source=src))
        if k.startswith('us') and (out/(k+'.toc')).exists():
            toc=(out/(k+'.toc')).read_text(encoding='utf8')
            assert len(items)==len(re.findall(r'(?:\.\s*){2,}(\d+)\s*$',toc,re.M))
            nt=norm(toc)
            for _,title,*_ in items:
                assert norm(title) in nt,title
    seen=Counter(norm(r['title']) for r in rows)
    print(len(rows),'dups',[(r['id'],r['title']) for r in rows if seen[norm(r['title'])]>1])
    print('missing',[(r['id'],r['title']) for r in rows if not r['authors'] or not r['link'].startswith('https://')][:10])
    assert len(seen)==len(rows) and all(r['authors'] and r['title'] and r['link'].startswith('https://') for r in rows)
    write('work/records.csv',rows)
    write('data/full_sources.csv',audit)
