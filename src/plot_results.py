"""Plot only small Spark aggregation tables; no raw dataset is loaded."""
import csv,json,math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT=Path('/workspace/artifacts') if Path('/workspace/artifacts').exists() else Path('artifacts')
FIG=ROOT/'figures';FIG.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','figure.dpi':160,'savefig.bbox':'tight'})
BLUE='#295d83';GOLD='#b47a24';GRAY='#65717b'
def read(p):return list(csv.DictReader((ROOT/p).open()))
def save(name):plt.savefig(FIG/(name+'.png'),dpi=190,bbox_inches='tight');plt.close()
def diagram(name,boxes,edges,size=(10,4)):
 fig,ax=plt.subplots(figsize=size);ax.set_xlim(0,10);ax.set_ylim(0,5);ax.axis('off')
 for x,y,w,h,text in boxes:
  ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08',facecolor='#f0f3f5',edgecolor=BLUE,linewidth=1.2));ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=10)
 for a,b in edges:ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':GRAY,'lw':1.2})
 save(name)
diagram('arquitectura',[(.2,3.5,2,1,'UCI original\nCSV y diccionario'),(3.1,3.5,2.3,1,'HDFS raw\nNameNode + DataNode'),(6.5,3.5,3,1,'Spark master + worker\nDriver PySpark'),(6.5,1,3,1,'Parquet curated\nETL y EDA'),(3.1,1,2.3,1,'MLlib\nCV y test'),(.2,1,2,1,'Métricas y figuras\nInforme Word')],[((2.2,4),(3.1,4)),((5.4,4),(6.5,4)),((8,3.5),(8,2)),((6.5,1.5),(5.4,1.5)),((3.1,1.5),(2.2,1.5))],(10,4.8))
diagram('conceptual',[(3.5,2.1,3,1,'Registro de contacto\nUnidad observacional'),(.3,3.6,2.4,1,'Perfil del cliente\nEdad y categorías'),(7.3,3.6,2.4,1,'Contacto planificado\nCanal, mes y día'),(.3,.3,2.4,1,'Historia previa\npdays y poutcome'),(7.3,.3,2.4,1,'Contexto económico\nCinco indicadores'),(3.5,.1,3,1,'Respuesta observada\ny = yes o no')],[((2.7,4),(3.5,2.8)),((7.3,4),(6.5,2.8)),((2.7,.8),(3.5,2.3)),((7.3,.8),(6.5,2.3)),((5,2.1),(5,1.1))],(10,5))
r=read('tables/class_balance.csv');fig,ax=plt.subplots(figsize=(7,3.2));bars=ax.bar([x['y'] for x in r],[int(x['count']) for x in r],color=[GRAY,BLUE]);ax.set_ylabel('Registros');ax.set_title('Respuesta observada en los 41 188 contactos');n=sum(int(x['count']) for x in r)
for b,x in zip(bars,r):ax.text(b.get_x()+b.get_width()/2,b.get_height()+600,f"{int(x['count']):,}\n{int(x['count'])/n:.2%}",ha='center')
ax.set_ylim(0,n);save('balance')
r=sorted(read('tables/unknown.csv'),key=lambda x:float(x['percent']),reverse=True);r=[x for x in r if int(x['count'])>0];fig,ax=plt.subplots(figsize=(8,3.2));ax.barh([x['column'] for x in r][::-1],[float(x['percent']) for x in r][::-1],color=BLUE);ax.set_xlabel('Porcentaje de registros con unknown');ax.set_xlim(0,28);ax.set_title('Información categórica desconocida');save('unknown')
h=read('tables/histograms.csv');fig,axs=plt.subplots(2,2,figsize=(9,5.4))
for ax,c in zip(axs.flat,['age','campaign','duration','previous']):
 for y,color in [('no',GRAY),('yes',BLUE)]:
  r=[x for x in h if x['column']==c and x['y']==y];ax.bar([float(x['left']) for x in r],[int(x['count']) for x in r],width=[float(x['right'])-float(x['left']) for x in r],alpha=.6,label=y,align='edge',color=color)
 ax.set_title(c);ax.set_ylabel('Registros');ax.legend(frameon=False)
plt.tight_layout();save('distribuciones')
r=read('tables/box_quantiles.csv');fig,axs=plt.subplots(1,2,figsize=(8.5,3.7))
for ax,c in zip(axs,['age','duration']):
 data=[{'label':x['y'],'q1':float(x['q25']),'med':float(x['median']),'q3':float(x['q75']),'whislo':float(x['min']),'whishi':float(x['max']),'fliers':[]} for x in r if x['column']==c]
 ax.bxp(data,showfliers=False);ax.set_title(c);ax.set_xlabel('Respuesta');ax.set_ylabel('Años' if c=='age' else 'Segundos')
