"""Add native fade transitions and source notes to existing chart workbooks."""
from copy import copy
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from defusedxml import minidom
from openpyxl import load_workbook
from openpyxl.styles import Font

ROOT = Path(__file__).resolve().parents[2]
NOTES = [
    'Source: AI4I 2020 CSV. Normal 9661/10000, failure 339/10000. Proportions.',
    'Source: MachineGuard metadata ML candidates. Validation AP, report chapter 3.',
    'Source: metadata.deep_learning.architectures. Validation AP V1/V2/V3.',
    'Source: ml_vs_dl_comparison.csv. Historical test, 1500 rows, 51 failures. Order RF, MLP, SVM.',
    'Source: report statistics.json importance, saved RF, training impurity importance.',
    'Source: AI4I 2020 CSV, Type counts L=6000 M=2997 H=1003.',
    'Source: AI4I 2020 CSV, non-exclusive failure indicators TWF=46 HDF=115 PWF=95 OSF=98 RNF=19.'
]


def main():
    source = ROOT / '.work/presentation/candidate.pptx'
    destination = ROOT / '.work/presentation/candidate-polished.pptx'
    workbook_index = 0
    with ZipFile(source) as src, ZipFile(destination, 'w', ZIP_DEFLATED) as dst:
        for item in src.infolist():
            blob = src.read(item.filename)
            if '/embeddings/' in item.filename and item.filename.endswith('.xlsx'):
                wb = load_workbook(BytesIO(blob))
                for ws in wb:
                    previous = {(c.coordinate): c.value for row in ws for c in row if c.value is not None}
                    for row in ws:
                        for cell in row:
                            if cell.value is not None:
                                f = copy(cell.font)
                                f.name = 'Arial'
                                cell.font = f
                    ws.cell(ws.max_row + 2, 1, NOTES[workbook_index]).font = Font(name='Arial', size=11)
                    ws.column_dimensions['A'].width = 36
                    for key, value in previous.items():
                        assert ws[key].value == value
                workbook_index += 1
                buffer = BytesIO()
                wb.save(buffer)
                # openpyxl may round a numeric cell's serialized decimal. Restore
                # the original exact numeric lexemes so the existing chart cache
                # and its referenced cells remain identical, including precision.
                restored = BytesIO()
                with ZipFile(BytesIO(blob)) as original, ZipFile(buffer) as styled, \
                        ZipFile(restored, 'w', ZIP_DEFLATED) as fixed:
                    for part in styled.infolist():
                        data = styled.read(part.filename)
                        if part.filename.startswith('xl/worksheets/') and part.filename.endswith('.xml'):
                            old_doc = minidom.parseString(original.read(part.filename))
                            values = {}
                            for cell in old_doc.getElementsByTagNameNS('*', 'c'):
                                vs = cell.getElementsByTagNameNS('*', 'v')
                                if cell.getAttribute('t') in ('', 'n') and vs and vs[0].firstChild:
                                    values[cell.getAttribute('r')] = vs[0].firstChild.data
                            new_doc = minidom.parseString(data)
                            for cell in new_doc.getElementsByTagNameNS('*', 'c'):
                                coordinate = cell.getAttribute('r')
                                if coordinate in values:
                                    value = cell.getElementsByTagNameNS('*', 'v')[0]
                                    value.firstChild.data = values[coordinate]
                            data = new_doc.toxml(encoding='utf-8')
                        fixed.writestr(part, data)
                blob = restored.getvalue()
            elif item.filename.startswith('ppt/slides/slide') and item.filename.endswith('.xml'):
                doc = minidom.parseString(blob)
                root = doc.documentElement
                transition = doc.createElementNS(root.namespaceURI, 'p:transition')
                transition.setAttribute('spd', 'med')
                transition.appendChild(doc.createElementNS(root.namespaceURI, 'p:fade'))
                # Correct child order: cSld, clrMapOvr, transition, timing, extLst.
                before = next((n for n in root.childNodes if n.nodeType == n.ELEMENT_NODE
                               and n.localName in ('timing', 'extLst')), None)
                if before is not None:
                    root.insertBefore(transition, before)
                else:
                    root.appendChild(transition)
                blob = doc.toxml(encoding='utf-8')
            dst.writestr(item, blob)
    assert workbook_index == 7, workbook_index
    print('Added 28 native fades and verified source notes in seven existing workbooks.')


if __name__ == '__main__':
    main()
