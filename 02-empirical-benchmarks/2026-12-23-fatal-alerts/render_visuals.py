"""Render the editorial cover, measured comparison and chronological replay."""
import csv, json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from matplotlib import get_data_path

BG="#071323"
WHITE="#edf4fa"
GRAY="#a9bdd4"
CYAN="#50e4d1"
GOLD="#ffb553"
RED="#ff8076"
GRID="#1d344b"
fontdir=Path(get_data_path())/"fonts/ttf"
def label(d,x,y,s,size,color=WHITE,bold=False,anchor="lm"):
    face="DejaVuSans"+("-Bold" if bold else "")+".ttf"
    font=ImageFont.truetype(str(fontdir/face),size)
    d.text((x,y),s,fill=color,font=font,anchor=anchor)

def cover():
    im=Image.new("RGB",(1600,900),BG)
    d=ImageDraw.Draw(im)
    for x in range(0,1600,50):
        d.line((x,485,x,785),GRID)
    for y in range(485,786,50):
        d.line((0,y,1600,y),GRID)
    for j,col in enumerate([GRID,"#155365",CYAN]):
        points=[]
        for x in range(1600):
            t=x-1140+12*j
            a=10+137*math.exp(-(t/87)**2)+47*math.exp(-((t+595)/52)**2)
            points.append((x,635+a*math.sin(t*.116)*math.cos(t*.031+j*.18)))
        d.line(points,col,4)
    d.rounded_rectangle((84,70,510,134),10,"#123542")
    label(d,104,102,"[EMPIRICAL BENCHMARK]",26,CYAN,True)
    label(d,1510,102,"@okydwiprass10",28,GRAY,anchor="rm")
    label(d,80,242,"What 97% Precision",108,WHITE,True)
    label(d,80,367,"Hid in the Logs",108,GOLD,True)
    label(d,85,839,"Loghub  /  Blue Gene/L 2K     +     40,000 synthetic service events",32)
    im.save("cover_article.png")

def chart(rows):
    im=Image.new("RGB",(1600,920),BG)
    d=ImageDraw.Draw(im)
    label(d,65,70,"How much does a quieter queue cost?",55,WHITE,True)
    label(d,67,143,"Holdout events   /   Rates in percent   /   Decision time in microseconds",28,GRAY)
    for i,name in enumerate(["BGL","Service"]):
        top=220+i*322
        label(d,65,top,["Blue Gene/L   ·   800 events","Synthetic service   ·   16,000 events"][i],29,CYAN,True)
        for x,title in zip([65,275,635,990,1160,1340],["Policy","Recall (%)","Precision (%)","FP","FN","P99 (µs)"]):
            label(d,x,top+58,title,23,GRAY)
        for j,r in enumerate(a for a in rows if a["dataset"]==name):
            y=top+111+j*58
            label(d,65,y,r["policy"],26,WHITE,True)
            for x,key,col in [(275,"recall",CYAN),(635,"precision",GOLD)]:
                v=r[key]
                d.rectangle((x,y-7,x+188,y+7),GRID)
                d.rectangle((x,y-7,x+188*v,y+7),col)
                label(d,x+208,y,f"{100*v:.1f}",24)
            for x,s in [(990,str(r["fp"])),(1160,str(r["fn"])),(1340,f"{r['p99_us']:.3f}")]:
                label(d,x,y,s,26)
    label(d,65,866,"Bars span 0–100%     •     FP = false positives     •     FN = missed alerts",24,GRAY)
    im.save("benchmark_chart.png")

def animate():
    with open("predictions.csv") as f:
        rows=[r for r in csv.DictReader(f) if r["dataset"]=="BGL"]
    frames=[]
    for n in range(0,len(rows)+1,20):
        im=Image.new("RGB",(960,510),BG)
        d=ImageDraw.Draw(im)
        label(d,44,52,"Blue Gene/L   /   Cumulative decisions",34,WHITE,True)
        label(d,45,107,f"Events reviewed    {n:,} / {len(rows):,}",23,GRAY)
        for x,title in [(44,"Policy"),(205,"False positives"),(592,"Missed alerts")]:
            label(d,x,169,title,22,GRAY)
        for j,k in enumerate(["Fatal","Veto","Bayes"]):
            y=231+70*j
            label(d,44,y,k,24,WHITE,True)
            for x,t,c in [(205,"0",GOLD),(592,"1",RED)]:
                count=sum(r["truth"]==t and r[k]!=t for r in rows[:n])
                d.rectangle((x,y-10,x+255,y+10),GRID)
                if count:
                    d.rectangle((x,y-10,x+2.55*count,y+10),c)
                label(d,x+270,y,str(count),22)
        label(d,44,457,"Both scales run from 0 to 100 events. Each step adds 20 records.",21,GRAY)
        frames.append(im)
    frames[0].save("detection_anim.gif",save_all=True,append_images=frames[1:],loop=0,
                   duration=[160]*(len(frames)-1)+[2500],disposal=2)

if __name__=="__main__":
    cover()
    chart(json.loads(Path("summary.json").read_text())["results"])
    animate()
    print("Rendered the cover, comparison chart and BGL replay.")
