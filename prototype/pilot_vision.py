"""Uji sembilan post dengan Google Cloud Vision Web Detection."""
import os
import sys
from getpass import getpass
from pilot_lens import run

if __name__ == '__main__':
    if sys.argv[1:] != ['--kirim-post-ke-vision']:
        sys.exit('Gunakan --kirim-post-ke-vision untuk mengirim 9 post ke Google Cloud Vision.')
    key = os.environ.get('GOOGLE_VISION_API_KEY', '').strip()
    if not key:
        if not sys.stdin.isatty():
            sys.exit('Jalankan dari terminal interaktif untuk memasukkan kunci.')
        key = getpass('Kunci Google Cloud Vision (tersembunyi): ').strip()
    if not key:
        sys.exit('Dibatalkan karena kunci kosong.')
    run(vision_key=key)
