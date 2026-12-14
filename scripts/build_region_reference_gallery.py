"""Render the frozen region-family references without modifying analysis inputs."""

from __future__ import annotations

import argparse
import base64
from collections import Counter
import hashlib
from html import escape
import json
from pathlib import Path
import struct
import sys
import zlib


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".worktrees/task21-region-analysis/src"))
from dmd_optimizer.corpus.store import read_frames
from dmd_optimizer.families.manifest import read_family_set


def png(pixels: bytes, ignored: set[int] | None = None) -> str:
    """Lossless 128 x 32 RGB preview; no frame-pixel JSON is emitted."""
    palette = ((5, 14, 18), (105, 81, 22), (188, 150, 40), (255, 218, 91))
    rows = bytearray()
    for y in range(32):
        rows.append(0)
        for x in range(128):
            index = y * 128 + x
            color = palette[pixels[index]]
            if ignored is not None:
                tint = (225, 45, 55) if index in ignored else (30, 190, 110)
                color = tuple((a * 3 + b * 2) // 5 for a, b in zip(color, tint))
            rows.extend(color)
    def chunk(name: bytes, data: bytes) -> bytes:
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    data = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB',128,32,8,2,0,0,0))
            + chunk(b'IDAT', zlib.compress(bytes(rows),9)) + chunk(b'IEND', b''))
    return 'data:image/png;base64,' + base64.b64encode(data).decode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'docs/superpowers/evidence/task-21-numbered-region-families.html')
    args = parser.parse_args()
    freeze = ROOT / 'artifacts/task21-region-analysis-v1/foundation-final/freeze'
    corpus = ROOT / 'artifacts/task19-family-closure-v1/corpus'
    original_path = ROOT / 'artifacts/task21-demand-search-64/families.json'
    family_path = freeze / 'families.json'
    original = read_family_set(original_path, corpus_path=corpus)
    current = read_family_set(family_path, corpus_path=corpus)
    bridge = json.loads((freeze / 'bridge.json').read_text(encoding='utf-8'))
    assessments = {row['family_id']: row for row in bridge['assessments']}
    old_numbers = {family.family_id: n for n, family in enumerate(original.families,1)}
    frames = read_frames(corpus, [family.reference_frame_id for family in current.families])
    occurrences = Counter(family_id for _, family_id in current.assignments)
    cards, mapping = [], []
    for number, family in enumerate(current.families,1):
        assessment = assessments[family.family_id]
        sources = sorted(old_numbers[key] for key in assessment['source_family_ids'])
        merged = len(sources) > 1
        pixels = frames[family.reference_frame_id]
        assert len(pixels) == 4096 and max(pixels) <= 3
        label = f'{number:04d}'
        source_labels = [f'{value:04d}' for value in sources]
        status = assessment['status']
        searchable = ' '.join([label, str(number), family.family_id, family.reference_frame_id]
                              + ['old:' + value for value in source_labels])
        bounds = assessment['bounds']
        field = f'Inferred field: x={bounds[0]}, y={bounds[1]}, width={bounds[2]}, height={bounds[3]}.' if bounds else 'Dynamic-region assessment unresolved; this does not mean static or no mask.'
        cards.append(f'''<article class="card" id="family-{label}" data-search="{searchable}" data-status="{status}" data-merged="{int(merged)}">
<h2><a href="#family-{label}">Family {label}</a>{'<span class="badge">Merged</span>' if merged else ''}</h2>
<div class="frame"><img class="plain" src="{png(pixels)}" width="128" height="32" loading="lazy" alt="Family {label} reference DMD frame"><img class="overlay" src="{png(pixels,set(family.required_ignore))}" width="128" height="32" loading="lazy" alt="Family {label} reference with ignore requirements"></div>
<p><b>{len(family.observed_frame_ids):,} distinct frames</b> &middot; {occurrences[family.family_id]:,} occurrences<br>{len(sources)} original {'families' if merged else 'family'} &middot; {escape(status)}</p>
<p class="note">{field}</p><details><summary>Original family numbers ({len(sources)})</summary><p>{', '.join(source_labels)}</p></details>
<details><summary>Frame and family identities</summary><p>Frozen family: <code>{family.family_id}</code><br>Reference frame: <code>{family.reference_frame_id}</code><br>Normal ignore requirements: {len(family.required_ignore):,} pixels. No selected mask is claimed.</p></details></article>''')
        mapping.append({'number':number,'family_id':family.family_id,'reference_frame_id':family.reference_frame_id,
                        'original_numbers':sources,'status':status,'members':len(family.observed_frame_ids)})
    html = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Task 21 — numbered revised family references</title><style>
