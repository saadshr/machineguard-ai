"""Read-only evidence extraction for the MachineGuard engineering presentation."""
import csv
import hashlib
import json
from pathlib import Path
import zipfile
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'presentation/evidence'
PRIVATE = ROOT / '.work/presentation'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)
    pdf = ROOT / 'reports/latex/output/MachineGuard_AI_Rapport_Final.pdf'
    pages = [p.extract_text() for p in PdfReader(pdf).pages]
    (PRIVATE / 'report_full_text.txt').write_text('\n\n'.join(
        f'PAGE {i+1}\n{t}' for i, t in enumerate(pages)), encoding='utf-8')
    notebooks = {}
    for path in sorted((ROOT / 'notebooks').glob('*.ipynb')):
        nb = json.loads(path.read_text('utf-8'))
        cells = [{'index': i, 'kind': c['cell_type'], 'source': ''.join(c['source'])}
                 for i, c in enumerate(nb['cells'])]
        notebooks[path.name] = cells
        (PRIVATE / (path.stem + '.txt')).write_text(
            '\n\n'.join(f"CELL {c['index']} ({c['kind']})\n{c['source']}" for c in cells),
            encoding='utf-8')
    dl = notebooks['04_deep_learning.ipynb']
    definition = next(c for c in dl if c['kind'] == 'code' and
                      'model_v1 = compile_mlp' in c['source'])
    (OUT / 'keras_source_excerpt.json').write_text(json.dumps(
        {'notebook': 'notebooks/04_deep_learning.ipynb', 'cell_index': definition['index'],
         'lines': definition['source'].splitlines()}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    with zipfile.ZipFile(ROOT / 'models/best_mlp_model.keras') as archive:
        config = json.loads(archive.read('config.json'))
    metadata = json.loads((ROOT / 'results/metadata.json').read_text('utf-8'))
    statistics = json.loads((ROOT / 'reports/latex/evidence/statistics.json').read_text('utf-8'))
    with (ROOT / 'results/ml_vs_dl_comparison.csv').open(encoding='utf-8', newline='') as f:
        metrics = list(csv.DictReader(f))
    assert len(pages) == 70 and len(metrics) == 3
    assert sum(int(r['tp'])+int(r['fn']) for r in metrics) == 153
    files = [pdf, ROOT/'results/metadata.json', ROOT/'results/ml_vs_dl_comparison.csv',
             ROOT/'reports/latex/evidence/statistics.json', ROOT/'models/best_mlp_model.keras',
             ROOT/'data/raw/ai4i2020.csv', *sorted((ROOT/'notebooks').glob('*.ipynb'))]
    files += sorted((ROOT/'app_src').glob('*.py'))
    files += sorted((ROOT/'reports/latex/figures/streamlit').glob('*.png'))
    audit = {'primary_report_pages': len(pages), 'source_commit': 'f67545c',
             'read_only': True, 'retraining': False,
             'files': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
             'metric_rows': metrics,
             'keras_layers': config['config']['layers'],
             'known_divergence': 'Historical UI assigns contribution 3 to Saad; confirmed author Hassan Elhajjam is used in editable slide text. Original screenshots remain intact.'}
    (OUT/'source_audit.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
    (PRIVATE/'data.json').write_text(json.dumps({'metadata':metadata,'statistics':statistics,'metrics':metrics},ensure_ascii=False),encoding='utf-8')
    print('Read 70 PDF pages, four notebooks, metadata, metric rows and saved Keras configuration.')
    print('Keras definition cell:', definition['index'])
    print(definition['source'])


if __name__ == '__main__':
    main()
