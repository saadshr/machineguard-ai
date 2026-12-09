"""Audit saved evidence and generate report figures. Never fit or overwrite project artifacts.

Run with the existing requirements-app environment from any working directory.
The only writes are below reports/latex/{figures,evidence,generated}.
"""
from pathlib import Path
import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import hashlib
import json
import platform
import shutil
import importlib.metadata
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix, roc_curve, precision_recall_curve)
import tensorflow as tf

tf.config.threading.set_intra_op_parallelism_threads(1)
tf.config.threading.set_inter_op_parallelism_threads(1)
REPORT = Path(__file__).resolve().parents[1]
ROOT = REPORT.parents[1]
FIG = REPORT / 'figures'
EVID = REPORT / 'evidence'
GEN = REPORT / 'generated'
for p in [FIG, EVID, GEN]:
    p.mkdir(parents=True, exist_ok=True)
META = json.loads((ROOT/'results/metadata.json').read_text(encoding='utf-8'))
NUM = META['feature_names']['numerical_features']
RAW = META['feature_names']['original_input_features']
MODES = ['TWF','HDF','PWF','OSF','RNF']
LABELS = ['Air (K)','Procédé (K)','Vitesse (tr/min)','Couple (N·m)','Usure (min)']
COLORS = ['#176B87','#80539B','#AB5815']
NAMES = {'random_forest':'Random Forest','svm':'SVM','mlp':'MLP V1'}
manifest = []

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

protected = json.loads((ROOT/'docs/redesign/protected-artifacts.json').read_text(encoding='utf-8'))['sha256']
assert all(digest(ROOT/p)==v for p,v in protected.items())
df = pd.read_csv(ROOT/'data/raw/ai4i2020.csv')
assert df.shape==(10000,14)
assert digest(ROOT/'data/raw/ai4i2020.csv')==META['dataset']['sha256']
splits = np.load(ROOT/'data/processed/dataset_splits.npz',allow_pickle=False)
prep = joblib.load(ROOT/'models/preprocessor.joblib')
assert list(prep.get_feature_names_out())==META['feature_names']['transformed_features']
membership = [set(META['split_udi'][s]) for s in ['train','val','test']]
assert not any(membership[i]&membership[j] for i in range(3) for j in range(i))
for s in ['train','val','test']:
    raw = df.set_index('UDI').loc[META['split_udi'][s]]
    np.testing.assert_array_equal(raw['Machine failure'], splits['y_'+s])
    np.testing.assert_array_equal(prep.transform(raw[RAW]).astype(np.float32), splits['X_'+s])
scaler = prep.named_transformers_['numeric']
train = df.set_index('UDI').loc[META['split_udi']['train'],NUM]
assert scaler.n_samples_seen_==7000
np.testing.assert_allclose(scaler.mean_,train.mean())
np.testing.assert_allclose(scaler.var_,train.var(ddof=0))
models = {n:joblib.load(ROOT/f'models/{n}.joblib') for n in ['random_forest','svm']}
models['mlp'] = tf.keras.models.load_model(ROOT/'models/best_mlp_model.keras',compile=False)
assert models['mlp'].count_params()==833
scores = {n:(m(splits['X_test'],training=False).numpy().ravel() if n=='mlp' else m.predict_proba(splits['X_test'])[:,1]) for n,m in models.items()}
metrics = pd.read_csv(ROOT/'results/ml_vs_dl_comparison.csv').set_index('model')
y = splits['y_test']
for n,score in scores.items():
    threshold = META['models'][n]['threshold']
    pred = (score>=threshold).astype(int)
    vals = [accuracy_score(y,pred),precision_score(y,pred),recall_score(y,pred),f1_score(y,pred),roc_auc_score(y,score),average_precision_score(y,score)]
    np.testing.assert_allclose(vals,metrics.loc[n,['accuracy','precision','recall','f1','roc_auc','pr_auc']].astype(float),rtol=1e-10,atol=1e-12)
    np.testing.assert_array_equal(confusion_matrix(y,pred).ravel(),metrics.loc[n,['tn','fp','fn','tp']].astype(int))
    assert threshold==metrics.loc[n,'threshold']

plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman'], 'font.size':10,
 'axes.titlesize':11,'axes.labelsize':10,'legend.fontsize':9,'axes.spines.top':False,
 'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'pdf.fonttype':42,'savefig.facecolor':'white'})

def save(fig,path,source,transform):
    p = FIG/path
    p.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(p.with_suffix('.pdf'),dpi=300)
    fig.savefig(p.with_suffix('.png'),dpi=300)
    manifest.append({'file':str(p.with_suffix('.pdf').relative_to(REPORT)).replace('\\','/'),
      'source':source,'transform':transform,'size_inches':list(fig.get_size_inches()),'raster_dpi':300})
    plt.close(fig)

