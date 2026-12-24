"""Render a cover, paired comparison and cumulative replay from measured data."""
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

data = json.loads(Path("summary.json").read_text())
bg, ink, muted, grid = "#091624", "#f4f6ef", "#adc0d1", "#24384a"
mint, coral, blue = "#53e1c0", "#ff9676", "#8ebaff"
policies = ["First","Last","Priority"]
colors = [coral,blue,mint]


def canvas(w=1600,h=900):
    global im,d
    im = Image.new("RGB",(w,h),bg)
    d = ImageDraw.Draw(im)


def label(x,y,s,size,c=ink,bold=False,anchor="lt"):
    f = ImageFont.truetype("DejaVuSans"+("-Bold" if bold else "")+".ttf",size)
    box = d.textbbox((x,y),s,font=f,anchor=anchor)
    assert box[0]>=0 and box[2]<=im.width and box[3]<=im.height, s
    d.text((x,y),s,font=f,fill=c,anchor=anchor)


def cover():
    canvas()
    for x in range(0,1600,50):
        d.line((x,490,x,800),grid)
    for y in range(500,801,50):
        d.line((0,y,1600,y),grid)
    for j in range(6):
        points=[]
        for x in range(1600):
            amp = sum(math.exp(-((x-a-12*j)/w)**2)*h for a,w,h in
                      [(345,60,48),(770,50,92),(1200,105,144)])
            points.append((x,610+j*24+(amp+3)*math.sin(x*.105+j*.3)*math.cos(x*.037)))
        d.line(points, [mint,blue,"#40739b","#345673","#44617a",coral][j],3)
    label(88,78,"[EMPIRICAL BENCHMARK]",29,mint,True)
    label(80,185,"The SSH Failures",112,ink,True)
    label(80,326,"Hidden in One Second",112,ink,True)
    label(85,832,"Loghub Linux 2K    /    30,000 simulated SSH events",31,muted)
    im.save("cover_article.png")


def chart():
    canvas(1600,990)
    label(70,56,"When timestamps tie, which message survives?",53,ink,True)
    label(72,151,"Group recall (%)    /    Each pair uses the same events and labels.",30,muted)
    for j,(order,c) in enumerate([("Recorded",mint),("Reverse ties",coral)]):
        x=865+j*295
        d.rectangle((x,214,x+32,235),c)
        label(x+46,213,order,25)
    for col,(name,title) in enumerate([("Linux","Linux  •  Failure evidence"),("Simulation","Simulation  •  Attack scenarios")]):
        x=72+col*766
        label(x,285,title,32,ink,True)
        left=x+151
        for tick in range(0,101,25):
            xx=left+tick*4.48
            d.line((xx,390,xx,818),grid,2)
            label(xx,352,str(tick),22,muted,anchor="mt")
        for i,p in enumerate(policies):
            y=418+146*i
            label(x,y+20,p,27,ink,True)
            for j,c in enumerate([mint,coral]):
                row=next(r for r in data["results"] if r["dataset"]==name and r["policy"]==p
                         and r["order"]==["Recorded","Reverse ties"][j])
                pct=row["recall"]*100
                end=left+4.48*pct
                yy=y+42*j
                d.rectangle((left,yy,end,yy+27),c)
                label(end+10,yy+4,f"{pct:.1f}",22,c,True)
        n=data["datasets"][name]["positives"]
        label(x,874,f"{n} positive groups",26,muted)
    label(72,931,"Reverse ties flips input order only within each second. The two panels use different definitions of a positive.",23,muted)
    im.save("benchmark_chart.png")


def animation():
    frames=[]
    for step in range(51):
        canvas(1060,644)
        label(46,39,"How many positives survive triage?",40,ink,True)
        label(48,106,"Recorded order    /    Cumulative hits among positive groups reviewed",24,muted)
        for i,(name,title) in enumerate([("Linux","Linux failure groups"),("Simulation","Simulated attacks")]):
            curve=data["cumulative_hits"][name]
            n=len(curve)-1
            k=round(step*n/50)
            y=183+213*i
            label(48,y,title,26,ink,True)
            label(1008,y,f"{k} of {n} reviewed",23,muted,anchor="rt")
            for j,p in enumerate(policies):
                v=curve[k][p]
                yy=y+52+j*42
                label(48,yy,p,22,colors[j])
                d.rectangle((180,yy,900,yy+19),grid)
                if v:
                    d.rectangle((180,yy,180+720*v/n,yy+19),colors[j])
                label(1008,yy,str(v),22,ink,True,"rt")
        label(48,605,"Each track spans all positive groups in its dataset. Playback speed is illustrative.",20,muted)
        frames.append(im)
    frames[0].save("detection_anim.gif",save_all=True,append_images=frames[1:],
                   duration=[130]*50+[2400],loop=0)


if __name__ == "__main__":
    cover()
    chart()
    animation()
