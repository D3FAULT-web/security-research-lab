from PIL import Image,ImageDraw,ImageFont
import json
from pathlib import Path
s=json.loads(Path('summary.json').read_text())
im=Image.new('RGB',(1440,760),'#f6f6f0')
d=ImageDraw.Draw(im)
ink='#142d3e'
green='#007361'
def label(x,y,t,n=24,c=ink,b=False):
    f=ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
    assert d.textbbox((x,y),t,font=f)[2]<1440
    d.text((x,y),t,font=f,fill=c)
label(58,42,'How much survives one missing member?',48,ink,True)
label(60,119,'312 time-zone files   /   5% loss limit   /   warm in-memory restore',28)
for x,t in [(60,'Files per group'),(315,'Stored bytes'),(715,'Worst loss'),(974,'Time saved vs. single files (ms)')]:
    label(x,216,t,22,ink,True)
for j in range(5):
    x=980+95*j
    d.line((x,271,x,598),'#ccd6d3',2)
    label(x-7,603,str(j),20)
for i,(k,a) in enumerate(s['arms'].items()):
    y=300+86*i
    c=green if a['worst']<=s['files']*.05 else '#98512e'
    label(62,y-17,k if k!='0' else 'All',26,c,True)
    d.rectangle((315,y-12,315+a['stored']/820,y+12),c)
    label(581,y-15,format(a['stored'],','),22)
    label(717,y-15,'%d  (%.2f%%)'%(a['worst'],100*a['worst']/s['files']),22,c)
    hi,m,lo=[980-v*95/1e6 for v in a['delta_ns']]
    d.line((lo,y,hi,y),c,5)
    d.ellipse((m-9,y-9,m+9,y+9),fill=c)
label(60,660,'Green meets the limit. Bars include 40 index bytes per member. Loss counts files.',23)
label(60,700,'Dots show median paired savings. Lines show 95% bootstrap intervals across 40 process blocks.',23)
im.save('Restore-Granularity.png')