fig,ax=plt.subplots(figsize=(6.2,2.8),layout='constrained')
counts=df['Machine failure'].value_counts().sort_index()
bars=ax.bar(['Normal (0)','Panne (1)'],counts,color=[COLORS[0],COLORS[2]])
ax.bar_label(bars,labels=[f'{c:,} ({c/len(df):.2%})'.replace(',',' ').replace('.',',') for c in counts],padding=5)
ax.set(ylabel='Observations',ylim=(0,11200))
save(fig,Path('dataset/classes'),'CSV original, 10 000 lignes','Effectifs et proportions, cible inchangée')

fig,axes=plt.subplots(2,3,figsize=(6.2,4.6),layout='constrained')
bins={}
for ax,col,label in zip(axes.flat,NUM,LABELS):
    _,edges,_=ax.hist(df[col],bins=30,color=COLORS[0],edgecolor='white',linewidth=.3)
    bins[col]=edges.tolist();ax.set(xlabel=label,ylabel='Effectif')
axes.flat[-1].axis('off')
save(fig,Path('eda/distributions'),'CSV original','30 classes de largeur égale par variable, bornes dans statistics.json')

fig,axes=plt.subplots(2,3,figsize=(6.2,4.7),layout='constrained')
for ax,col,label in zip(axes.flat,NUM,LABELS):
    ax.boxplot([df.loc[df['Machine failure']==c,col] for c in [0,1]],tick_labels=['Normal','Panne'],
       widths=.55,flierprops={'markersize':1.4},medianprops={'color':COLORS[2]})
    ax.set(ylabel=label)
axes.flat[-1].axis('off')
save(fig,Path('eda/boxplots'),'CSV original','Médiane, Q1/Q3, moustaches 1,5 IQR ; valeurs extrêmes conservées')

fig,ax=plt.subplots(figsize=(6.2,4.2),layout='constrained')
corr=df[NUM].corr();im=ax.imshow(corr,cmap='RdBu_r',vmin=-1,vmax=1)
ax.grid(False);ax.set_xticks(range(5),['Air','Procédé','Vitesse','Couple','Usure']);ax.set_yticks(range(5),LABELS)
for i in range(5):
    for j in range(5):ax.text(j,i,f'{corr.iloc[i,j]:.2f}',ha='center',va='center',color='white' if abs(corr.iloc[i,j])>.6 else 'black')
fig.colorbar(im,ax=ax,label='Corrélation de Pearson')
save(fig,Path('eda/correlations'),'CSV original','Pearson sur les cinq prédicteurs numériques uniquement')

fig,axes=plt.subplots(1,2,figsize=(6.2,3),layout='constrained')
for ax,(xcol,ycol),xl,yl in zip(axes,[(NUM[2],NUM[3]),(NUM[0],NUM[1])],[LABELS[2],LABELS[0]],[LABELS[3],LABELS[1]]):
    for cls,label,color,marker in [(0,'Normal',COLORS[0],'.'),(1,'Panne',COLORS[2],'x')]:
        part=df[df['Machine failure']==cls]
        ax.scatter(part[xcol],part[ycol],s=4 if cls==0 else 8,alpha=.15 if cls==0 else .7,c=color,marker=marker,label=label,rasterized=True)
    ax.set(xlabel=xl,ylabel=yl);ax.legend(loc='best')
save(fig,Path('eda/relations'),'CSV original, toutes les observations','Deux projections sans ajustement ni sous-échantillonnage ; points rasterisés à 300 dpi')

types=df.groupby('Type')['Machine failure'].agg(['size','sum','mean']).reindex(['L','M','H'])
fig,axes=plt.subplots(1,2,figsize=(6.2,2.8),layout='constrained')
axes[0].bar(types.index,types['size'],color=COLORS[0]);axes[0].set(ylabel='Observations',xlabel='Type')
bars=axes[1].bar(types.index,types['mean']*100,color=COLORS[2]);axes[1].bar_label(bars,fmt='%.2f',padding=3)
axes[1].set(ylabel='Pannes (%)',ylim=(0,5),xlabel='Type')
save(fig,Path('eda/types'),'CSV original','Effectifs et panne/catégorie ; aucun intervalle estimé')

