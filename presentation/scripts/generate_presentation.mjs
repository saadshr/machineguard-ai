import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const MOD=process.env.RUNTIME_NODE_MODULES;
if(!MOD) throw new Error('Set RUNTIME_NODE_MODULES to the verified bundled Node packages directory.');
const {Presentation,PresentationFile}=await import(pathToFileURL(path.join(MOD,'@oai/artifact-tool/dist/artifact_tool.mjs')));
const SKILL=process.env.PRESENTATIONS_SKILL_DIR;
if(!SKILL) throw new Error('Set PRESENTATIONS_SKILL_DIR to the installed Presentations skill.');
const {defineLayoutSlot,fillLayoutSlot,addSlideNumber}=await import(pathToFileURL(path.join(SKILL,'container_tools/native_layout_slots.mjs')));
const {makeSpeakerNotesParagraphs}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')));
const D=JSON.parse(await fs.readFile(path.join(ROOT,'.work/presentation/data.json'),'utf8'));
const E=JSON.parse(await fs.readFile(path.join(ROOT,'presentation/evidence/keras_source_excerpt.json'),'utf8'));
const pres=Presentation.create({slideSize:{width:1920,height:1080}});
const C={bg:'#071426',panel:'#0B1930',line:'#25405B',white:'#F4F7FC',muted:'#9AA9BC',blue:'#2878F0',cyan:'#21D4D8',mint:'#38D9B0',amber:'#F4B544',red:'#F05D69'};
const F='Arial',H='Bahnschrift',MONO='Consolas';
const P=(x,y,w,h)=>({left:x,top:y,width:w,height:h});
const noLine={style:'solid',fill:'none',width:0};
function shape(s,x,y,w,h,fill=C.panel,geometry='rect',stroke='none'){
 return s.shapes.add({name:geometry,geometry,position:P(x,y,w,h),fill,line:{style:'solid',fill:stroke,width:stroke==='none'?0:1.5}});
}
function text(s,value,x,y,w,h,size=22,color=C.white,bold=false,align='left',family=F,name='Text'){
 const q=s.shapes.add({name,geometry:'textbox',position:P(x,y,w,h),fill:'none',line:noLine});
 q.text=value; q.text.style={typeface:family,fontSize:`${size}pt`,color,bold,alignment:align,verticalAlignment:'top',insets:0,wrap:'square'}; return q;
}
function line(s,x,y,w,h,color=C.line,width=2){return s.shapes.add({name:'Connection',geometry:'line',position:{left:Math.min(x,x+w),top:Math.min(y,y+h),width:Math.abs(w),height:Math.abs(h),verticalFlip:h<0,horizontalFlip:w<0},fill:'none',line:{style:'solid',fill:color,width}});}
function box(s,label,x,y,w,h,color=C.cyan,size=22){
 const q=shape(s,x,y,w,h,C.panel,'roundRect',color); q.text=label;
 q.text.style={typeface:F,fontSize:`${size}pt`,color:C.white,alignment:'center',verticalAlignment:'middle',insets:12};return q;
}
function connect(s,a,b,color=C.cyan){s.shapes.connect(a,b,{kind:'straight',fromSide:'right',toSide:'left',line:{style:'solid',fill:color,width:2},tail:{type:'triangle'}});}
async function image(s,file,x,y,w,h,fit='contain',alt=''){
 const bytes=await fs.readFile(path.join(ROOT,file));
 s.images.add({blob:bytes,contentType:file.endsWith('.svg')?'image/svg+xml':file.match(/jpe?g$/)?'image/jpeg':'image/png',alt:alt||file,position:P(x,y,w,h),fit});
}
async function screen(s,file,x,y,w){
 const h=w*9/16; shape(s,x-5,y-39,w+10,h+44,'#152A3E','roundRect');
 [C.red,C.amber,C.mint].forEach((c,i)=>shape(s,x+15+i*24,y-26,10,10,c,'ellipse'));
 await image(s,'reports/latex/figures/streamlit/'+file,x,y,w,h);
}
const master=pres.masters.add('MachineGuard body');
shape(master,0,0,1920,1080,C.bg);
text(master,'MachineGuard AI',94,1026,300,30,11,C.muted);
addSlideNumber(master,{position:P(1780,1026,55,30),style:{typeface:F,fontSize:'11pt',color:C.muted,alignment:'right',insets:0}});
const layout=pres.layouts.add('Engineering exhibit');layout.setParentLayoutId(master.id);
const slots={
 kicker:defineLayoutSlot(layout,{name:'Section',type:'body',index:2,position:P(94,57,1600,30),style:{typeface:F,fontSize:'13pt',color:C.cyan,insets:0}}),
 title:defineLayoutSlot(layout,{name:'Title',type:'title',index:0,position:P(90,106,1740,140),style:{typeface:H,fontSize:'38pt',bold:true,color:C.white,insets:0}}),
 subtitle:defineLayoutSlot(layout,{name:'Subtitle',type:'subtitle',index:1,position:P(94,259,1720,80),style:{typeface:F,fontSize:'20pt',color:C.muted,insets:0}}),
 source:defineLayoutSlot(layout,{name:'Source',type:'body',index:3,position:P(400,1026,1330,32),style:{typeface:F,fontSize:'11pt',color:C.muted,insets:0}})
};
const storyboard=[];
function slide(section,title,subtitle,source,cues,refs=[]){
 const s=pres.slides.add({layoutId:layout.id}); s.background.fill=C.bg;
 for(const [key,value] of Object.entries({kicker:section,title,subtitle,source}))fillLayoutSlot(s,slots[key],value);
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources:refs.length?refs:[source,'Rapport final MachineGuard AI, chapitre correspondant. Dépôt : https://github.com/saadshr/machineguard-ai']});
 storyboard.push({slide:pres.slides.items.length,section,title,subtitle,source,cues});return s;
}
function metric(s,value,label,x,y,w=450,color=C.cyan){text(s,value,x,y,w,110,60,color,true,'left',H);text(s,label,x,y+125,w,92,22,C.muted);}
function chart(s,title,categories,series,x,y,w,h,{max=1,format='0.00',horizontal=false,legend=false}={}){
 const c=s.charts.add('bar',{name:title,position:P(x,y,w,h),title,titleTextStyle:{typeface:F,fontSize:24,fill:C.white},
 categories,series:series.map((a,i)=>({name:a.name,values:a.values,fill:a.color||[C.cyan,C.mint,C.amber][i],valuesFormatCode:format})),
 chartFill:C.bg,plotAreaFill:C.bg,chartLine:noLine,plotAreaLine:noLine,hasLegend:legend,
 legend:{position:'bottom',textStyle:{typeface:F,fontSize:22,fill:C.white}},
 barOptions:{direction:horizontal?'bar':'column',grouping:'clustered',gapWidth:95},
 dataLabels:{showValue:true,position:'outEnd',numberFormatCode:format,numberFormatSourceLinked:false,textStyle:{typeface:F,fontSize:24,fill:C.white}},
 xAxis:{textStyle:{typeface:F,fontSize:24,fill:C.muted},line:{style:'solid',fill:C.line,width:1},majorGridlines:null},
 yAxis:{min:0,max:max,textStyle:{typeface:F,fontSize:20,fill:C.muted},numberFormatCode:format.includes('%')?'0%':max>1?'0':'0.0',majorGridlines:{style:'solid',fill:C.line,width:1}}});
 return c;
}
function mlp(s,widths,x,y,w,h,color=C.cyan){
 const nodes=[];
 widths.forEach((n,i)=>{
  const count=Math.min(n,5), xx=x+i*w/(widths.length-1), arr=[];
  for(let j=0;j<count;j++)arr.push(shape(s,xx-14,y+h/2+(j-(count-1)/2)*52,28,28,C.bg,'ellipse',color));
  nodes.push(arr);text(s,String(n),xx-65,y+h+25,130,55,30,color,true,'center',H);
  if(n>5)text(s,'…',xx-20,y+h/2-10,40,42,18,C.muted,false,'center');
 });
 for(let i=0;i<nodes.length-1;i++)for(const a of nodes[i])for(const b of nodes[i+1]){
  const aa=a.position,bb=b.position;line(s,aa.left+28,aa.top+14,bb.left-aa.left-28,bb.top-aa.top,C.line,1);
 }
 // Nodes are symbolic representatives. Numeric labels give the actual full layer sizes.
}
// 01 — Cover, with institutional placement from the supplied composition reference.
{
 const s=pres.slides.add();s.background.fill=C.bg;
 await image(s,'presentation/assets/images/cnc-mikhail-nilov.jpg',0,0,1920,1080,'cover','Photographie CNC, Mikhail Nilov, Pexels');
 shape(s,0,0,1920,1080,'linear(0deg, #071426/96 0%, #071426/83 50%, #071426/60 100%)');
 shape(s,72,58,370,150,'#F4F7FC','roundRect');
 await image(s,'reports/latex/logos/EnsamLogoSVGSansBg.png',90,74,125,115);
 await image(s,'reports/latex/logos/um5logo.png',235,77,185,110);
 text(s,'SOUTENANCE DE PROJET',520,94,920,55,23,C.white,true,'center',H);
 text(s,'Filière INDIA',520,155,920,45,18,C.muted,false,'center');
 await image(s,'assets/machineguard-mark.svg',1650,74,75,75);
 text(s,'INDUSTRIAL\nINTELLIGENCE',1740,85,150,70,13,C.mint,true);
 text(s,'MACHINEGUARD AI',120,350,1680,160,78,C.white,true,'center',H);
 text(s,'Intelligent Industrial Maintenance Through\nMachine Learning & Deep Learning',280,538,1360,110,27,C.white,false,'center');
 text(s,'RÉALISÉ PAR',510,754,900,35,13,C.cyan,true,'center');
 text(s,'Saad Sahraoui     Hamid Belhous     Hassan Elhajjam',290,805,1340,70,26,C.white,true,'center');
 text(s,'ENCADRÉ PAR   Pr Lasri',500,911,920,45,20,C.white,false,'center');
 text(s,'ENSAM Rabat     Université Mohammed V de Rabat     Année universitaire 2026–2027',180,1015,1560,35,14,C.muted,false,'center');
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:['Ouvrir sur la question : comment relier des données industrielles, une comparaison de modèles et une interface contrôlée ? Démonstrateur académique sur données synthétiques. Jury non confirmé, donc omis.'],sources:['Rapport final, couverture et note de traçabilité. Référence utilisateur : photographie de soutenance, structure uniquement.','Photo CNC : Mikhail Nilov, https://www.pexels.com/photo/close-up-photo-of-an-industrial-machine-9242913/ ; licence https://www.pexels.com/license/ ; recadrage et voile marine. Illustration de contexte sans lien avec un déploiement du projet.']});
 storyboard.push({slide:1,section:'Couverture',title:'MachineGuard AI'});
}
// 02
{
 const s=slide('01   PROBLÈME INDUSTRIEL','La maintenance se décide à partir d’informations de nature différente','De la réaction à la panne au suivi de l’état de fonctionnement','Source : rapport final, chapitre 1',['Présenter les stratégies comme des logiques de décision. Le projet classe un état courant. Il ne mesure pas un délai avant panne.']);
 const names=['Corrective','Préventive','Conditionnelle','Prédictive'];const desc=['Intervenir après\nla défaillance','Intervenir selon\nun calendrier','Intervenir selon\nl’état observé','Anticiper une\névolution future'];
 names.forEach((n,i)=>{let x=94+i*445;text(s,String(i+1).padStart(2,'0'),x,407,400,90,53,i===2?C.mint:C.line,true,'left',H);text(s,n,x,530,410,60,29,C.white,true);text(s,desc[i],x,625,400,140,24,C.muted);});
 shape(s,980,840,770,90,C.panel);text(s,'Notre tâche : classifier une panne courante',1000,863,730,55,23,C.mint,true);
}
// 03
{
 const s=slide('01   PROBLÈME INDUSTRIEL','Comment détecter un événement rare sans masquer les erreurs ?','Une question de classification binaire à partir de six attributs','Source : rapport final, introduction et chapitre 1',['Faire distinguer le classement des scores et la décision à seuil. Ni date de panne ni RUL.']);
 const center=box(s,'État de panne\ncourant',760,520,400,160,C.cyan,31);
 const labels=[['Données fiables',140,390],['Pannes rares',1380,390],['Modèles comparables',140,765],['Décisions explicites',1380,765]];
 for(const [v,x,y] of labels){const b=box(s,v,x,y,400,110,C.line,24);s.shapes.connect(b,center,{kind:'straight',line:{style:'solid',fill:C.line,width:2}});}
 text(s,'Six mesures',785,390,350,60,21,C.muted,false,'center');text(s,'Trois sorties indépendantes',690,735,550,60,21,C.muted,false,'center');
}
// 04
{
 const s=slide('02   DONNÉES','La classe panne représente seulement 3,39 % du dataset','AI4I 2020, jeu synthétique UCI de 10 000 observations','Source : CSV AI4I 2020 et rapport final, chapitre 2',['Une prédiction toujours normale atteindrait 96,61 % d’exactitude sur ce jeu complet. Cette référence révèle pourquoi l’accuracy seule est insuffisante.'],['Rapport final, chapitre 2. data/raw/ai4i2020.csv','UCI AI4I 2020 : https://doi.org/10.24432/C5HS5C']);
 metric(s,'10 000','observations',94,393);metric(s,'14','colonnes',94,688);
 chart(s,'Part des classes (%)',['Normal','Panne'],[{name:'Part des observations',values:[.9661,.0339],color:C.cyan}],650,370,1100,470,{format:'0.00%'});
 text(s,'9 661 normales',730,880,480,55,28,C.white,true);text(s,'339 pannes',1320,880,430,55,28,C.red,true);
}
// 05
{
 const s=slide('02   DONNÉES','Six attributs décrivent chaque observation machine','Représentation physique conceptuelle, sans capteurs connectés au démonstrateur','Source : dictionnaire AI4I 2020 et rapport final, chapitre 2',['Le Type décrit une catégorie de qualité L/M/H. Les cinq mesures conservent leurs unités physiques. Aucun identifiant ou mode de panne ne devient prédicteur.']);
 await image(s,'presentation/assets/images/cnc-mikhail-nilov.jpg',650,365,620,570,'cover');
 const a=[['Type','L / M / H',94,395],['Température de l’air','K',94,600],['Température du procédé','K',94,805],['Vitesse de rotation','tr/min',1380,395],['Couple','N·m',1380,600],['Usure de l’outil','min',1380,805]];
 for(const [label,unit,x,y] of a){text(s,label,x,y,440,80,24,C.white,true);text(s,unit,x,y+80,440,60,25,C.cyan);}
}
// 06
{
 const s=slide('02   DONNÉES','Les mesures présentent des dépendances et des distributions distinctes','Les labels et valeurs atypiques restent conservés dans les analyses','Source : figures authentiques du rapport final, chapitre 2',['Les corrélations ne prouvent pas un mécanisme causal. Les 27 incohérences entre cible et modes sont documentées, sans nettoyage implicite.']);
 shape(s,94,365,1050,550,'#FFFFFF','roundRect');await image(s,'reports/latex/figures/eda/distributions.png',110,382,1018,510);
 shape(s,1200,365,625,550,'#FFFFFF','roundRect');await image(s,'reports/latex/figures/eda/correlations.png',1215,380,595,520);
 text(s,'Cinq distributions, unités physiques conservées',110,932,1030,50,19,C.muted);text(s,'Air / procédé : r ≈ 0,876',1210,932,620,50,19,C.cyan);
}
// 07
{
 const s=slide('03   PRÉTRAITEMENT','Le train fixe le prétraitement des six entrées vers huit caractéristiques','Split stratifié 70 / 15 / 15, graine 42','Source : notebook 02, metadata et rapport final, chapitre 3',['Le scaler voit uniquement les 7 000 observations de train. Le même transformateur s’applique aux trois modèles. Les poids de classe concernent l’apprentissage, sans changer le nombre de colonnes.']);
 const splits=[['Train','7 000','237 pannes'],['Validation','1 500','51 pannes'],['Test historique','1 500','51 pannes']];
 splits.forEach((v,i)=>{let x=94+i*600;metric(s,v[1],v[0]+'\n'+v[2],x,370,500,i?C.muted:C.mint);});
 const raw=box(s,'6 entrées brutes',94,770,380,100,C.line,23);
 const numeric=box(s,'5 numériques\nStandardScaler',690,670,440,110,C.line,23);
 const category=box(s,'Type L / M / H\nOneHotEncoder',690,830,440,110,C.line,23);
 const transformed=box(s,'8 caractéristiques\nfloat32',1390,770,420,100,C.mint,23);
 for(const branch of [numeric,category]){connect(s,raw,branch);connect(s,branch,transformed);}
 text(s,'Pondération des classes calculée sur le train : normale 0,518 / panne 14,768',94,965,1700,44,21,C.muted);
}
// 08
{
 const s=slide('04   MACHINE LEARNING','RF et SVM abordent la non-linéarité avec deux mécanismes','Deux baselines sur les mêmes huit caractéristiques et les mêmes partitions','Source : notebook 03 et rapport final, chapitre 3',['Les points du schéma SVM sont conceptuels et ne représentent pas les observations du dataset. RF moyenne ses arbres, sans fusion avec SVM ou MLP.']);
 text(s,'Random Forest',94,375,770,60,30,C.cyan,true);text(s,'SVM à noyau RBF',1040,375,780,60,30,C.mint,true);
 for(let k=0;k<3;k++){let x=140+k*245;const a=shape(s,x+55,490,28,28,C.cyan,'ellipse');for(let j=0;j<2;j++){let b=shape(s,x+j*130,600,26,26,C.cyan,'ellipse');s.shapes.connect(a,b,{kind:'straight',line:{style:'solid',fill:C.line,width:2}});}}
 let agg=box(s,'Moyenne des probabilités de 200 arbres',110,740,770,90,C.line,23);
 text(s,'Profondeur : None\nFeuille minimale : 1\nclass_weight = balanced',110,863,800,120,21,C.muted);
 for(let i=0;i<18;i++){const j=i%9,x=(i<9?1120:1570)+(j%3)*72,y=490+Math.floor(j/3)*65;shape(s,x,y,18,18,i<9?C.mint:C.amber,'ellipse');}
 shape(s,1480,465,3,230,C.muted);shape(s,1430,465,2,230,C.line);shape(s,1530,465,2,230,C.line);text(s,'Marge dans un espace transformé (concept)',1080,710,720,60,19,C.muted);
 text(s,'C = 10, gamma = scale\nprobability = True\nclass_weight = balanced',1060,790,740,150,23,C.muted);
}
// 09
{
 const s=slide('04   MACHINE LEARNING','La validation sélectionne les candidats et les seuils','Trois candidats RF et trois SVM, recherche limitée','Source : metadata ML et rapport final, chapitre 3',['Le SVM gagne la sélection ML selon l’AP de validation. Le classement ultérieur du test ne remplace pas cette décision. La règle de seuil maximise F1 sous rappel de validation ≥ 0,80.']);
 chart(s,'AP de validation des candidats',['RF 0','RF 1','RF 2','SVM 0','SVM 1','SVM 2'],[{name:'AP validation',values:[.672926,.630272,.607971,.624504,.643351,.679824],color:C.cyan}],94,370,1130,520,{max:1,format:'0.000'});
 text(s,'SVM retenu en ML',1310,415,500,80,29,C.mint,true);text(s,'AP validation 0,679824',1310,525,500,70,24,C.white);
 text(s,'Seuil RF : 0,125\nSeuil SVM : 0,11989645',1310,655,500,120,24,C.muted);text(s,'Choix sur validation\nTest historique réservé à la comparaison',1310,820,500,130,21,C.amber);
}
// 10
{
 const s=slide('05   DEEP LEARNING','Le MLP explore des interactions apprises entre les caractéristiques','Une hypothèse de modélisation tabulaire à comparer aux baselines','Source : notebook 04 et rapport final, chapitre 4',['Introduire le MLP comme une famille supplémentaire. Ni mémoire temporelle, ni réseau convolutionnel, ni supériorité générale supposée.']);
 mlp(s,[8,32,16,1],200,400,1100,370,C.cyan);
 text(s,'Entrée',150,900,250,50,23,C.muted);text(s,'Couches denses ReLU',520,900,660,50,23,C.muted,false,'center');text(s,'Score',1250,900,250,50,23,C.muted);
 text(s,'Apprendre des\ntransformations\nnon linéaires',1480,490,350,180,30,C.white,true);text(s,'Comparer sur le même\nprotocole expérimental',1480,760,350,140,23,C.mint);
}
// 11
{
 const s=slide('05   DEEP LEARNING','Chaque neurone compose une somme pondérée et une activation','Les biais déplacent les activations et les non-linéarités enrichissent le réseau','Source : rapport final, chapitre 4, Goodfellow et al. (2016)',['Les connexions représentent des poids entraînables. ReLU vaut max(0,z). La sigmoid produit un score entre 0 et 1, distinct d’une garantie de calibration.']);
 const inp=[];for(let i=0;i<4;i++)inp.push(box(s,['x₁','x₂','x₃','x₈'][i],130,390+i*145,180,90,C.line,27));
 const sum=box(s,'Σ',650,560,180,150,C.cyan,54);for(const a of inp)s.shapes.connect(a,sum,{kind:'straight',line:{style:'solid',fill:C.line,width:2}});
 let relu=box(s,'f(z)',1070,560,230,150,C.mint,43);connect(s,sum,relu);let out=box(s,'a',1550,560,170,150,C.cyan,46);connect(s,relu,out);
 text(s,'Poids w et biais b',425,410,500,60,26,C.muted);text(s,'z = W·x + b',560,830,450,80,38,C.cyan,true);text(s,'a = f(z)',1160,830,450,80,38,C.mint,true);
 text(s,'Couches cachées : ReLU',1020,400,700,60,25,C.white);text(s,'Sortie : sigmoid',1380,750,390,60,24,C.muted);
}
// 12
{
 const s=slide('05   DEEP LEARNING','Trois architectures réelles, une référence compacte de 833 paramètres','Couches cachées ReLU, sortie sigmoid. Les tailles indiquent toutes les unités','Source : notebook 04 et configuration Keras sauvegardée',['Le dropout intervient après la première couche cachée. Les couches cachées utilisent ReLU, la sortie sigmoid. V2 : 2 689 paramètres, Adam 0,001, batch 64, maximum 100 époques. V3 : 961 paramètres, Adam 0,0005, batch 16, maximum 50 époques.']);
 const rows=[['V1',[8,32,16,1],833,'Dropout 0,2 après 32',C.mint],['V2',[8,64,32,1],2689,'Dropout 0,3 après 64',C.cyan],['V3',[8,32,16,8,1],961,'Dropout 0,3 après 32',C.amber]];
 rows.forEach((r,i)=>{const y=385+i*195;text(s,r[0],94,y+45,150,70,34,r[4],true);let prev; r[1].forEach((n,j)=>{let b=box(s,String(n),280+j*215,y+35,160,85,r[4],27);if(prev)connect(s,prev,b,r[4]);prev=b;});text(s,`${r[2].toLocaleString('fr-FR')} paramètres\n${r[3]}`,1400,y+30,400,115,23,C.white);});
 text(s,'V1 : Adam 0,001     Batch 32     Maximum 100 époques',280,965,1450,45,23,C.mint,true);
}
// 13
{
 const s=slide('05   DEEP LEARNING','L’apprentissage minimise la BCE, puis restaure les meilleurs poids','Early Stopping sur val_loss, patience 10','Source : notebook 04, cellule 5, lignes exactes',['Expliquer forward, coût pondéré, rétropropagation, Adam puis validation. Le code affiché est une sélection de lignes exactes, sans réécriture. La sélection d’architecture utilise ensuite l’AP de validation.']);
 const steps=['Initialiser les poids','Propagation avant','BCE pondérée','Backpropagation + Adam','Validation et arrêt anticipé'];
 steps.forEach((v,i)=>{text(s,String(i+1).padStart(2,'0'),95,384+i*109,80,60,24,C.cyan,true);text(s,v,205,384+i*109,590,70,24,C.white);});
 shape(s,870,370,955,580,'#101D2F','roundRect',C.line);text(s,'notebooks/04_deep_learning.ipynb   cellule 5',905,395,890,45,16,C.muted,false,'left',MONO);
 const indices=[0,1,2,3,4,19,20,32,33,34,35,36,38];
 // Resolve exact line numbers from source strings rather than synthesizing an example.
 const lines=E.lines;const start=lines.findIndex(l=>l.startsWith('model_v1 ='));
 const selected=lines.slice(start,start+7).map((v,i)=>[start+i+1,v]);
 selected.forEach(([n,v],i)=>{text(s,String(n),895,463+i*50,55,38,14,C.muted,false,'right',MONO);text(s,v,971,463+i*50,830,48,13,v.includes('Dense')?C.mint:v.includes('def ')?C.cyan:C.white,false,'left',MONO);});
 text(s,'ℓ(y,s) = −[ y log(s) + (1−y) log(1−s) ]',905,897,870,45,19,C.amber,false,'left',F);
}
// 14
{
 const s=slide('05   DEEP LEARNING','V1 obtient la meilleure AP de validation parmi les trois MLP','Le choix porte sur les scores de validation après restauration des poids','Source : metadata DL et rapport final, tableau 4.1',['Le faible écart entre V1 et V2 ne prouve pas une différence statistique générale. V1 exécute 57 époques et restaure la 47e. V3 atteint son maximum de 50 époques.']);
 chart(s,'Average Precision sur validation',['MLP V1','MLP V2','MLP V3'],[{name:'AP validation',values:D.metadata.deep_learning.architectures.map(r=>r.validation_ap),color:C.mint}],94,370,1160,530,{format:'0.000000'});
 text(s,'Meilleure époque restaurée',1340,410,480,90,25,C.white,true);
 D.metadata.deep_learning.architectures.forEach((r,i)=>{text(s,`V${i+1}     ${r.best_epoch} / ${r.epochs_run}`,1340,550+i*100,450,75,34,i===0?C.mint:C.muted,true);});
 text(s,'époque retenue / époques exécutées',1340,900,470,60,18,C.muted);
}
// 15
{
 const s=slide('05   DEEP LEARNING','Le modèle livré conserve le lien entre poids, seuil et empreinte','V1 devient le seul réseau chargé par l’application','Source : modèle Keras, metadata et rapport final, chapitre 4',['Le seuil se choisit sur validation après restauration des poids. Aucun nouveau fit après ce choix. L’empreinte associe l’artefact effectivement chargé aux metadata.']);
 let prev;['Train','Validation','Choix V1','Seuil','Sauvegarde','Inférence'].forEach((v,i)=>{let b=box(s,v,94+i*292,390,247,100,i===2?C.mint:C.line,22);if(prev)connect(s,prev,b);prev=b;});
 text(s,'0,6173216700553894',94,605,1050,130,53,C.mint,true,'left',H);text(s,'Seuil V1 sélectionné sur validation',94,760,1050,70,25,C.muted);
 shape(s,1220,590,605,330,C.panel,'roundRect',C.line);text(s,'best_mlp_model.keras',1260,630,530,70,25,C.white,true,'left',MONO);
 text(s,'Entrée : (N, 8)\nSortie : (N, 1)\nSHA-256',1260,735,500,140,24,C.muted);
 text(s,D.metadata.models.mlp.model_sha256.slice(0,16)+'…',1260,870,520,45,19,C.cyan,false,'left',MONO);
}
// 16
{
 const s=slide('06   TEST HISTORIQUE','RF et V1 détectent 43 des 51 pannes avec des fausses alertes proches','Comparaison sur les mêmes 1 500 observations, seuils de validation figés','Source : résultats réconciliés et rapport final, tableaux 5.1–5.2',['RF et MLP ont 8 faux négatifs. Les dénominateurs sont 51 pannes et 1 449 observations normales. Le SVM en manque 11. Aucune somme monétaire n’est associée aux erreurs.']);
 const rows=[D.metrics[0],D.metrics[2],D.metrics[1]];
 chart(s,'Pannes détectées et fausses alertes (observations)',['RF','MLP V1','SVM'],[{name:'Pannes détectées / 51',values:rows.map(r=>+r.tp),color:C.mint},{name:'Fausses alertes / 1 449',values:rows.map(r=>+r.fp),color:C.amber}],94,370,1160,570,{max:100,format:'0',legend:true});
 metric(s,'0,7499','Average Precision de RF\nMeilleure AP sur ce test historique',1350,485,470,C.cyan);
 text(s,'RF : 66 fausses alertes\nV1 : 68 fausses alertes',1350,815,470,120,23,C.muted);
}
// 17
{
 const s=slide('06   TEST HISTORIQUE','La matrice de confusion relie chaque métrique à des observations','Classe positive : panne, valeurs brutes, mêmes lignes de test','Source : rapport final, chapitre 5 et CSV de comparaison',['Précision = TP/(TP+FP), rappel = TP/(TP+FN), F1 combine précision et rappel. ROC-AUC et AP utilisent les scores continus. L’AP est celle de scikit-learn, sans intégration trapézoïdale.']);
 const rows=[D.metrics[0],D.metrics[1],D.metrics[2]];
 rows.forEach((r,i)=>{let x=94+i*590;text(s,['Random Forest','SVM','MLP V1'][i],x,375,540,60,27,[C.cyan,C.amber,C.mint][i],true);
  text(s,'Prédit : normal      panne',x+38,468,500,45,17,C.muted);
  [[r.tn,'TN',0,0],[r.fp,'FP',1,0],[r.fn,'FN',0,1],[r.tp,'TP',1,1]].forEach(([v,l,c,j])=>{shape(s,x+38+c*225,530+j*140,210,125,l==='FN'?'#46263B':l==='FP'?'#443923':'#113344','roundRect');text(s,`${l}  ${v}`,x+58+c*225,570+j*140,180,70,27,C.white,true,'center');});
  text(s,`Précision ${(+r.precision*100).toFixed(1)} %\nRappel ${(+r.recall*100).toFixed(1)} %\nF1 ${(+r.f1).toFixed(4)}`,x+38,822,500,180,22,C.muted);
 });
}
// 18
{
 const s=slide('06   INTERPRÉTATION','Les résultats décrivent un benchmark, la généralisation reste à établir','Une démonstration de méthode avec des limites explicites','Source : rapport final, limites scientifiques et conclusion',['Une panne de plus ou de moins modifie le rappel de 1/51, soit environ 1,96 point. Le test a été consulté historiquement. La validation des choix actuels n’efface pas cette exposition passée.']);
 text(s,'Ce que nous avons démontré',94,390,820,90,30,C.mint,true);
 text(s,'Comparaison sur les mêmes observations\nPrétraitement ajusté sur le train\nSeuils explicites par modèle\nInférence reproductible dans l’interface',94,530,820,350,26,C.white);
 text(s,'Ce qui reste à valider',1030,390,780,90,30,C.amber,true);
 text(s,'Données industrielles réelles\nValidation externe et temporelle\nCalibration et coût des erreurs\nStabilité sur davantage de pannes',1030,530,780,350,26,C.white);
 text(s,'Jeu synthétique. Test déjà consulté. Aucune estimation de RUL ou de date de panne.',94,925,1710,60,22,C.muted);
}
// 19
{
 const s=slide('07   ARCHITECTURE LOGICIELLE','L’application transforme une observation une seule fois','Les artefacts sauvegardés et les contrats encadrent les trois inférences','Source : app_src et rapport final, chapitre 6',['Présenter les couches de validation, transformation et inférence. Le cache charge les ressources, les erreurs restent explicites. La présentation ne modifie aucun code applicatif.']);
 const a=box(s,'6 entrées brutes\nFormulaire Streamlit',94,420,425,130,C.line,24);
 const b=box(s,'Validation\nSchéma, unités, plages',710,420,460,130,C.cyan,24);connect(s,a,b);
 const c=box(s,'Préprocesseur partagé\n8 caractéristiques',1360,420,465,130,C.mint,24);connect(s,b,c);
 const modelShapes=[];const models=['Random Forest','SVM RBF','MLP V1'];models.forEach((v,i)=>{let m=box(s,v,1360,660+i*92,465,72,[C.cyan,C.amber,C.mint][i],22);modelShapes.push(m);s.shapes.connect(c,m,{kind:'elbow',fromSide:'bottom',toSide:'right',line:{style:'solid',fill:C.line,width:2}});});
 const out=box(s,'Décisions indépendantes\nScores, seuils, avertissements',710,715,460,160,C.cyan,24);
 for(const m of modelShapes)s.shapes.connect(m,out,{kind:'elbow',fromSide:'left',toSide:'right',line:{style:'solid',fill:C.line,width:2},tail:{type:'triangle'}});
 const arte=box(s,'Artefacts contrôlés\nModèles, metadata\nSHA-256',94,715,425,160,C.line,23);connect(s,arte,out);
 text(s,'artifacts.py   validation.py   inference.py   analytics.py   views.py',94,943,1700,45,20,C.muted,false,'center',MONO);
}
// 20
{
 const s=slide('07   APPLICATION STREAMLIT','Quatre pages relient l’exploration aux preuves de performance','Captures réelles 4K, cadres PowerPoint éditables, contenus non déformés','Source : captures applicatives vérifiées du 9 décembre 2026',['Présenter les quatre rôles, pas chaque détail de chaque capture. Les vues constituent des fenêtres de bureau et la page peut continuer en dessous. Les captures ne prouvent aucun déploiement industriel.']);
 const views=[['Overview','overview_4k.png'],['Prediction','prediction_filled_4k.png'],['Model Performance','performance_4k.png'],['About Project','about_4k.png']];
 for(let i=0;i<4;i++){let x=94+(i%2)*900,y=405+Math.floor(i/2)*330;text(s,views[i][0],x+535,y+100,300,90,23,C.white,true);await screen(s,views[i][1],x,y,480);}
}
// 21
{
 const s=slide('07   DÉMONSTRATION','Les trois modèles peuvent diverger sur une même observation','Chaque modèle applique son propre score et son propre seuil de validation','Source : cas du rapport final, chapitre 6, capture réelle',['Les scores affichés sont ceux de la capture réelle. Ils ne s’additionnent pas et ne sont pas comparables comme une probabilité calibrée commune. Aucun vote majoritaire n’est produit.']);
 text(s,'Type L\nAir 300,8 K\nProcédé 311,8 K\nVitesse 1 417 tr/min\nCouple 43,4 N·m\nUsure 223 min',94,400,480,440,28,C.white);
 await screen(s,'prediction_results_4k.png',720,385,1030);
 const labels=[['RF','0,0350','0,1250','Normal',C.mint],['SVM','0,3998','0,1199','Panne',C.red],['MLP V1','0,8099','0,6173','Panne',C.red]];
 labels.forEach((v,i)=>{let x=720+i*350;text(s,v[0]+'  '+v[3],x,980,330,40,20,v[4],true);});
}
// 22
{
 const s=slide('08   CONCLUSION','Une chaîne d’ingénierie complète, avec des limites mesurables','Des données synthétiques à une aide à la décision interactive','Source : rapport final, audit de tests et conclusion',['Les 31 tests sont ceux de la suite existante documentée dans l’audit, pas une nouvelle exécution pour cette présentation. Les perspectives exigent de nouvelles données et une validation indépendante.']);
 metric(s,'31','tests de la suite existante réussis\nPreuve historique documentée',94,400,650,C.mint);
 text(s,'Validation des entrées\nEmpreintes des artefacts\nGestion explicite des erreurs\nArchitecture modulaire',94,730,750,240,26,C.white);
 text(s,'Prochaine preuve :\ndes données terrain\nindépendantes',1000,410,800,250,43,C.white,true,'left',H);
 text(s,'Validation temporelle et externe\nCalibration, monitoring, intégration industrielle',1000,780,800,160,25,C.muted);
 text(s,'MachineGuard AI demonstrates an end-to-end engineering workflow connecting industrial data, machine learning, deep learning and interactive decision support.',94,935,1710,75,17,C.cyan);
}
// 23 — Discussion
{
 const s=slide('DISCUSSION','Questions et discussion','Données, architecture MLP, seuils ou mise en application','Source : synthèse du projet MachineGuard AI',['Conclusion orale : MachineGuard AI demonstrates an end-to-end engineering workflow connecting industrial data, machine learning, deep learning and interactive decision support. Inviter le jury à discuter la conception des MLP et les limites du protocole.']);
 text(s,'Quelle preuve faudrait-il\npour passer du benchmark\nà un usage industriel ?',94,465,1260,320,54,C.white,true,'left',H);
 mlp(s,[8,32,16,1],1460,460,300,220,C.mint);
}
// 24 — True original learning curves, never fabricated.
{
 const s=slide('ANNEXE A   APPRENTISSAGE','Les courbes historiques complètent la sélection des MLP','Perte et exactitude train / validation, figure originale du notebook 04','Source : figure 13 du notebook 04, rapport final, chapitre 4',['Les séries brutes ne sont pas exportées. La figure reste une image originale et ne devient pas un graphique reconstruit. Les pertes train pondérée et validation ne sont pas strictement identiques.']);
 shape(s,94,360,1160,620,'#FFFFFF','roundRect');await image(s,'results/figures/13_dl_training_curves.png',110,375,1130,590);
 text(s,'Early Stopping\npatience 10',1350,430,460,150,30,C.mint,true);text(s,'V1 : 57 époques\nPoids de l’époque 47\nrestaurés',1350,660,460,200,28,C.white);
}
// 25 — ROC + PR, existing true curves.
{
 const s=slide('ANNEXE B   COURBES DE CLASSEMENT','L’AP complète la ROC-AUC pour une classe positive rare','Scores réconciliés sur le test historique, aucun lissage artificiel','Source : rapport final, figures ROC et précision-rappel',['L’AP de référence d’un classement aléatoire se rapproche de la prévalence 51/1500 = 3,4 %. ROC-AUC peut rester élevée alors que la précision des alertes est limitée. Les trois valeurs AP restent celles du CSV.']);
 shape(s,94,370,835,550,'#FFFFFF','roundRect');await image(s,'reports/latex/figures/evaluation/roc.png',110,385,805,520);
 shape(s,985,370,840,550,'#FFFFFF','roundRect');await image(s,'reports/latex/figures/evaluation/pr.png',1000,385,810,520);
 text(s,'ROC-AUC : RF 0,978 / SVM 0,967 / V1 0,972',94,941,850,55,20,C.muted);text(s,'AP : RF 0,750 / SVM 0,621 / V1 0,669',985,941,840,55,20,C.muted);
}
// 26 — Feature importance and constraints
{
 const s=slide('ANNEXE C   INTERPRÉTATION','L’importance RF décrit les variables utilisées par les arbres','Diminution d’impureté sur l’entraînement, sans interprétation causale','Source : forêt sauvegardée et rapport final, figure 5.7',['Les variables continues et corrélées peuvent être favorisées. Ces importances ne sont pas des contributions SHAP, ni une explication locale du MLP ou du SVM.']);
 const entries=Object.entries(D.statistics.importance).sort((a,b)=>b[1]-a[1]);
 chart(s,'Importance RF (%)',entries.map(r=>r[0]),[{name:'Part d’importance',values:entries.map(r=>r[1]),color:C.cyan}],94,370,1200,550,{max:.4,format:'0.0%',horizontal:true});
 text(s,'Couple et vitesse\nconcentrent les plus\nfortes importances',1370,470,450,220,30,C.white,true);text(s,'Association\nPas de causalité\nPas de SHAP inventé',1370,780,450,160,24,C.muted);
}
// 27 — References and attribution
{
 const s=slide('ANNEXE D   SOURCES','Les résultats et les ressources restent traçables','Les notes de chaque diapositive identifient ses preuves','Source : rapport final, bibliographie, dépôt et crédits photographiques',['Les sources du rapport restent la référence principale. Les logos sont les fichiers authentiques du dépôt. La photographie utilisateur guide seulement la structure de couverture et n’est pas intégrée au deck. La capture About ne montre pas l’ancien crédit en bas de page. Attribution confirmée : Hassan Elhajjam, application.']);
 text(s,'Preuves du projet',94,390,820,60,30,C.cyan,true);
 text(s,'Rapport final MachineGuard AI\nNotebooks 01 à 04, metadata, modèles\nCaptures Streamlit authentiques 4K\nhttps://github.com/saadshr/machineguard-ai',94,495,840,290,23,C.white);
 text(s,'Références scientifiques',1040,390,780,60,30,C.mint,true);
 text(s,'UCI AI4I 2020, DOI 10.24432/C5HS5C\nBreiman (2001), Random Forests\nCortes et Vapnik (1995), SVM\nGoodfellow et al. (2016), Deep Learning\nDocumentations Keras et scikit-learn',1040,495,780,310,23,C.white);
 text(s,'Photo CNC : Mikhail Nilov / Pexels, licence Pexels. Recadrage et voile marine.\nIllustration de contexte uniquement. Aucun partenariat industriel revendiqué.',94,870,1700,100,20,C.muted);
}

