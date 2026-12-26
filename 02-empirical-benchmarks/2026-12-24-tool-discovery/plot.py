"""Render a standalone chart from the measured CSV using only the standard library."""
from pathlib import Path
import csv
import sys
folder=Path(sys.argv[1] if len(sys.argv)>1 else 'results')
with (folder/'summary.csv').open() as f:
    data={(int(r['size']),r['mode']):r for r in csv.DictReader(f)}
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 600" width="1120" height="600" font-family="Arial, sans-serif">',
       '<rect width="1120" height="600" fill="#f9f7f1"/>']
def label(x,y,s,size=20,color='#153039',weight=400,anchor='start'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>')
def box(x,y,w,h,c):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
box(56,40,26,6,'#067363')
label(98,49,'SECURITY RESEARCH LAB    /    TOOL DISCOVERY',16,'#067363',700)
label(56,111,'When does selective loading pay off?',46,weight=700)
label(56,152,'Change in context tokens per eligible task completed, relative to listing every eligible tool',22)
for x,title in [(56,'TOOLS'),(760,'FULL LIST'),(933,'VERSIONED')]:
    label(x,206,title,16,'#536772',700)
label(190,206,'MORE TOKENS',16,'#b2492d',700)
label(550,206,'FEWER TOKENS',16,'#067363',700)
box(497,221,2,270,'#728287')
for j,n in enumerate([1,4,16,64]):
    y=245+j*68
    a,b=data[n,'fresh'],data[n,'epoch']
    s=float(b['saved_pct'])
    label(58,y+8,n,25,weight=700)
    w=abs(s)*1.64
    c='#067363' if s>0 else '#bc4e2d'
    box(498 if s>0 else 498-w,y-14,w,28,c)
    label(511+w if s>0 else 484-w,y+7,f'{abs(s):.1f}%',19,c,700,'start' if s>0 else 'end')
    label(858,y+8,f"{float(a['per_success']):,.2f}",22,anchor='end')
    label(1036,y+8,f"{float(b['per_success']):,.2f}",22,weight=700,anchor='end')
box(56,506,1008,1,'#bbc4bf')
label(56,543,'Synthetic workload  /  480 requests per configuration  /  o200k_base',19,weight=700)
label(56,573,'Counts cover discovery messages only. No inference, billing or live MCP server.',18,'#536772')
(folder/'cost.svg').write_text('\n'.join(parts+['</svg>'])+'\n')
