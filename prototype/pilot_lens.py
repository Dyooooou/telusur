"""Simpan semua peringkat sebelum membaca satu pun berkas acuan."""
from pathlib import Path
from datetime import datetime
import base64, hashlib, json, sys
import app
from lens import Lens

ROOT=Path(__file__).resolve().parent
DATA=ROOT.parent/'data/private'
def stamp():
    return datetime.now().astimezone().isoformat()

def save(path, content):
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(content, ensure_ascii=False, indent=2),encoding='utf8')
    temp.replace(path)

def run(*,vision_key=None,manual=None):
    from contextlib import nullcontext
    if manual is not None and vision_key is not None:
        raise ValueError('Pilih satu layanan.')
    if vision_key is not None and not vision_key.strip():
        raise ValueError('Kunci Vision kosong.')
    tag='vision' if vision_key else 'lens-manual' if manual else 'lens'
    mode='google' if vision_key else 'lens'
    ledger=ROOT/f'peringkat-{tag}.json'
    report={'started':stamp(),'provider':'Google Cloud Vision Web Detection' if vision_key else 'Google Lens','query_source':'post only',
            'thresholds':[app.MIN_POINTS,app.MIN_SPREAD],'queries':[]}
    previews={}
    if manual:
        report['provider']='Google Lens manual'
    with (nullcontext(manual) if vision_key or manual else Lens()) as lens:
        for i in range(1,10):
            name=f'post_{i}.jpg'
            raw=(DATA/name).read_bytes()
            if manual:
                manual.index=i
            ranked=[]
            try:
                result=app.analyze(raw,mode,vision_key or '',lens_session=lens,record=ranked)
            except Exception as exc:
                report['blocked']={'query':name,'reason':str(exc)}
                save(ROOT/f'{tag}-terhenti.json',report)
                raise
            result.pop('candidates')
            result.update(query=name,sha256=hashlib.sha256(raw).hexdigest(),results=ranked)
            for item in ranked:
                pic=base64.b64decode(item.pop('image'))
                sha=hashlib.sha256(pic).hexdigest()
                previews[sha]=pic
                item['sha256']=sha
            report['queries'].append(result)
            print(name,len(ranked),result.get('selected'),flush=True)
    if len(report['queries'])!=9:
        raise RuntimeError('Pencarian belum lengkap.')
    report['frozen']=stamp()
    save(ledger,report)
    report['ranking_sha256']=hashlib.sha256(ledger.read_bytes()).hexdigest()
    for i,r in enumerate(report['queries'],1):
        ref=(DATA/f'pre_{i}.jpg').read_bytes()
        r['reference_sha256']=hashlib.sha256(ref).hexdigest()
        reference=app.features(app.clean_image(ref))
        for item in r['results']:
            points,spread=app.match(reference,app.features(previews[item['sha256']]))
            item['vs_pre']=dict(points=points,spread=spread)
            item['visual_match']=app.eligible(item['vs_pre'])
        r['matches']=[j+1 for j,c in enumerate(r['results']) if c['visual_match']]
        r['accepted_match']=r.get('selected',-1)+1 in r['matches']
        print(r['query'],r['matches'],r['accepted_match'],flush=True)
    report['finished']=stamp()
    save(ROOT/f'hasil-pilot-{tag}.json',report)

if __name__=='__main__':
    if sys.argv[1:]!=['--kirim-post-ke-google']:
        sys.exit('Konfirmasi pengiriman sembilan post ke Google Lens dengan --kirim-post-ke-google')
    run()