plt.tight_layout();save('cajas_clase')
r=read('tables/category_rates.csv')
for col in ['job','poutcome','month']:
 subset=sorted([x for x in r if x['column']==col],key=lambda x:float(x['rate']));fig,ax=plt.subplots(figsize=(8,4 if col=='job' else 3.4));ax.barh([x['category']+'  n='+x['n'] for x in subset],[float(x['rate'])*100 for x in subset],color=BLUE);ax.set_xlabel('Suscripción observada (%)');ax.set_title('Respuesta según '+col);ax.set_xlim(0,max(float(x['rate'])*100 for x in subset)*1.18);save('tasas_'+col)
r=read('tables/correlations.csv');cols=list(r[0])[1:];m=np.array([[float(x[c]) for c in cols] for x in r]);labels=['Edad','Duración','Contactos','pdays','Previos','Empleo var.','Precios','Confianza','Euribor','Empleados'];fig,ax=plt.subplots(figsize=(9,6.5));im=ax.imshow(m,vmin=-1,vmax=1,cmap='BrBG');ax.set_xticks(range(len(cols)),labels,rotation=45,ha='right');ax.set_yticks(range(len(cols)),labels)
for i in range(len(cols)):
 for j in range(len(cols)):ax.text(j,i,f'{m[i,j]:.2f}',ha='center',va='center',fontsize=8,color='white' if abs(m[i,j])>.65 else 'black')
fig.colorbar(im,ax=ax,shrink=.8,label='Correlación de Pearson');save('correlacion')
if not (ROOT/'metrics/test_metrics.csv').exists():raise SystemExit('EDA figures created; training results pending')
r=read('metrics/cv_results.csv');fig,ax=plt.subplots(figsize=(7.5,3.5));ax.bar([x['candidate'] for x in r],[float(x['pr_auc_mean']) for x in r],yerr=[float(x['pr_auc_sd']) for x in r],color=[BLUE,BLUE,GOLD,GOLD],capsize=4);ax.set_ylim(0,1);ax.set_ylabel('PR-AUC promedio de validación');ax.set_title('Búsqueda de hiperparámetros con tres folds');save('validacion_cv')
r=read('metrics/threshold_validation.csv');fig,ax=plt.subplots(figsize=(7.5,3.5))
for kind,color in [('LR',BLUE),('RF',GOLD)]:
 a=[x for x in r if x['model']==kind];ax.plot([float(x['threshold']) for x in a],[float(x['f1']) for x in a],marker='o',label=kind,color=color)
ax.set_xlabel('Umbral');ax.set_ylabel('F1 positivo fuera de fold');ax.set_ylim(0,.7);ax.legend();save('umbrales')
r=read('metrics/test_curves.csv');fig,axs=plt.subplots(1,2,figsize=(10,4))
for kind,color in [('LR',BLUE),('RF',GOLD)]:
 a=[x for x in r if x['model']==kind];axs[0].plot([float(x['fpr']) for x in a],[float(x['recall']) for x in a],label=kind,color=color);axs[1].step([float(x['recall']) for x in a],[float(x['precision']) for x in a],where='post',label=kind,color=color)
run=json.loads((ROOT/'metrics/training_run.json').read_text());axs[0].plot([0,1],[0,1],'--',color=GRAY);axs[1].axhline(run['test_positive']/run['n_test'],linestyle='--',color=GRAY,label='Prevalencia')
for ax in axs:ax.set_xlim(0,1);ax.set_ylim(0,1.03);ax.legend(frameon=False)
axs[0].set(xlabel='Tasa de falsos positivos',ylabel='Recall positivo',title='Curva ROC de test');axs[1].set(xlabel='Recall positivo',ylabel='Precision positiva',title='Curva PR de test');plt.tight_layout();save('curvas_test')
r=[x for x in read('metrics/test_metrics.csv') if x['operating_point']=='validation_f1'];fig,axs=plt.subplots(1,2,figsize=(8.5,3.7))
for ax,x in zip(axs,r):
 m=np.array([[int(x['TN']),int(x['FP'])],[int(x['FN']),int(x['TP'])]]);ax.imshow(m,cmap='Blues');ax.set_xticks([0,1],['no','yes']);ax.set_yticks([0,1],['no','yes']);ax.set_xlabel('Predicción');ax.set_ylabel('Real');ax.set_title(x['model']+'  umbral '+x['threshold'])
 for i in range(2):
  for j in range(2):ax.text(j,i,str(m[i,j]),ha='center',va='center',color='white' if m[i,j]>m.max()/2 else 'black',fontsize=14)
plt.tight_layout();save('confusion')
r=read('metrics/interpretation.csv');fig,axs=plt.subplots(1,2,figsize=(11,5.2))
for ax,kind in zip(axs,['LR','RF']):
 a=sorted([x for x in r if x['model']==kind],key=lambda x:abs(float(x['value'])),reverse=True)[:10][::-1];ax.barh([x['feature'].replace('_oh_',' ') for x in a],[float(x['value']) for x in a],color=BLUE if kind=='LR' else GOLD);ax.set_title('Coeficientes con signo' if kind=='LR' else 'Importancia RF');ax.axvline(0,color=GRAY,lw=.7)
plt.tight_layout();save('interpretacion')
print('FIGURES_OK',len(list(FIG.glob('*.png'))))