fig,ax=plt.subplots(figsize=(6.2,2.8),layout='constrained')
bars=ax.bar(MODES,df[MODES].sum(),color=COLORS[0]);ax.bar_label(bars,padding=4)
ax.set(ylabel='Indicateurs positifs',ylim=(0,140))
save(fig,Path('eda/modes'),'CSV original','Sommes par mode ; modes non exclusifs, ne pas additionner comme nombre de pannes')

fig,axes=plt.subplots(2,3,figsize=(6.2,4.7),layout='constrained')
for ax,col,title in zip(axes.flat,['accuracy','precision','recall','f1','roc_auc','pr_auc'],['Exactitude','Précision','Rappel','F1','ROC-AUC','Average Precision']):
    bars=ax.bar(['RF','SVM','MLP V1'],metrics[col].astype(float),color=COLORS)
    ax.bar_label(bars,fmt='%.3f',padding=3,fontsize=8)
    ax.set(title=title,ylim=(0,1.12));ax.set_yticks([0,.5,1])
save(fig,Path('evaluation/metrics'),'CSV comparatif réconcilié avec les modèles','Six métriques, échelle commune commençant à zéro ; test historique n=1 500')

fig,axes=plt.subplots(1,3,figsize=(6.2,2.7),layout='constrained')
for ax,(n,row) in zip(axes,metrics.iterrows()):
    cm=np.array([[row.tn,row.fp],[row.fn,row.tp]],int);norm=cm/cm.sum(axis=1,keepdims=True)
    ax.imshow(norm,vmin=0,vmax=1,cmap='Blues');ax.grid(False)
    for i in range(2):
        for j in range(2):ax.text(j,i,f'{cm[i,j]}\n{norm[i,j]:.1%}',ha='center',va='center',fontsize=9,color='white' if norm[i,j]>.6 else 'black')
    ax.set(xticks=[0,1],yticks=[0,1],xticklabels=['0','1'],yticklabels=['0','1'],xlabel='Prédit',ylabel='Réel',title=NAMES[n])
save(fig,Path('evaluation/confusions'),'CSV et inférence réconciliés','Couleur normalisée par classe réelle ; cellules effectif et proportion de la ligne')

for kind in ['roc','pr']:
    fig,ax=plt.subplots(figsize=(6.2,3.8),layout='constrained')
    for (n,s),color,style in zip(scores.items(),COLORS,['-','--',':']):
        if kind=='roc':
            x,z,_=roc_curve(y,s);ax.plot(x,z,color=color,ls=style,label=f'{NAMES[n]} : {metrics.loc[n,"roc_auc"]:.3f}')
        else:
            p,r,_=precision_recall_curve(y,s);ax.step(r,p,where='post',color=color,ls=style,label=f'{NAMES[n]} : AP {metrics.loc[n,"pr_auc"]:.3f}')
    if kind=='roc':
        ax.plot([0,1],[0,1],color='#555555',lw=1,ls='-.',label='Classement aléatoire');ax.set(xlabel='Taux de faux positifs',ylabel='Taux de vrais positifs')
    else:
        ax.axhline(y.mean(),color='#555555',lw=1,ls='-.',label='Prévalence : 3,4 %');ax.set(xlabel='Rappel',ylabel='Précision')
    ax.set(xlim=(0,1),ylim=(0,1.02));ax.legend(loc='best')
    save(fig,Path('evaluation/'+kind),'Scores continus des trois modèles sauvegardés sur le test historique','Aucun lissage ; courbe PR en escalier et référence explicite')

imp=models['random_forest'].feature_importances_
agg=np.r_[imp[:5],imp[5:].sum()];order=np.argsort(agg)
fig,ax=plt.subplots(figsize=(6.2,2.9),layout='constrained')
ax.barh(np.array(LABELS+['Type (L/M/H)'])[order],agg[order],color=COLORS[0]);ax.set(xlabel="Part de diminution d'impureté",xlim=(0,1))
save(fig,Path('machine_learning/importance'),'Attribut feature_importances_ de la forêt sauvegardée','Somme des trois indicatrices Type ; importance non causale, non locale')

fig,ax=plt.subplots(figsize=(6.2,2.5),layout='constrained')
bars=ax.bar(['RF','SVM','MLP V1'],metrics.threshold.astype(float),color=COLORS);ax.bar_label(bars,fmt='%.6f',padding=4)
ax.set(ylim=(0,1),ylabel='Seuil propre au modèle')
save(fig,Path('evaluation/thresholds'),'Metadata et CSV réconciliés','Seuils de validation ; valeurs non comparables comme qualité de modèle')

