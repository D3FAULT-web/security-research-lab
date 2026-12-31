"""Optional figure. Pillow 13.0.0 and DejaVu Sans."""
import math,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1500,932),'#f8fafc')
d=ImageDraw.Draw(im)
ink='#102945'
def label(x,y,t,size=24,bold=False,c=ink,anchor='lm'):
    font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
    d.text((x,y),t,font=font,fill=c,anchor=anchor)
def pos(v):
    return 330+math.log10(v/4)*280
data=json.loads(Path('raw/summary.json').read_text())['primary']
label(60,65,'How long did the audit receipt take?',49,True)
label(60,128,'Median trial p95 in milliseconds   /   95% bootstrap intervals   /   24 paired blocks per rate',27)
for v in [5,10,20,40,100,200,500,1000]:
    x=pos(v)
    d.line((x,210,x,757),'#ba4823' if v==5 else '#ced8e2',3 if v==5 else 2)
    label(x,188,str(v),21,True,'#ba4823' if v==5 else ink,'mm')
label(1040,188,'ms  [95% CI]',22,True)
label(1430,188,'Syncs / 1k',22,True,ink,'rm')
for j,rate in enumerate(('500','16000')):
    y=244+280*j
    label(60,y,f'{int(rate):,} events/s',27,True)
    for i,(m,n) in enumerate([('single','Each record'),('deadline','2 ms deadline'),('full','Full batch of 16')]):
        a=data[rate][m]
        mid,lo,hi=a['p95_ms']
        z=y+60+i*65
        col=['#596678','#00776e','#215bc3'][i]
        label(60,z,n,25,True,col)
        d.line((pos(lo),z,pos(hi),z),col,6)
        d.ellipse((pos(mid)-9,z-9,pos(mid)+9,z+9),fill=col)
        label(1040,z,f'{mid:.1f}  [{lo:.1f}, {hi:.1f}]',22)
        label(1430,z,f"{a['calls_per_k']:g}",25,True,ink,'rm')
label(60,812,'The orange line marks the 5 ms budget. The horizontal scale is logarithmic.',25,True,'#ba4823')
label(60,868,'At 16,000 events/s both batching rules form groups of 16. Their timing gap reflects run variation.',24)
im.save('benchmark_chart.png')
