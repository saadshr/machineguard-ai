"""Verify the V2 presentation against its frozen source baseline.

Run with Python 3 and pypdf after compile.ps1. Visual review remains manual.
External source/skill checks require the original local directories to exist.
"""
from pathlib import Path
import hashlib
import json
import re

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(root, hashes):
    failures = [name for name, expected in hashes.items()
                if not (root / name).is_file() or digest(root / name) != expected]
    assert not failures, f"Changed or missing files: {failures}"
    return len(hashes)


def save(name, data):
    (HERE / 'evidence' / name).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    baseline = json.loads((HERE / 'evidence/content_baseline.json').read_text('utf-8'))
    v1_count = verify(ROOT / 'reports/latex', baseline['v1'])
    external = baseline['templateSource']
    external_count = verify(Path(external['directory']), external['files'])
    protected = json.loads((ROOT / 'docs/redesign/protected-artifacts.json').read_text('utf-8'))
    protected_count = verify(ROOT, protected['sha256'])
    skill = json.loads((HERE / 'evidence/skill_update.json').read_text('utf-8'))
    skill_count = verify(Path(skill['installedAt']),
                         {item['file']: item['sha256'] for item in skill['updates']})
    wrapper = (HERE / 'main.tex').read_text('utf-8')
    expected = ['chapters/frontmatter', 'glossary'] + [
        'chapters/' + name for name in [
            '00_introduction', '01_industrial_context', '02_dataset_eda',
            '03_preprocessing_ml', '04_deep_learning', '05_evaluation',
            '06_streamlit', '07_conclusion']] + [
                'annexes/reproducibility', 'annexes/evidence']
    inputs = re.findall(r'\\input\{\.\./latex/([^}]+)\}', wrapper)
    assert inputs == expected, inputs
    shared = '\n'.join((ROOT / 'reports/latex' / (p + '.tex')).read_text('utf-8')
                       for p in expected)
    figure_count = len(re.findall(r'\\reportfigure(?:\[[^]]+\])?\{', shared))
    assert figure_count == 41, figure_count
    bib = (ROOT / 'reports/latex/references.bib').read_text('utf-8')
    keys = re.findall(r'@\w+\s*\{\s*([^,]+),', bib)
    assert len(keys) == 18
    build = ROOT / '.work/report-v2-build'
    bbl = (build / 'main.bbl').read_text('utf-8')
    assert set(re.findall(r'\\entry\{([^}]+)\}', bbl)) == set(keys)
    log = (build / 'main.log').read_text('utf-8', errors='replace')
    bad = [line for line in log.splitlines() if re.search(
        r'Overfull|Missing character|undefined|Rerun to get|Please rerun|^! ', line)]
    assert not bad, bad
    pdf = HERE / 'output/MachineGuard_AI_Rapport_V2_saad_template.pdf'
    reader = PdfReader(pdf)
    texts = [p.extract_text() for p in reader.pages]
    assert len(texts) == 67
    assert all(len(t.strip()) > 50 for t in texts)
    assert all(abs(float(p.mediabox.width) - 595.28) < 1 and
               abs(float(p.mediabox.height) - 841.89) < 1 for p in reader.pages)
    cover = texts[0].casefold()
    for name in ['saad', 'sahraoui', 'hamid', 'belhous', 'hassan', 'elhajjam', 'lasri']:
        assert name in cover, name
    full_text = '\n'.join(texts).casefold()
    for foreign in ['dafrallah', 'wholesale customers', 'segmentation des clients']:
        assert foreign not in full_text, foreign
    destinations = reader.named_destinations
    internal_links = 0
    for page in reader.pages:
        for ref in page.get('/Annots', []):
            annotation = ref.get_object()
            action = annotation.get('/A', {})
            if action.get('/S') == '/GoTo':
                target = action['/D']
                if isinstance(target, str):
                    assert target in destinations, target
                internal_links += 1
    save('content_parity.json', {
        'all_checks_passed': True, 'v1_files_unchanged': v1_count,
        'external_template_files_unchanged': external_count,
        'protected_scientific_files_unchanged': protected_count,
        'installed_skill_files_verified': skill_count,
        'shared_inputs_in_order': inputs, 'figure_calls': figure_count,
        'bibliography_entries': len(keys),
        'scope': 'Identical shared source bytes and assets; presentation, citations and pagination differ.'})
    save('pdf_checks.json', {
        'pages': len(texts), 'format': 'A4', 'bytes': pdf.stat().st_size,
        'sha256': digest(pdf), 'metadata': dict(reader.metadata),
        'internal_links_verified': internal_links, 'named_destinations': len(destinations),
        'minimum_extracted_characters_per_page': min(len(t.strip()) for t in texts),
        'blocking_latex_warnings': bad, 'bibliography_keys_verified': len(keys)})
    print(f'PASS: {v1_count} V1 files, {external_count} reference files, '
          f'{protected_count} protected files, {skill_count} skill files; 67 A4 pages.')


if __name__ == '__main__':
    main()