def flow(path,rows,source):
    # Each row is a chain; shared arrows express sequence, not causal inference.
    fig,ax=plt.subplots(figsize=(6.2,max(1.5,len(rows)*1.1)),layout='constrained')
    ax.axis('off');ax.set(xlim=(0,1),ylim=(0,len(rows)))
    for j,row in enumerate(rows):
        w=.90/len(row);yy=len(rows)-j-.5
        for i,text in enumerate(row):
            xx=.05+i*w
            box=FancyBboxPatch((xx+.012,yy-.30),w-.045,.6,boxstyle='round,pad=.008',ec='#789F9A',fc='#EFF5F1',lw=.8)
            ax.add_patch(box);ax.text(xx+w/2-.01,yy,text,ha='center',va='center',fontsize=9)
            if i<len(row)-1:ax.annotate('',xy=(xx+w+.005,yy),xytext=(xx+w-.03,yy),arrowprops={'arrowstyle':'->','color':'#193B40'})
    save(fig,Path(path),source,'Schéma original des contrats et opérations réellement présents ; pas de nouveaux résultats')

flow('architecture/project', [['CSV AI4I\n10 000 × 14','EDA / contrôle\nlabels conservés','Split stratifié\n70 / 15 / 15'],['Train seul\nfit du prétraitement','RF / SVM\nMLP V1–V3','Validation\nchoix et seuils'],['Artefacts figés\nmodèles + metadata','Test historique\ncomparaison','Streamlit\ninférence locale']], 'Notebooks 01–04 et modules app_src')
flow('dataset/schema',[['2 identifiants\nexclus','6 prédicteurs\nType + 5 mesures','6 labels\ncible + 5 modes']], 'En-tête du CSV : 14 colonnes')
flow('preprocessing/pipeline',[['6 entrées brutes','ColumnTransformer\najusté sur train','8 sorties float32'],['5 mesures\nunités conservées','StandardScaler\nmu / sigma train','5 valeurs\nstandardisées'],['Type L / M / H','OneHotEncoder\nordre explicite','3 indicatrices\nbinaires']], 'Préprocesseur sauvegardé et notebook 02')
flow('preprocessing/split',[['Train : 7 000\n237 pannes','Validation : 1 500\n51 pannes','Test : 1 500\n51 pannes'],['Ajustement\nparamètres / poids','Architecture\net seuils','Comparaison\nhistorique']], 'NPZ et listes UDI des metadata')
flow('machine_learning/forest',[['8 caractéristiques','200 arbres\nbootstrap / sqrt','Moyenne des\nprobabilités'],['Sous-échantillons\ndu train','Décisions\nnon linéaires','Score ≥ 0,125\ndécision RF']], 'Paramètres du RandomForestClassifier sauvegardé')
flow('machine_learning/svm',[['8 caractéristiques\nstandardisées','Noyau RBF\nC = 10','SVC\nprobability=True'],['Marge dans un\nespace transformé','Score probabiliste\ncalibration interne','Score ≥ seuil SVM\ndécision indépendante']], 'SVC sauvegardé, notebook 03 ; schéma conceptuel sans frontière inventée')
for name,layers,drop in [('v1',[32,16],.2),('v2',[64,32],.3),('v3',[32,16,8],.3)]:
    row=['Entrée\n8']+[f'Dense {v}\nReLU'+(f'\nDropout {drop}' if i==0 else '') for i,v in enumerate(layers)]+['Dense 1\nsigmoid']
    flow('deep_learning/mlp_'+name,[row], 'Définition MLP_'+name.upper()+' du notebook 04')
flow('deep_learning/selection',[['V1 / V2 / V3\ntrain seulement','Arrêt anticipé\nval_loss','AP de validation\nV1 retenue'],['Poids restaurés\nsans nouveau fit','Seuil de validation\nlié au modèle','Sauvegarde Keras\nempreinte SHA-256']], 'Notebook 04 et metadata deep_learning')
flow('evaluation/workflow',[['Modèles figés\nseuils figés','Même X_test\n1 500 lignes','Scores continus\nROC-AUC / AP'],['Labels y_test\n51 pannes','Score ≥ seuil\npropre au modèle','Confusions / F1\nprécision / rappel']], 'Notebook 04 et vérification indépendante du rapport')
flow('architecture/application',[['Utilisateur\n6 mesures','UI Streamlit\nformulaire','Validation\nstricte'],['Préprocesseur\nsauvegardé','RF / SVM / MLP\nindépendants','Classes et scores\nseuils spécifiques']], 'app_src/validation.py, inference.py, artifacts.py et views.py')
flow('architecture/team',[['Saad Sahraoui\nEDA / ML','Hamid Belhous\nDeep Learning','Hassan Elhajjam\nApplication']], 'Attribution confirmée par l’utilisateur le 9 décembre 2026 ; trois contributions, sans inférence depuis les seuls auteurs Git')

