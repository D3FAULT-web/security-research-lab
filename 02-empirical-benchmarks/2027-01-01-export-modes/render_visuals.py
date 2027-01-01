import json
from PIL import Image,ImageFont,ImageDraw
d=json.load(open('summary.json'))
im=Image.new('RGB',(1600,1000),'#f6f8f7')
p=ImageDraw.Draw(im)
ink='#142b38'
teal='#00766d'
red='#b23b28'
def label(x,y,s,size=25,bold=False,color=ink,anchor='lm'):
    font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
    p.text((x,y),s,font=font,fill=color,anchor=anchor)
label(64,67,'When the file mask changes mid-request',54,True)
label(66,138,'Eight threads   /   Linux tmpfs   /   24 paired blocks   /   6,144 private and 6,144 shared files per policy',27)
label(65,240,'Creation policy',25,True)
label(435,240,'Throughput  •  thousands of files/s',25,True)
label(1200,240,'Extra read',24,True,anchor='mm')
label(1430,240,'Missing read',24,True,anchor='mm')
arms=d['primary8']['arms']
limit=int(max(q['ci'][1] for q in arms.values())//10000+1)*10
def X(v): return 440+v/limit*590
for tick in range(0,limit+1,10):
    x=X(tick)
    p.line((x,290,x,712),fill='#d4dedd',width=2)
    label(x,751,str(tick),23,anchor='mm')
for i,(a,name) in enumerate(zip(['explicit','locked','promote','scoped','private'],['Explicit mode','Locked mask','Private then promote','Unlocked mask','Always private'])):
    y=335+i*85
    q=arms[a]
    label(65,y,name,26,True)
    l,h=[X(v/1000) for v in q['ci']]
    mid=X(q['files_s']/1000)
    color=red if q['wrong'] else teal
    p.line((l,y,h,y),fill=color,width=5)
    for v in l,h:p.line((v,y-10,v,y+10),fill=color,width=4)
    p.ellipse((mid-10,y-10,mid+10,y+10),fill=color)
    for x,k in [(1200,'extra'),(1430,'blocked')]:
        label(x,y,format(q[k],','),31,True,red if q[k] else teal,'mm')
p.rectangle((0,805,1600,1000),fill=ink)
label(65,866,'Dots show medians. Lines show 95% bootstrap intervals across blocks.',30,True,'white')
label(65,929,'Counts refer to the group-read bit. No file contents or reader access were tested.',26,False,'#d4e7e6')
im.save('benchmark_chart.png')
