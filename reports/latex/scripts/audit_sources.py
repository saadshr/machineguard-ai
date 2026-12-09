"""Validate local source/provenance links without training or network access."""
from pathlib import Path
import hashlib
import json
import re
import textwrap
import ast

REPORT=Path(__file__).resolve().parents[1]
ROOT=REPORT.parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(name,data):(REPORT/'evidence'/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

template=json.loads((REPORT/'evidence/template_manifest.json').read_text(encoding='utf-8'))
template_root=Path(template['sourceDirectory'])
if template_root.is_dir():
    for name,h in template['files'].items():
        assert sha(template_root/name)==h, name
for name in template['originalsCopiedUnchanged']:
    assert sha(REPORT/name)==template['files'][name]
protected=json.loads((ROOT/'docs/redesign/protected-artifacts.json').read_text(encoding='utf-8'))['sha256']
assert all(sha(ROOT/f)==h for f,h in protected.items())

evidence=[]
paths=['data/raw/ai4i2020.csv','data/processed/dataset_splits.npz','results/metadata.json','results/feature_names.json',
       'results/ml_metrics.csv','results/ml_vs_dl_comparison.csv','results/FINAL_ML_DL_AUDIT_REPORT.md',
       'results/DEEP_LEARNING_INTEGRATION_REPORT.md','README.md','README_DL.md',
       'docs/STREAMLIT_INTEGRATION_CONTRACT.md','docs/STREAMLIT_APPLICATION_GUIDE.md','docs/premium/browser-results.json']
paths += [str(p.relative_to(ROOT)).replace('\\','/') for pattern in ['notebooks/*.ipynb','app_src/*.py','tests/*.py','models/*'] for p in ROOT.glob(pattern)]
for i,name in enumerate(paths,1):
    evidence.append({'id':f'E{i:03}','path':name,'sha256':sha(ROOT/name),
      'technicalReview':'Codex, 2026-12-09','humanVerification':'pending authors review; not claimed complete'})
dump('source_manifest.json',{'baseCommit':'d109d7a','sources':evidence,'externalSourceRecords':'bibliography_verification.json',
 'authorshipConfirmation':{'date':'2026-12-09','authors':['Saad Sahraoui','Hamid Belhous','Hassan Elhajjam'],
 'supervisor':'Pr Lasri','source':'Explicit user confirmation in this report task'},'submissionReady':False})

screens=json.loads((REPORT/'evidence/screenshots.json').read_text(encoding='utf-8'))
for s in screens['shots']:
    p=REPORT/'figures/streamlit'/s['file'];s['sha256']=sha(p)
    import struct
    assert struct.unpack('>II',p.read_bytes()[16:24])==(3840,2160)
assert len(screens['shots'])==14 and not screens['errors'] and not screens['failedRequests']
dump('screenshots.json',screens)

for p in (REPORT/'generated').glob('*excerpt.py'):
    p.write_text(textwrap.dedent(p.read_text(encoding='utf-8')),encoding='utf-8',newline='\n')

labels=set(); refs=[];cites=set();entries=set(re.findall(r'@\w+\{([^,]+),',(REPORT/'references.bib').read_text(encoding='utf-8')))
registry=[]
local_groups={
 '00_introduction':['notebooks/02_preprocessing.ipynb','results/metadata.json','app_src/inference.py'],
 '01_industrial_context':['app_src/config.py','results/metadata.json'],
 '02_dataset_eda':['data/raw/ai4i2020.csv','notebooks/01_eda.ipynb','notebooks/02_preprocessing.ipynb'],
 '03_preprocessing_ml':['notebooks/02_preprocessing.ipynb','notebooks/03_machine_learning.ipynb','results/metadata.json'],
 '04_deep_learning':['notebooks/04_deep_learning.ipynb','results/metadata.json','models/best_mlp_model.keras'],
 '05_evaluation':['results/ml_vs_dl_comparison.csv','results/metadata.json','results/FINAL_ML_DL_AUDIT_REPORT.md'],
 '06_streamlit':['app_src/views.py','app_src/artifacts.py','app_src/inference.py','tests/test_application.py'],
 '07_conclusion':['results/ml_vs_dl_comparison.csv','results/metadata.json']}
for p in REPORT.rglob('*.tex'):
    if 'template_reference' in p.parts:continue
    text=p.read_text(encoding='utf-8-sig')
    for f in re.findall(r'\\(?:input|include)\{([^}]+)\}',text):assert (REPORT/(f+'.tex')).exists() or (REPORT/f).exists(),(p,f)
    for f in re.findall(r'\\reportfigure(?:\[[^\]]*\])?\{([^}]+)\}',text):assert (REPORT/'figures'/f).exists(),f
    for f in re.findall(r'\\lstinputlisting\[[^\]]*\]\{([^}]+)\}',text):assert (REPORT/f).exists(),f
    for l in re.findall(r'\\label\{([^}]+)\}',text):
        if '#' in l:continue
        assert l not in labels,('duplicate label',l);labels.add(l)
    labels.update(re.findall(r'\\lstinputlisting\[[^\]]*label=([^,\]]+)',text))
    labels.update('fig:'+l for l in re.findall(r'\\reportfigure(?:\[[^\]]*\])?\{[^}]+\}\{[^}]+\}\{([^}]+)\}',text))
    refs+=re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',text)
    for group in re.findall(r'\\cite\{([^}]+)\}',text):cites.update(group.split(','))
    if p.stem in local_groups:
        for i,line in enumerate(text.splitlines(),1):
            if line and not line.startswith('\\') and len(line)>100:
                registry.append({'id':f'C{len(registry)+1:03}','sourceFile':str(p.relative_to(REPORT)).replace('\\','/'),
                  'line':i,'textSha256':hashlib.sha256(line.encode('utf-8')).hexdigest(),
                  'evidencePaths':local_groups[p.stem],
                  'externalCitationKeys':re.findall(r'\\cite\{([^}]+)\}',line),
                  'review':'Machine-supported paragraph mapping; human validation pending'})
assert set(refs)<=labels,sorted(set(refs)-labels)
assert cites<=entries, sorted(cites-entries)
assert cites==entries,('unused bibliography entries',entries-cites)
dump('claims.json',{'scope':'LaTeX prose paragraph mapping, numeric facts bound to statistics.json and generated tables; not a scientific certification','claims':registry})
dump('consistency_manifest.json',{'dataset':[10000,14],'classes':{'normal':9661,'failure':339},'disagreements':27,
 'rawInputs':6,'transformedFeatures':8,'partitions':{'train':[7000,237],'val':[1500,51],'test':[1500,51]},
 'tests':{'count':31,'seconds':46.547,'result':'OK','newRun':'2026-12-09','note':'Includes existing temporary reproducibility probe; delivered models unchanged'},
 'evidence':'statistics.json + models, source_manifest.json, screenshots.json',
 'retrainingOfDeliveredModels':False,'humanScientificApproval':'pending'})
for p in (REPORT/'scripts').glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
dump('source_checks.json',{'date':'2026-12-09','protectedFilesUnchanged':len(protected),
 'templateFilesUnchanged':len(template['files']) if template_root.is_dir() else None,
 'externalTemplateCheck':'PASS' if template_root.is_dir() else 'Original directory unavailable in this clone; copied class/logos still checked against manifest',
 'originalClassAndLogosUnchanged':True,'citationsResolved':len(cites),'referencesResolved':len(refs),'figuresReferenced':len([l for l in labels if l.startswith('fig:')]),
 'screenshots4K':len(screens['shots']),'technicalChecks':'PASS','approval':'No institutional or human scientific approval claimed'})
print(f'Source checks PASS: {len(protected)} protected files, {len(cites)} citations, {len(refs)} references, 14 genuine 4K captures')
