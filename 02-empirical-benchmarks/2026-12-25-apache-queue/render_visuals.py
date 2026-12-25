"""Render the measured queue trace and policy scores."""
import json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
navy,white,mint,red,blue,grid='#091624','#F4F6EF','#53E1C0','#FF9676','#8EBAFF','#24384A'
data=json.loads(Path('summary.json').read_text())
trace=json.loads(Path('capacity.json').read_text())['trace']
@lru_cache(None)
def font(size,bold):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def label(x,y,s,size,c=white,b=True,a='lt'):
    box=d.textbbox((x,y),s,font=font(size,b),anchor=a)
    if min(box[:2])<0 or box[2]>im.width or box[3]>im.height:
        raise ValueError(s)
    d.text((x,y),s,font=font(size,b),fill=c,anchor=a)
def canvas(w,h):
    global im,d
    im=Image.new('RGB',(w,h),navy)
    d=ImageDraw.Draw(im)
canvas(1600,900)
for x in range(0,1600,50):
    d.line((x,475,x,900),grid)
for y in range(475,900,50):
    d.line((0,y,1600,y),grid)
label(90,82,'[EMPIRICAL BENCHMARK]',30,mint)
label(88,176,'Five Slots for',102)
label(88,298,'Thirteen Denials',102,red)
label(94,433,'Loghub Apache   /   30,000 simulated web errors',34,blue,False)
for j in range(16):
    pts=[]
    for x in range(1600):
        amp=18+165*math.exp(-((x-1110-6*j)/170)**2)+42*math.exp(-((x-340)/110)**2)
        pts.append((x,630+j*7+amp*math.sin(x*.048-j*.18)))
    d.line(pts,mint if j<12 else red,3)
im.save('cover_article.png')
canvas(1600,900)
label(72,62,'Which events reach review?',60)
label(74,152,'Recall at five slots per 50 errors    /    Original order    /    Independent batches',30,blue,False)
for i,(name,desc) in enumerate([('Apache','directory denials'),('Simulation','scenario events')]):
    x=75+i*755
    rows=[r for r in data['results'] if r['dataset']==name]
    n=rows[0]['tp']+rows[0]['fn']
    label(x,245,name,38)
    label(x,305,f'{n:,} {desc}',25,blue,False)
    for j,r in enumerate(rows):
        y=385+102*j
        label(x,y,r['policy'],27)
        label(x+680,y,f"{r['tp']}  /  {n}     {r['recall']:.2%}",25,mint,True,'rt')
        d.rectangle((x,y+45,x+680,y+63),grid)
        d.rectangle((x,y+45,x+round(680*r['recall']),y+63),mint)
label(75,826,'All bars span 0–100%. Apache records evidence of denied access. Only the simulation labels attacks.',26,white,False)
im.save('benchmark_chart.png')
frames=[]
for step in range(len(trace)*4+1):
    canvas(1000,560)
    label(48,42,'When the queue carries over',42)
    label(50,111,'Apache   /   Denials per batch of errors',24,blue,False)
    count=step//4
    for i,r in enumerate(trace):
        x=85+75*i
        f=max(0,min(1,step/4-i))
        for j in range(r['arrivals']):
            if f*r['arrivals']>j:
                y=367-j*15
                d.rectangle((x,y,x+39,y+11),mint if j<5 else red)
        label(x+20,392,str(i+1),18,white if i<count else blue,False,'mt')
    d.line((55,305,952,305),blue,2)
    label(30,295,'5',18,blue)
    label(50,438,'Within cap',19,mint)
    label(245,438,'Above cap',19,red)
    label(950,438,f'Completed batches   {count} / {len(trace)}',19,blue,True,'rt')
    for i,(field,title) in enumerate([('local','Local'),('carried_service','With carryover'),('pending','Pending')]):
        v=sum(r[field] for r in trace[:count]) if i<2 else trace[count-1][field] if count else 0
        label(50+315*i,492,f'{title}   {v}',26)
    frames.append(im)
frames[0].save('detection_anim.gif',save_all=True,append_images=frames[1:],duration=[160]*(len(frames)-1)+[2600],loop=0)
