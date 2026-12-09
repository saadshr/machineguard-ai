"""Read-only PDF checks; requires pypdf (available in the Codex PDF runtime)."""
from pathlib import Path
import hashlib
import json
import re
import pypdf

REPORT=Path(__file__).resolve().parents[1]
ROOT=REPORT.parents[1]
PDF=REPORT/'output/MachineGuard_AI_Rapport_Final.pdf'
reader=pypdf.PdfReader(PDF)
texts=[];fonts=set();links=0;internal=0;external=[];empty=[]
destinations=reader.named_destinations
def obj(v):return v.get_object() if hasattr(v,'get_object') else v
for i,page in enumerate(reader.pages,1):
    assert abs(float(page.mediabox.width)-595.28)<1 and abs(float(page.mediabox.height)-841.89)<1
    text=page.extract_text() or '';texts.append(text)
    if len(re.sub(r'\W','',text))<15:empty.append(i)
    for name,value in obj(page.get('/Resources',{})).get('/Font',{}).items():
        font=obj(value);fonts.add(str(font.get('/BaseFont','unknown')))
    for annotation in page.get('/Annots',[]):
        annotation=obj(annotation)
        if annotation.get('/Subtype')!='/Link':continue
        links+=1;action=obj(annotation.get('/A',{}))
        if '/URI' in action:
            uri=str(action['/URI']);assert uri.startswith(('https://','http://')),uri;external.append(uri)
        else:
            d=annotation.get('/Dest') or action.get('/D')
            if isinstance(d,str):assert d in destinations,(i,d)
            internal+=1
assert not empty,('nearly empty PDF pages',empty)
full='\n'.join(texts)
for required in ['Saad','Sahraoui','Hamid','Belhous','Hassan','Elhajjam','Lasri','2026','2027','0,7499','0,6208','0,6694']:
    assert required in full,required
for forbidden in ['Your Project Title','LASTNAME','Company Logo','2025-2026','2025 - 2026']:
    assert forbidden not in full,forbidden
log=(ROOT/'.work/report-build/main.log').read_text(encoding='utf-8',errors='replace')
assert not re.search(r'Overfull|undefined|Missing character|Rerun to get cross-references right',log)
out={'date':'2026-12-09','pdfSha256':hashlib.sha256(PDF.read_bytes()).hexdigest(),'pages':len(reader.pages),
 'sizeBytes':PDF.stat().st_size,'format':'A4','fonts':sorted(fonts),'hyperlinks':links,'internalLinks':internal,
 'externalUrls':sorted(set(external)),'nearlyEmptyPages':empty,'undefinedCitationsOrReferences':False,
 'overfullBoxes':False,'missingGlyphs':False,'metadata':{str(k):str(v) for k,v in reader.metadata.items()},
 'taggedPdf':False,'limitation':'Not PDF/UA; text extraction and automated checks do not replace visual review or human scientific approval'}
(REPORT/'evidence/pdf_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'.work/report-render/pdf-text.txt').write_text(full,encoding='utf-8')
summary=[{'physicalPage':i,'label':reader.page_labels[i-1],'characters':len(text),'start':text[:150].replace('\n',' ')} for i,text in enumerate(texts,1)]
(ROOT/'.work/report-render/page-map.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'PDF PASS: {len(reader.pages)} A4 pages, {links} links, no unresolved references/overfull boxes/missing glyphs/nearly empty pages')
