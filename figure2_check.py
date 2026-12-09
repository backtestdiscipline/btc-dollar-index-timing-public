"""Read fixed Figure 2 chart checkpoints and replay existing specifications."""
import sys
import hashlib
import subprocess
import tempfile
from pathlib import Path
from datetime import date, timedelta
import json
import numpy as np
from weekday_check import START, END, score, verified_closes

pdf = Path(sys.argv[1])
assert hashlib.sha256(pdf.read_bytes()).hexdigest() == 'f1a3dc18f5410ab82e2e19f83483d6084612b8e72a41cfd00152626bf914490b'
with tempfile.TemporaryDirectory() as tmp:
    prefix = Path(tmp)/'fig'
    subprocess.run(['pdfimages','-f','8','-l','8','-png',pdf,prefix], check=True)
    raw = subprocess.check_output(['convert',str(prefix)+'-000.png','-depth','8','rgb:-'])
image = np.frombuffer(raw, np.uint8).reshape(2267,4233,3)
# Anchors read against the plot boundaries and horizontal +200/-200 gridlines.
first, last = date(2021,10,1), date(2024,2,22)
ticks = [first,date(2022,2,18),date(2022,7,8),date(2022,11,25),date(2023,4,14),
        date(2023,9,1),date(2024,1,19),last]
def chart(d, rgb):
    x = round(339+(3500-339)*(d-first).days/(last-first).days)
    strip = image[32:2017,x-4:x+5].astype(int)
    ys = np.where(np.max(np.abs(strip-rgb),axis=2)<12)[0]
    return round(200-(np.median(ys)+32-35)*400/(2016-35),1) if ys.size else None

manifest=json.loads(Path('MARKET-INPUTS.json').read_text())
btc,dxy=[verified_closes(Path.cwd(),manifest,n) for n in ('BTC-USD.CC','DXY.INDX')]
days=[START+timedelta(days=i) for i in range((END-START).days+1)]
days=[d for d in days if d.weekday()<5]
filled={}
for d in days:
    if d in dxy:
        previous=dxy[d]
    filled[d]=previous
joint=[d for d in days if d in dxy]
runs=[score(calendar,btc,idx,constant) for calendar,idx in [(joint,dxy),(days,filled)]
      for constant in [True,False]]
print('Date | chart USD | chart passive | EODHD passive | joint constant | joint no constant | weekday constant | weekday no constant')
for d in ticks:
    sums=[round(100*sum(r for k,(_,long,r) in run.items() if k<=d and long),1) for run in runs]
    passive=round(100*np.log(btc[d]/btc[date(2021,9,30)]),1)
    print(d,chart(d,[0,175,80]),chart(d,[0,0,0]),passive,*sums,sep=' | ')
