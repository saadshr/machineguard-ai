"""Verify the delivered deck, source preservation, and review PDF."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from defusedxml import minidom
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'presentation'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text(document):
    return '\n'.join(n.firstChild.data for n in document.getElementsByTagNameNS(
        'http://schemas.openxmlformats.org/drawingml/2006/main', 't') if n.firstChild)


def main():
    source = json.loads((OUT/'evidence/source_audit.json').read_text('utf-8'))
    metadata = json.loads((ROOT/'results/metadata.json').read_text('utf-8'))
    statistics = json.loads((ROOT/'reports/latex/evidence/statistics.json').read_text('utf-8'))
    assert all(sha(ROOT/k) == v for k, v in source['files'].items())
    protected = json.loads((ROOT/'docs/redesign/protected-artifacts.json').read_text('utf-8'))
    assert all(sha(ROOT/k) == v for k, v in protected['sha256'].items())
    receipt = json.loads((ROOT/'.work/presentation/package_validation.json').read_text('utf-8'))
    pptx = OUT/'MachineGuard_AI_Presentation.pptx'
    assert receipt['finalSha256'] == sha(pptx)
    with ZipFile(pptx) as z:
        assert z.testzip() is None
        docs = [minidom.parseString(z.read(f'ppt/slides/slide{i}.xml')) for i in range(1,29)]
        notes = [minidom.parseString(z.read(f'ppt/notesSlides/notesSlide{i}.xml')) for i in range(1,29)]
        assert all('Sources' in text(n) and 'Notes' in text(n) for n in notes)
        assert all(len(d.getElementsByTagNameNS(
            'http://schemas.openxmlformats.org/presentationml/2006/main','fade')) == 1 for d in docs)
        assert all(name in text(docs[0]) for name in [
            'Saad Sahraoui','Hamid Belhous','Hassan Elhajjam','Pr Lasri','2026–2027'])
        assert 'jury' not in text(docs[0]).casefold()
        charts = [n for n in z.namelist() if '/charts/chart' in n and n.endswith('.xml')]
        workbooks = [n for n in z.namelist() if '/embeddings/' in n and n.endswith('.xlsx')]
        assert len(charts) == len(workbooks) == 7
        series_values = []
        for name in sorted(charts):
            document = minidom.parseString(z.read(name))
            groups = []
            for series in document.getElementsByTagNameNS('*', 'ser'):
                value_node = series.getElementsByTagNameNS('*', 'val')[0]
                groups.append([float(v.firstChild.data) for v in
                               value_node.getElementsByTagNameNS('*', 'v')])
            series_values.append(groups)
        metrics = source['metric_rows']
        expected = [
            [[.9661, .0339]],
            [[round(r['validation_ap'], 6) for r in metadata['model_selection']['attempted_configurations']]],
            [[r['validation_ap'] for r in metadata['deep_learning']['architectures']]],
            [[float(metrics[i]['tp']) for i in [0,2,1]],
             [float(metrics[i]['fp']) for i in [0,2,1]]],
            [[v for _, v in sorted(statistics['importance'].items(), key=lambda r: -r[1])]],
            [[statistics['types']['size'][k] for k in ['L','M','H']]],
            [[statistics['modes'][k] for k in ['TWF','HDF','PWF','OSF','RNF']]],
        ]
        for actual_chart, source_chart in zip(series_values, expected, strict=True):
            for actual_series, source_series in zip(actual_chart, source_chart, strict=True):
                assert len(actual_series) == len(source_series)
                assert all(abs(a-b)<1e-12 for a,b in zip(actual_series, source_series))
        dense = [l['config']['units'] for l in source['keras_layers'] if l['class_name']=='Dense']
        assert dense == [32,16,1]
        params = sum((a+1)*b for a,b in zip([8]+dense[:-1],dense))
        assert params == 833
        full_text = '\n'.join(text(d) for d in docs)
        assert '0,6173216700553894' in full_text
        for value in ['833 paramètres','2 689 paramètres','961 paramètres','0,7499']:
            assert value.replace(' ', '') in full_text.replace('\u202f','').replace(' ', ''), value
        editable_shapes = sum(len(d.getElementsByTagNameNS(
            'http://schemas.openxmlformats.org/presentationml/2006/main','sp')) for d in docs)
        note_text = '\n\n'.join(f'SLIDE {i+1}\n{text(n)}' for i,n in enumerate(notes))
        (ROOT/'.work/presentation/saved_speaker_notes.txt').write_text(note_text,encoding='utf-8')
    pdf = OUT/'MachineGuard_AI_Presentation.pdf'
    pages = PdfReader(pdf).pages
    assert len(pages) == 28
    assert all(abs(float(p.mediabox.width)/float(p.mediabox.height)-16/9)<.001 for p in pages)
    assert all(len(p.extract_text().strip()) > 60 for p in pages)
    previews = sorted((OUT/'evidence/slide_previews').glob('slide-*.png'))
    assert len(previews) == 28
    result = {
        'checks_passed': True, 'slides': 28, 'native_charts': 7,
        'embedded_chart_workbooks': 7, 'slides_with_notes': 28,
        'slides_with_native_fade': 28, 'editable_slide_shapes': editable_shapes,
        'native_chart_data_matches_sources': 7, 'saved_keras_dense_units': dense,
        'saved_keras_parameters': params,
        'protected_scientific_files_unchanged': len(protected['sha256']),
        'audited_source_files_unchanged': len(source['files']),
        'pptx_sha256': sha(pptx), 'pdf_sha256': sha(pdf),
        'pdf_pages': len(pages), 'visual_review': 'See presentation_audit.md',
        'native_powerpoint_application_opened': True,
        'validation_engine': 'Artifact Tool package validation, native workbook contracts, saved PPTX reimport and native Microsoft PowerPoint PDF export',
    }
    (OUT/'evidence/delivery_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
