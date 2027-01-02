from PIL import Image, ImageDraw, ImageFont
import json
from pathlib import Path
d=json.loads(Path('raw/summary.json').read_text())
im=Image.new('RGB',(1500,850),'#f7f9fc')
g=ImageDraw.Draw(im)
ink='#132b43'
blue='#195ed1'
teal='#086957'
gray='#465e72'
def label(x,y,s,z=24,c=ink,b=False,anchor='lm'):
    font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',z)
    g.text((x,y),s,font=font,fill=c,anchor=anchor)
label(60,72,'Which SQLite restore checks earn their time?',48,ink,True)
label(60,138,'143,041 named Unicode records    /    32 randomized blocks    /    Warm filesystem cache',27,gray)
label(60,227,'VALIDATION TIME',23,blue,True)
label(925,227,'SYNTHETIC FAULTS FLAGGED',23,teal,True)
for x,t in zip([990,1170,1360],['Orphan','Sort order','Value edit']):
    label(x,282,t,23,gray,True,'mm')
for i in range(0,151,30):
    x=315+i*3.4
    g.line((x,308,x,659),'#cfdae4',2)
    label(x,283,str(i),20,gray,False,'mm')
for j,(a,t) in enumerate(zip(d['arms'],['Quick','Quick + FK','Integrity','Integrity + FK'])):
    y=345+j*92
    r=d['arms'][a]
    label(60,y,t,26,ink,True)
    m,l,h=[315+k*3.4 for k in r['ms']]
    g.line((315,y,m,y),'#bbd4fa',22)
    g.line((l,y,h,y),ink,4)
    for x in [l,h]:g.line((x,y-10,x,y+10),ink,3)
    g.ellipse((m-7,y-7,m+7,y+7),blue)
    label(h+14,y,f"{r['ms'][0]:.1f}",22,blue,True)
    for x,key in zip([990,1170,1360],['orphan','order','semantic']):
        v=r['alerts'][key]
        g.rounded_rectangle((x-76,y-29,x+76,y+29),10,teal if v else '#e5ebf1')
        label(x,y,f'{v} / 24',23,'white' if v else gray,True,'mm')
g.line((60,690,1440,690),'#cbd6df',2)
label(60,739,'Left   Median milliseconds and 95% bootstrap intervals. FK adds foreign_key_check.',24,gray)
label(60,791,'Right   Separate single-fault tests. All four checks accepted every clean control and every value edit.',23,ink)
im.save('benchmark_chart.png',optimize=True)
