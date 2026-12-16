"""Pilot dua tahap. Hanya kata kunci yang sudah diperiksa dikirim ke katalog."""
import base64
import json
import hashlib
import datetime
from pathlib import Path
import app
import sys
import time
from urllib.error import HTTPError

def retry(provider):
    def search(phrase):
        for attempt in range(3):
            try:
                return list(provider(phrase))
            except Exception as exc:
                print(provider.__name__, type(exc).__name__, str(exc)[:120],flush=True)
                if attempt==2 or isinstance(exc,HTTPError) and exc.code in (401,403,429):
                    raise
                time.sleep(2**attempt)
    return search


root=Path(__file__).resolve().parent
data=root.parent/'data/private'
phrases=json.loads((root/'kueri-pilot-daring.json').read_text())
report={'start':datetime.datetime.now().astimezone().isoformat(),'mode':'Wikimedia Commons + Openverse','model':app.MODEL,'min_points':app.MIN_POINTS,'min_spread':app.MIN_SPREAD,'queries':[]}
assert list(phrases)==[f'post_{i}.jpg' for i in range(1,10)]
raw_rank=app.rank
images={}
def record(item,base):
    result=raw_rank(item,base)
    if result:
        buf=base64.b64decode(result['image'])
        sha=hashlib.sha256(buf).hexdigest()
        images[sha]=buf
        result['sha256']=sha
        result['image_url']=item[0]
        current.append({k:v for k,v in result.items() if k!='image'})
    return result

def save(name):
    (root/name.replace('.json',suffix+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

suffix=''
if '--retry' in sys.argv:
    original=json.loads((root/'hasil-pilot-daring.json').read_text(encoding='utf8'))
    phrases={r['query']:r['phrase'] for r in original['queries'] if r.get('errors') or r.get('error')}
    suffix='-ulang'
    app.commons=retry(app.commons)
    app.openverse=retry(app.openverse)
app.rank=record
for name,phrase in phrases.items():
    current=[]
    app.keywords=lambda img:phrase
    row={'query':name,'phrase':phrase}
    try:
        result=app.analyze((data/name).read_bytes(),'public','')
        top=result.pop('candidates')
        row.update(result)
        row['accepted']=top[result['selected']]['sha256'] if 'selected' in result else None
        row['top3']=[c['sha256'] for c in top]
    except RuntimeError as e:
        row['error']=str(e)
    row['results']=sorted(current,key=lambda x:(app.eligible(x),x['points'],x['spread']),reverse=True)
    report['queries'].append(row)
    print(name,row.get('found'),row.get('checked'),row.get('errors'),row.get('error'),flush=True)
report['frozen']=datetime.datetime.now().astimezone().isoformat()
save('peringkat-daring.json')
# Tahap verifikasi hanya berjalan setelah seluruh hasil pencarian tersimpan.
for row in report['queries']:
    ref=data/row['query'].replace('post_','pre_')
    base=app.features(app.clean_image(ref.read_bytes()))
    for c in row['results']:
        n,s=app.match(base,app.features(images[c['sha256']]))
        c['vs_pre']={'points':n,'spread':s}
        c['passes_pre']=app.eligible(c['vs_pre'])
    row['matches_pre']=sum(c['passes_pre'] for c in row['results'])
    row['verified_visual']=any(c['passes_pre'] and c['sha256']==row.get('accepted') for c in row['results'])
    print(row['query'],row['matches_pre'],row['verified_visual'],max([c['vs_pre']['points'] for c in row['results']],default=None))
report['end']=datetime.datetime.now().astimezone().isoformat()
save('hasil-pilot-daring.json')
