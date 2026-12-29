from PIL import Image, ImageDraw, ImageFont
import json
s=json.load(open('evidence/summary.json'))
im=Image.new('RGB',(1600,940),'#f6f5f0')
d=ImageDraw.Draw(im)
navy='#102c41'
red='#b03d28'
green='#006c64'
def label(x,y,t,size=30,color=navy,bold=False):
    font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
    assert d.textbbox((x,y),t,font=font)[2]<1595,t
    d.text((x,y),t,font=font,fill=color)
label(76,52,'SQLite snapshots after a retention purge',57,bold=True)
label(78,137,'435 public TZif objects   /   32 paired layouts per purge   /   SQLite 3.55.0',31)
label(78,236,'Deleted IDs still present',36,bold=True)
label(864,236,'Purge and snapshot time (ms)',35,bold=True)
for j,p in enumerate((10,80)):
    a=s['tz-'+str(p)]
    y=316+j*245
    label(78,y,f"{p}% target   ·   {a['on']['probes']//32} deletions per layout",28,green,True)
    for i,(m,title) in enumerate([('off','Backup · OFF'),('on','Backup · ON at purge'),('rebuild','VACUUM INTO')]):
        z=a[m]
        yy=y+60+i*53
        label(78,yy,title,28)
        label(475,yy,f"{z['hits']:,} / {z['probes']:,}",28,red if z['hits'] else green,True)
        mid,lo,hi=z['ms']
        scale=430/max(s['tz-'+str(q)][k]['ms'][2] for q in (10,80) for k in ('off','on','rebuild'))
        x=870
        d.line((x,yy+15,x+430,yy+15),'#d5dbdc',2)
        d.line((x+scale*lo,yy+15,x+scale*hi,yy+15),navy,5)
        xx=x+scale*mid
        d.ellipse((xx-9,yy+6,xx+9,yy+24),fill=green)
        label(1325,yy,f'{mid:.1f} ms',27,bold=True)
d.line((78,807,1515,807),navy,2)
label(78,831,'Counts pool probes across layouts. Dots show means with 95% block bootstrap intervals.',27)
label(78,875,'All source files were populated with secure_delete OFF. Zero hits covers whole IDs only.',27)
im.save('benchmark_chart.png')
