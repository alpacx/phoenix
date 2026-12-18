"""Diagnostic illustration. Left view is a selection of objects, not a photoplot."""
from pathlib import Path
import math,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.lines import Line2D
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
pins=read(root/'pin.json')
pads=read(root.parent/'phase4d-89/cam/padre/piazzole.json')
def xy(tag):return [n/1e6 for n in pads['U8001.'+tag]['xy_nm']]
teal='#087568';red='#b54a27';navy='#112d49';grey='#52697a';ice='#e4edf3'
fig,(left,right)=plt.subplots(1,2,figsize=(12,6.6))
fig.subplots_adjust(left=.04,right=.96,bottom=.22,top=.75,wspace=.10)
fig.patch.set_facecolor('#f7fafb')
fig.text(.05,.926,'Phoenix   /   Due limiti locali a confronto',fontsize=20,weight='bold',color=navy)
fig.text(.05,.869,'Studio 5A    •    90 × 40 mm    /    Quote in µm    /    Sono mostrati solo gli oggetti coinvolti',fontsize=11,color=grey)
for ax in (left,right):
 ax.axis('off');ax.set_aspect('equal')
def capsule(ax,a,b,r,c,**kw):
 x,y=a;u,v=b;d=math.dist(a,b);dx=(y-v)*r/d;dy=(u-x)*r/d
 ax.fill([x+dx,u+dx,u-dx,x-dx],[y+dy,v+dy,v-dy,y-dy],color=c,lw=0,**kw)
 for pos in (a,b):ax.add_patch(Circle(pos,r,facecolor=c,lw=0,**kw))
def label(ax,x,y,t,col=navy,s=10):
 ax.text(x,y,t,color=col,ha='center',va='center',weight='bold',fontsize=s)
def measure(ax,a,b,s,dy):
 ax.annotate('',a,b,arrowprops=dict(arrowstyle='<->',color=red,shrinkA=0,shrinkB=0))
 label(ax,(a[0]+b[0])/2,(a[1]+b[1])/2+dy,s,red,9)
left.set_xlim(35.93,37.57);left.set_ylim(6.91,5.51)
for t in ('P4','P5','P6','N4','N5','N6','M4','M5','M6'):
 x,y=xy(t)
 assert pads['U8001.'+t]['diameter_nm']==250000
 left.add_patch(Circle((x,y),.125,facecolor=ice))
 label(left,x,y,t)
p=xy('N5')
old=(36.25336,6.317497);new=(36.243,6.376)
capsule(left,(36.250612,6.640232),new,.175,'#c7deea',zorder=2)
left.add_patch(Circle(old,.175,fill=False,color=red,linestyle='--',linewidth=1,zorder=3))
left.add_patch(Circle(p,.15,color=teal,zorder=3))
left.add_patch(Circle(p,.125,fill=False,color='white',lw=1,linestyle=':',zorder=4))
left.add_patch(Circle(p,.05,color='white',zorder=4))
label(left,p[0],p[1]-.205,'N5 · GND',teal)
def along(start,end,r):return tuple(x+(u-x)*r/math.dist(start,end) for x,u in zip(start,end))
measure(left,along(new,p,.175),along(p,new,.15),'214',.09)
right.set_xlim(-.86,.86);right.set_ylim(.86,-.61)
for i,x in [(28,-.175),(29,.175)]:
 capsule(right,(x,-.59),(x,0),.075,navy)
 label(right,x,-.32,str(i),'white')
 capsule(right,(x,.15),(x,.59),.100,'#eebba9')
 right.add_patch(Circle((x,.15),.012,color=red))
measure(right,(-.075,.33),(.075,.33),'150',.098)
label(right,0,.79,'Esempio centrato · U4.28 e U4.29',grey,9)
for x,t,u,v,c in [(.05,'01   eMMC  /  Microvia su N5','Distanza dalla pista da 350 µm, prima 191 e dopo 214.','Il tratteggio rosso indica la vecchia estremità.',teal),(.53,'02   PMIC  /  Due uscite tonde','Nell’esempio restano 150 µm tra piste, ne servono 200.',f'Anche sfalsando i centri si arriva al massimo a {pins["max_separation"]:.1f} su 400.'.replace('.',',',1),red)]:
 fig.text(x,.78,t,color=c,weight='bold',fontsize=14)
 fig.text(x,.141,u,color=navy,fontsize=10.4)
 fig.text(x,.093,v,color=grey,fontsize=10.4)
fig.savefig(root/'confronto.png',dpi=180)