// 28 — Dataset strata and non-exclusive failure flags.
{
 const s=slide('ANNEXE E   STRUCTURE DU DATASET','Les catégories et modes décrivent des populations différentes','Les modes de panne sont exclus des prédicteurs et ne sont pas mutuellement exclusifs','Source : CSV AI4I 2020, statistiques du rapport, chapitre 2',['L/M/H contient respectivement 6 000, 2 997 et 1 003 observations. La prévalence est 3,92 %, 2,77 % et 2,09 %. Les indicateurs de mode ne se somment pas en 339 pannes. Les incohérences sont conservées. TWF : usure, HDF : dissipation thermique, PWF : puissance, OSF : surcharge, RNF : aléatoire.']);
 chart(s,'Observations par Type',['L','M','H'],[{name:'Observations',values:[6000,2997,1003],color:C.cyan}],94,370,820,520,{max:7000,format:'0'});
 chart(s,'Indicateurs positifs par mode',['TWF','HDF','PWF','OSF','RNF'],[{name:'Indicateurs positifs',values:[46,115,95,98,19],color:C.amber}],1000,370,825,520,{max:140,format:'0'});
 text(s,'Prévalence de panne : L 3,92 % / M 2,77 % / H 2,09 %',94,940,1000,55,20,C.muted);
 text(s,'27 incohérences de labels documentées',1120,940,700,55,20,C.muted);
}

await fs.mkdir(path.join(ROOT,'.work/presentation'),{recursive:true});
await fs.writeFile(path.join(ROOT,'presentation/evidence/storyboard.json'),JSON.stringify(storyboard,null,2));
await fs.writeFile(path.join(ROOT,'.work/presentation/deck.proto.json'),JSON.stringify(pres.toProto()));
await (await PresentationFile.exportPptx(pres)).save(path.join(ROOT,'.work/presentation/candidate.pptx'));
console.log(`Created ${pres.slides.items.length} editable slides.`);
if(!process.env.SKIP_RENDER){
 for(let i=0;i<pres.slides.items.length;i++){
  if(process.env.RENDER_SLIDES && !process.env.RENDER_SLIDES.split(',').includes(String(i+1)))continue;
  const b=await pres.export({slide:pres.slides.items[i],format:'png',scale:1});
  await fs.writeFile(path.join(ROOT,'presentation/evidence/slide_previews',`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await b.arrayBuffer()));
  console.log(`Rendered ${i+1}`);
 }
}