*{box-sizing:border-box}body{margin:0;background:#101820;color:#e8edf2;font:15px/1.5 system-ui,sans-serif}header{padding:22px 24px 12px;max-width:1500px;margin:auto}h1{margin:0;font-size:27px}p{margin:8px 0}.intro{color:#b9c9d5;max-width:1050px}.toolbar{position:sticky;top:0;z-index:2;background:#17232f;border-block:1px solid #3b4d5d;padding:12px 24px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}input,select,button{font:inherit;padding:8px;border-radius:5px;border:1px solid #607889;background:#101820;color:#f4f8fb}#search{width:310px;max-width:95vw}#jump{width:95px}button{cursor:pointer;background:#285573}#count{margin-left:auto}.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(460px,1fr));gap:16px;max-width:1500px;padding:20px 24px;margin:auto}.card{background:#1b2a37;padding:16px;border:1px solid #3b4d5d;border-radius:9px;scroll-margin-top:135px;content-visibility:auto;contain-intrinsic-size:auto 310px}.card:target{outline:3px solid #f4c66c}.card[hidden]{display:none}h2{margin:0 0 10px;font-size:19px}a{color:#a6d6ff}.badge{font-size:12px;background:#315a46;padding:3px 7px;margin-left:10px;border-radius:4px}.frame{background:#050e12}.frame img{width:100%;height:auto;display:block;image-rendering:pixelated;aspect-ratio:4/1}.overlay{display:none!important}body.show-overlay .plain{display:none}body.show-overlay .overlay{display:block!important}.note,details{font-size:13px;color:#bfd0dd}details{margin-top:8px}details p,code{overflow-wrap:anywhere}summary{cursor:pointer}.legend{font-size:13px;color:#beced9}.red{color:#ff8290}.green{color:#70dba3}footer{padding:20px 24px;overflow-wrap:anywhere;font-size:12px;color:#b9c9d5}@media(max-width:600px){.gallery{grid-template-columns:1fr;padding:12px}.toolbar{position:relative}header{padding:16px}.card{scroll-margin-top:10px}#count{margin-left:0}}
</style></head><body><header><h1>Numbered revised family reference frames</h1>
<p>__COUNT__ frozen families · __OLD__ original families · __FRAMES__ distinct frames · __OCCURRENCES__ occurrences</p>
<p class="intro">One original DMD reference frame per revised family. Numbers follow the frozen manifest order and differ from the old gallery. Expand “Original family numbers” to trace merges. Search <b>old:0193</b> or <b>old:0209</b> to find their shared revised family.</p>
<p class="legend">The optional overlay shows current normal-mode family ignore requirements: <span class="red">red = ignored</span>, <span class="green">green = compared</span>. It is not a selected optimized mask. “Unresolved” does not certify that a frame has no dynamic information.</p></header>
<div class="toolbar"><input id="search" type="search" aria-label="Search families" placeholder="Number, family ID, frame ID, or old:0193"><select id="filter" aria-label="Filter families"><option value="all">All families</option><option value="merged">Merged families</option><option value="inferred-dynamic">Inferred dynamic regions</option><option value="unresolved">Unresolved regions</option></select><label><input id="overlay" type="checkbox"> Ignore overlay</label><label>Go to <input id="jump" type="number" min="1" max="__COUNT__" placeholder="1–__COUNT__"></label><button id="go" type="button">Go</button><span id="count" role="status">__COUNT__ families shown</span></div>
<main class="gallery">__CARDS__</main><footer>Locked corpus revision: __REVISION__<br>Frozen family digest: __DIGEST__<br>Read-only presentation of the existing corpus and frozen family revision. No masks were solved or input files changed.</footer>
<script>
const cards=[...document.querySelectorAll('.card')],search=document.getElementById('search'),filter=document.getElementById('filter');
function apply(){const term=search.value.trim().toLowerCase();let shown=0;for(const card of cards){const type=filter.value;const ok=(!term||card.dataset.search.includes(term))&&(type==='all'||(type==='merged'?card.dataset.merged==='1':card.dataset.status===type));card.hidden=!ok;if(ok)shown++}document.getElementById('count').textContent=shown.toLocaleString()+' of '+cards.length.toLocaleString()+' families shown'}
search.addEventListener('input',apply);filter.addEventListener('change',apply);document.getElementById('overlay').addEventListener('change',event=>document.body.classList.toggle('show-overlay',event.target.checked));
function go(){const value=Number(document.getElementById('jump').value);if(!Number.isInteger(value)||value<1||value>cards.length)return;search.value='';filter.value='all';apply();location.hash='family-'+String(value).padStart(4,'0');document.getElementById(location.hash.slice(1)).scrollIntoView()}
document.getElementById('go').addEventListener('click',go);document.getElementById('jump').addEventListener('keydown',event=>{if(event.key==='Enter')go()});
</script></body></html>'''
    substitutions = {'COUNT':str(len(current.families)),'OLD':str(len(original.families)),
                     'FRAMES':f'{len({f for family in current.families for f in family.observed_frame_ids}):,}',
                     'OCCURRENCES':f'{len(current.assignments):,}','REVISION':escape(current.revision_digest),
                     'DIGEST':escape(current.digest),'CARDS':'\n'.join(cards)}
    for key,value in substitutions.items():
        html = html.replace('__'+key+'__',value)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(html,encoding='utf-8')
    mapping_path = args.output.with_suffix('.mapping.json')
    mapping_path.write_text(json.dumps({'family_digest':current.digest,'families':mapping},indent=2),encoding='utf-8')
    target = next(row['number'] for row in mapping if 193 in row['original_numbers'])
    print(json.dumps({'output':str(args.output),'families':len(cards),'old_0193_0209_new_number':target,
                      'bytes':args.output.stat().st_size,'sha256':hashlib.sha256(args.output.read_bytes()).hexdigest()}))


if __name__ == '__main__':
    main()
