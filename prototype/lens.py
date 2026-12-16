import base64
import json
import subprocess
from pathlib import Path

class Lens:
    def __enter__(self):
        self.proc = subprocess.Popen(['node', str(Path(__file__).with_name('lens.cjs'))],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        return self

    def search(self, image):
        self.proc.stdin.write(base64.b64encode(image) + b'\n')
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError('Koneksi Chrome berhenti. Periksa Node.js, Chrome, dan Playwright.')
        data = json.loads(line)
        if 'error' in data:
            raise RuntimeError(data['error'])
        return [(base64.b64decode(row['image']),row['url'],row['title']) for row in data['rows']]

    def __exit__(self,*args):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.terminate()
