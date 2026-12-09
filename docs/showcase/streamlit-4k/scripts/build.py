"""Build README browser mockups from verified existing 4K captures.

Requires Pillow. Run from any directory with a NEW output directory argument.
The framing helper is preserved from the high-resolution-showcase skill.
"""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image
from frame import frame

ROOT = Path(__file__).resolve().parents[4]
VIEWS = {
    'overview': 'overview_4k.png',
    'prediction': 'prediction_results_4k.png',
    'performance': 'performance_4k.png',
    'about': 'about_4k.png',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Use a new output directory; existing images are immutable.')
    source_root = ROOT / 'reports/latex/figures/streamlit'
    provenance = ROOT / 'reports/latex/evidence/screenshots.json'
    evidence = json.loads(provenance.read_text(encoding='utf-8'))
    shots = {s['file']: s for s in evidence['shots']}
    for name in VIEWS.values():
        source = source_root / name
        if hashlib.sha256(source.read_bytes()).hexdigest() != shots[name]['sha256']:
            raise ValueError(f'Source hash changed: {name}')
        with Image.open(source) as image:
            if image.size != (3840, 2160):
                raise ValueError(f'Unexpected source dimensions: {name}')
    results = []
    for view, name in VIEWS.items():
        result = frame(source_root / name, args.output / f'{view}-browser.png',
                       (4480, 2520), 'dark')
        if result['scale'] != 1:
            raise ValueError('Expected native source pixels without resizing')
        result['source'] = (source_root / name).relative_to(ROOT).as_posix()
        results.append(result)
    manifest = {
        'source_commit': evidence['sourceCommit'],
        'source_capture_date': evidence['date'],
        'capture_evidence': provenance.relative_to(ROOT).as_posix(),
        'viewport': {'width': 1920, 'height': 1080, 'dpr': 2},
        'description': 'Existing real application captures; browser framing only. No new app capture or generative reconstruction.',
        'images': results,
    }
    (args.output / 'manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Verified and framed four 4K sources at native pixel scale.')


if __name__ == '__main__':
    main()
