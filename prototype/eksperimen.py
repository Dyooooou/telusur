"""Persiapan dan evaluasi lokal. Tidak memanggil layanan pencarian."""
import csv
import json
import sys
from urllib.parse import urlsplit
import pilot_lens as pilot
from pilot_lens import ROOT, DATA, app

BASE = ROOT / 'Lens-manual'
INPUT = BASE / 'Unggah'
OUT = BASE / 'Kandidat'
TAGS = ('lens-manual', 'lens', 'vision')


def prepare():
    INPUT.mkdir(parents=True, exist_ok=True)
    for i in range(1, 10):
        name = f'post_{i}.jpg'
        img = app.clean_image((DATA / name).read_bytes())
        path = INPUT / name
        if path.exists() and path.read_bytes() != img:
            raise ValueError(f'{name} berubah. Arsipkan folder Lens-manual sebelum mengulang.')
        path.write_bytes(img)
        (OUT / f'post_{i}').mkdir(parents=True, exist_ok=True)


class Manual:
    def search(self, query):
        name = f'post_{self.index}'
        if query != (INPUT / (name + '.jpg')).read_bytes():
            raise ValueError(f'Input berbeda untuk {name}')
        folder = OUT / name
        files = sorted(p for p in folder.iterdir() if p.suffix.lower() in ('.jpg','.jpeg','.webp','.png'))
        empty = (folder / 'nihil.txt').is_file()
        if not files and not empty:
            raise ValueError(f'{name} belum diisi. Tambahkan kandidat atau nihil.txt bila pencarian tanpa hasil.')
        if files and empty:
            raise ValueError(f'{name} berisi kandidat dan nihil.txt sekaligus.')
        if len(files) > app.MAX_CANDIDATES:
            raise ValueError(f'Terlalu banyak kandidat di {name}. Maksimal {app.MAX_CANDIDATES}.')
        rows = []
        for p in files:
            raw = p.read_bytes()
            app.clean_image(raw)
            link = p.with_suffix('.txt')
            url = link.read_text(encoding='utf-8-sig').strip() if link.exists() else ''
            if url and (not url.startswith('https://') or not urlsplit(url).hostname or any(c.isspace() for c in url)):
                raise ValueError(f'Periksa URL dalam {link}')
            rows.append((raw, url or p.resolve().as_uri(), p.name))
        return rows


def compare():
    reports = {}
    for tag in TAGS:
        file = ROOT / f'hasil-pilot-{tag}.json'
        if file.exists():
            data = json.loads(file.read_text(encoding='utf8'))
            if not data.get('finished') or len(data['queries']) != 9:
                raise ValueError(f'Laporan belum lengkap: {file.name}')
            reports[tag] = data
    rows = []
    for i in range(9):
        identities = set()
        for tag in TAGS:
            name = f'post_{i+1}.jpg'
            if tag not in reports:
                rows.append([name, tag, 'Belum ada laporan lengkap'] + [''] * 7)
                continue
            data = reports[tag]
            q = data['queries'][i]
            if q['query'] != name:
                raise ValueError(f'Urutan data berbeda pada {tag}')
            identities.add((q['sha256'], q.get('reference_sha256'), tuple(data['thresholds']), q['model']))
            pick = q.get('selected')
            selected = q['results'][pick] if pick is not None else {}
            rows.append([name, tag, q.get('warning') or 'Selesai', q['checked'],
                         ' '.join(map(str,q['matches'])) or '-', pick+1 if pick is not None else '-',
                         'Ya' if q['accepted_match'] else 'Tidak', selected.get('url',''),
                         q.get('review',{}).get('label',''), data['started']])
        if len(identities) > 1:
            raise ValueError(f'Data, model atau ambang berbeda untuk {name}. Perbandingan dihentikan.')
    with (ROOT / 'Perbandingan.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['Input','Metode','Status','Diperiksa','Peringkat cocok dengan pre','Pilihan sistem',
                         'Pilihan cocok dengan pre','Tautan pilihan','Makna','Waktu mulai'])
        writer.writerows(rows)
    for tag, report in reports.items():
        print(tag, sum(q['accepted_match'] for q in report['queries']), '/ 9 pilihan cocok secara visual')
    print('Perbandingan.csv tersimpan. Kecocokan visual belum membuktikan sumber asli.')


if __name__ == '__main__':
    if sys.argv[1:] == ['siapkan']:
        prepare()
    elif sys.argv[1:] == ['manual']:
        manual = Manual()
        for i in range(1,10):
            manual.index = i
            manual.search(app.clean_image((DATA / f'post_{i}.jpg').read_bytes()))
        pilot.run(manual=manual)
        compare()
    elif sys.argv[1:] == ['bandingkan']:
        compare()
    else:
        sys.exit('Pilih siapkan, manual, atau bandingkan.')
