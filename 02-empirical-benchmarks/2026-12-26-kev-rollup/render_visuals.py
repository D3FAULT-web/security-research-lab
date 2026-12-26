"""Render measured KEV errors and the complete boundary sweep."""
import csv
import json
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ink, muted, aqua, gold, line = "#f3f6fa","#a9c1d1","#54e4ca","#ffc069","#274054"
rows = json.load(open("summary.json"))["results"]
base = [r for r in rows if r["dataset"]=="KEV" and r["days"]==30]
sweep = list(csv.DictReader(open("offsets.csv")))
first = [int(r["fn"]) for r in sweep if r["policy"]=="First"]


@lru_cache(None)
def face(size, bold):
    return ImageFont.truetype("DejaVuSans"+("-Bold" if bold else "")+".ttf",size)


def canvas(w,h):
    im = Image.new("RGB",(w,h),"#081722")
    d = ImageDraw.Draw(im)
    def label(x,y,s,size,color=ink,bold=False):
        font = face(size,bold)
        assert x+d.textlength(str(s),font=font) < w, s
        d.text((x,y),str(s),fill=color,font=font)
    return im,d,label


im,d,t = canvas(1600,900)
t(91,77,"[EMPIRICAL BENCHMARK]",30,aqua,True)
t(85,181,"What One Ticket Hides",110,ink,True)
t(92,354,"Ransomware evidence across 30 different window boundaries",40,muted)
for i,v in enumerate(first):
    x = 100+i*48
    d.line((x,490,x,774),line,2)
    y = 770-v*4
    d.line((x,770,x,y),aqua,6)
    d.ellipse((x-7,y-7,x+7,y+7),fill=gold)
t(91,810,"CISA KEV    /    1,867 findings                                    Synthetic endpoint logs    /    30,000 events",27,ink)
im.save("cover_article.png")

im,d,t = canvas(1500,870)
t(64,48,"What happens to the original flags?",56,ink,True)
t(68,139,"CISA KEV    /    30-day batches    /    366 Known and 1,501 Unknown records",29,muted)
for x,s,c in [(68,"Policy",muted),(300,"Known lost",gold),(720,"Unknown promoted",aqua),(1270,"Tickets",ink)]:
    t(x,234,s,28,c,True)
for j,r in enumerate(base):
    y = 325+105*j
    t(68,y-7,r["policy"],34,ink,True)
    for x,k,c in [(300,"fn",gold),(720,"fp",aqua)]:
        d.rectangle((x,y,x+320,y+29),line)
        if r[k]:
            d.rectangle((x,y,x+2*r[k],y+29),c)
        t(x+335,y-6,r[k],30,c,True)
    t(1270,y-6,f"{r['tickets']:,}",32)
d.line((68,752,1430,752),line,2)
t(68,780,"Both scales run from 0 to 160 records. Split adds one ticket per mixed group.",29,muted)
im.save("benchmark_chart.png")

frames = []
for i,v in enumerate(first):
    im,d,t = canvas(1000,540)
    t(48,32,"Same findings, different start day",42,ink,True)
    t(50,103,"KEV   /   30-day batches   /   First policy",24,muted)
    t(50,167,f"Offset  +{i:02} days",30,aqua,True)
    t(492,167,f"{v} of 366 Known flags lost",28,gold,True)
    for k in (0,20,40,60):
        y=437-3*k
        d.line((95,y,945,y),line,2)
        t(44,y-14,k,20,muted)
    for j,f in enumerate(first):
        x=105+29*j
        d.rectangle((x,437-3*f,x+16,437),gold if i==j else aqua if j<i else line)
    t(96,465,"0",20)
    t(385,465,"Window offset (days)",21,muted)
    t(925,465,"29",20)
    frames.append(im)
frames[0].save("detection_anim.gif",save_all=True,append_images=frames[1:],loop=0,
               duration=[1200]+[300]*28+[1600])
