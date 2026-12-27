"""Render measured outcomes and an illustrative waveform cover."""
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

navy, white, muted, aqua, gold = '#071828','#F1F6FC','#A0B9CE','#52E5CD','#FFC16A'
summary = json.loads(Path('summary.json').read_text())
rows = summary['results']


def canvas(w,h):
    global im,d
    im = Image.new('RGB',(w,h),navy)
    d = ImageDraw.Draw(im)


def label(x,y,s,size,color=white,bold=False):
    font = ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)
    assert d.textbbox((x,y),s,font=font)[2] < im.width
    d.text((x,y),s,font=font,fill=color)


canvas(1600,900)
for i in range(0,1600,50):
    d.line((i,480,i,770),'#112E43')
for y in range(480,771,29):
    d.line((0,y,1600,y),'#112E43')
def wave(x):
    return math.sin(x/54)*92*math.cos(x/205)+25*math.sin(x/13)
for c,fn in [(aqua,wave),(gold,lambda x:40*round(wave(x//22*22)/40))]:
    d.line([(x,625+fn(x)) for x in range(1600)],fill=c,width=5)
label(92,80,'[EMPIRICAL BENCHMARK]',30,aqua,True)
label(86,174,'When Rounding Hides',105,white,True)
label(86,295,'Spam',105,gold,True)
label(92,800,'UCI Spambase    /    4,601 emails    +    30,000 synthetic gateway events',32,muted)
im.save('cover_article.png')

canvas(1400,870)
label(65,42,'What changed after export?',54,white,True)
label(68,130,'UCI Spambase holdout   /   455 spam and 783 legitimate messages',26,muted)
for j,(key,title,c) in enumerate([('recall','Recall',aqua),('precision','Precision',gold),('fpr','False positive rate',white)]):
    x = 295+355*j
    label(x,221,title,26,c,True)
    for i,r in enumerate(rows[:4]):
        y = 302+108*i
        if not j:
            label(66,y,r['mode'],31,white,True)
        d.rectangle((x,y+47,x+298,y+59),'#1D394D')
        d.rectangle((x,y+47,x+round(298*r[key]),y+59),c)
        label(x,y,f"{r[key]:.2%}",28,c)
label(68,767,'All bars run from 0 to 100%. Lower is better only for false positive rate.',25,muted)
im.save('benchmark_chart.png')

frames = []
for t in range(1,4):
    block = summary['synthetic_flags_by_tier'][str(t)]
    for step in range(10):
        canvas(920,520)
        label(44,30,'Spam detected in synthetic replay',36,white,True)
        label(45,99,f"Tier {t}    /    {block['count']} spam events    /    Frequency scale {['','1.00','0.65','0.35'][t]}×",22,muted)
        for i,m in enumerate(['Native','Rounded','Refit','Bitmap']):
            y = 174+67*i
            c = gold if i==1 else aqua
            label(46,y,m,23,white,True)
            d.rectangle((210,y+5,695,y+24),'#264458')
            rate = block[m]/block['count']
            d.rectangle((210,y+5,210+round(rate*485),y+24),c)
            label(722,y,f"{block[m]}  ({rate:.1%})",21,c)
        label(45,459,'0–100% recall    /    Each tier contains a separate sample.',20,muted)
        d.rectangle((0,514,round(919*((t-1)*10+step+1)/30),519),aqua)
        frames.append(im)
frames[0].save('detection_anim.gif',save_all=True,append_images=frames[1:],duration=280,loop=0)