history=ROOT/'results/figures/13_dl_training_curves.png'
target=FIG/'deep_learning/training_history_original.png';shutil.copy2(history,target)
manifest.append({'file':str(target.relative_to(REPORT)).replace('\\','/'),'source':'results/figures/13_dl_training_curves.png',
 'sha256':digest(history),'transform':'Copie native inchangée de la figure historique ; séries numériques non sauvegardées, aucune courbe reconstruite'})

quality={'rows':len(df),'columns':len(df.columns),'normal':int((df['Machine failure']==0).sum()),'failures':int(df['Machine failure'].sum()),
 'missing':int(df.isna().sum().sum()),'duplicates':int(df.duplicated().sum()),
 'target_mode_disagreements':int((df['Machine failure']!=df[MODES].max(axis=1)).sum()),
 'target1_modes0':int(((df['Machine failure']==1)&(df[MODES].max(axis=1)==0)).sum()),
 'target0_modes1':int(((df['Machine failure']==0)&(df[MODES].max(axis=1)==1)).sum())}
stats={'quality':quality,'numeric':df[NUM].describe().to_dict(),'types':types.to_dict(),'modes':df[MODES].sum().to_dict(),
 'correlations':corr.to_dict(),'histogram_bins':bins,'importance':dict(zip(LABELS+['Type'],agg.tolist())),
 'versions':{p:importlib.metadata.version(p) for p in ['numpy','pandas','matplotlib','scikit-learn','tensorflow','keras']},
 'python':platform.python_version(),'verified_metrics':metrics.reset_index().to_dict('records'),
 'protected_files':len(protected),'retraining':False,'method':'Read-only saved-model inference; no fit, new split or threshold selection'}
(EVID/'statistics.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
(EVID/'figure_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

def tex(s):
    return str(s).replace('&',r'\&').replace('_',r'\_').replace('%',r'\%')
def table(filename,headers,rows,widths=None):
    spec=widths or ('l'+'r'*(len(headers)-1))
    text='\\begin{tabular}{'+spec+'}\n\\toprule\n'+' & '.join(headers)+r' \\'+ '\n\\midrule\n'
    text+='\n'.join(' & '.join(map(str,row))+r' \\' for row in rows)+'\n\\bottomrule\n\\end{tabular}\n'
    (GEN/filename).write_text(text,encoding='utf-8')
table('descriptive.tex',['Variable','Min.','Moyenne','Écart-type','Max.'],[[l,*[f'{v:.2f}'.replace('.',',') for v in [df[c].min(),df[c].mean(),df[c].std(),df[c].max()]]] for c,l in zip(NUM,LABELS)])
table('types.tex',['Type','Observations','Pannes','Prévalence'],[[t,int(r['size']),int(r['sum']),f'{r["mean"]*100:.3f}'.replace('.',',')+r'\,\%'] for t,r in types.iterrows()])
table('metrics.tex',['Mesure','RF','SVM','MLP V1'],[[label,*[f'{metrics.loc[n,c]:.4f}'.replace('.',',') for n in NAMES]] for c,label in [('accuracy','Exactitude'),('precision','Précision'),('recall','Rappel'),('f1','F1'),('roc_auc','ROC-AUC'),('pr_auc','Average Precision')]])
table('counts.tex',['Modèle','VN','FP','FN','VP','Seuil'],[[NAMES[n],int(r.tn),int(r.fp),int(r.fn),int(r.tp),f'{r.threshold:.10f}'.replace('.',',')] for n,r in metrics.iterrows()])
attempts=META['model_selection']['attempted_configurations']
table('candidates.tex',['Famille','Candidat','Configuration','AP validation'],[[tex(r['model']),r['candidate_id'],('profondeur '+str(r['parameters']['max_depth'])+', feuille '+str(r['parameters']['min_samples_leaf'])) if r['model']=='random_forest' else 'C = '+str(r['parameters']['C']),f'{r["validation_ap"]:.6f}'.replace('.',',')] for r in attempts])
table('dl_selection.tex',['MLP','AP validation','Époques','Meilleure époque','Fit (s)'],[[tex(r['architecture']),f'{r["validation_ap"]:.6f}'.replace('.',','),r['epochs_run'],r['best_epoch'],f'{r["training_seconds"]:.2f}'.replace('.',',')] for r in META['deep_learning']['architectures']])
assert all(digest(ROOT/p)==v for p,v in protected.items())
print(json.dumps({'quality':quality,'figures':len(manifest),'protected':len(protected),'metrics_reconciled':True},ensure_ascii=False))
