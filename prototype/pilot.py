"""Uji pencarian offline. ID nama berkas dipakai untuk evaluasi sesudah pemeringkatan."""
from pathlib import Path
import json
from app import clean_image, features, match, eligible

folder = Path(__file__).resolve().parents[1] / 'data/private'
paths = list(folder.glob('pre_*.jpg'))
queries = list(folder.glob('post_*.jpg'))
if not paths or not queries or len(paths)+len(queries)>300:
    raise ValueError('Memerlukan pre dan post, maksimum 300 berkas gambar.')

index = [(p,features(clean_image(p.read_bytes(),960))) for p in paths]
rows = []
for path in sorted(queries):
    base = features(clean_image(path.read_bytes()))
    results = []
    for candidate, desc in index:
        points,spread=match(base,desc)
        results.append(dict(file=candidate.name,points=points,spread=spread))
    results.sort(key=lambda c:(eligible(c),c['points'],c['spread']),reverse=True)
    best=results[0]
    others = [r for r in results if r['file'] != path.name.replace('post_', 'pre_', 1)]
    rows.append(dict(query=path.name,top=best,pass_visual=eligible(best),
                     alternate_pass=any(eligible(r) for r in others),
                     same_id=best['file']==path.name.replace('post_', 'pre_',1)))
report={'basis':'Identitas berkas, verifikasi asal masih diperlukan. Uji lokal tanpa model bahasa dan tanpa pencarian daring.',
        'queries':len(rows),'same_id':sum(r['same_id'] for r in rows),
        'pass_visual':sum(r['pass_visual'] for r in rows),
        'alternate_pass':sum(r['alternate_pass'] for r in rows),'results':rows}
print(json.dumps(report,indent=2))
Path(__file__).with_name('hasil-pilot-lokal.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
