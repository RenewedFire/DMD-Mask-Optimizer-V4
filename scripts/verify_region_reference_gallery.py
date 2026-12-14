"""Check every embedded reference preview and the numbered provenance mapping."""
import base64
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.worktrees/task21-region-analysis/src'))
from dmd_optimizer.corpus.store import read_frames


class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards, self.images = [], []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'article':
            self.cards.append(attrs)
        if tag == 'img':
            self.images.append(attrs)


def unpack(url):
    data = base64.b64decode(url.split(',',1)[1],validate=True)
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    offset, compressed = 8, bytearray()
    while offset < len(data):
        length = struct.unpack('>I',data[offset:offset+4])[0]
        name = data[offset+4:offset+8]
        body = data[offset+8:offset+8+length]
        assert zlib.crc32(name+body) == struct.unpack('>I',data[offset+8+length:offset+12+length])[0]
        if name == b'IHDR':
            assert struct.unpack('>IIBBBBB',body) == (128,32,8,2,0,0,0)
        if name == b'IDAT':
            compressed.extend(body)
        offset += 12+length
    raw = zlib.decompress(compressed)
    assert len(raw) == 32*(128*3+1)
    assert all(raw[y*385] == 0 for y in range(32))
    return b''.join(raw[y*385+1:(y+1)*385] for y in range(32)), data


path = ROOT / 'docs/superpowers/evidence/task-21-numbered-region-families.html'
html = path.read_text(encoding='utf-8')
parsed = Gallery()
parsed.feed(html)
mapping = json.loads(path.with_suffix('.mapping.json').read_text(encoding='utf-8'))
manifest = json.loads((ROOT / 'artifacts/task21-region-analysis-v1/foundation-final/freeze/families.json').read_text(encoding='utf-8'))
assert mapping['family_digest'] == manifest['digest']
rows, families = mapping['families'], manifest['families']
assert len(parsed.cards) == len(rows) == len(families) == 3408
assert len(parsed.images) == len(rows)*2
assert '__CARDS__' not in html and '__COUNT__' not in html
originals = [n for row in rows for n in row['original_numbers']]
assert sorted(originals) == list(range(1,3702))
frames = read_frames(ROOT/'artifacts/task19-family-closure-v1/corpus',[row['reference_frame_id'] for row in rows])
palette = ((5,14,18),(105,81,22),(188,150,40),(255,218,91))
for number,(row,family,card) in enumerate(zip(rows,families,parsed.cards),1):
    assert row['number'] == number and row['family_id'] == family['family_id']
    assert row['reference_frame_id'] == family['reference_frame_id']
    assert card['id'] == f'family-{number:04d}'
    plain, _ = unpack(parsed.images[(number-1)*2]['src'])
    overlay, _ = unpack(parsed.images[(number-1)*2+1]['src'])
    pixels = frames[row['reference_frame_id']]
    assert plain == bytes(c for pixel in pixels for c in palette[pixel])
    ignored = set(family['required_ignore'])
    expected = bytes((a*3+b*2)//5 for i,pixel in enumerate(pixels)
                     for a,b in zip(palette[pixel],(225,45,55) if i in ignored else (30,190,110)))
    assert overlay == expected
target = next(row for row in rows if 193 in row['original_numbers'])
assert 209 in target['original_numbers'] and target['number'] == 2966
preview = ROOT/'.tmp/region-gallery-reference-2966.png'
preview.parent.mkdir(exist_ok=True)
preview.write_bytes(unpack(parsed.images[(2966-1)*2]['src'])[1])
print(json.dumps({'verified_families':len(rows),'verified_images':len(parsed.images),
                  'original_families_mapped_once':len(originals),'old_0193_0209_new_number':target['number'],
                  'statuses':dict(Counter(row['status'] for row in rows))}))
