import sys,re,json,hashlib
from PIL import Image
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sid=sys.argv[1]; srcs=sys.argv[2:]
import os
DAYS=os.environ.get('DAYS','sun,mon,tue').split(',')
j=lambda o: json.dumps(o, ensure_ascii=False, separators=(',',':')).replace('</','<\\/')
rels=[]
for src in srcs:
    b=open(src,'rb').read();h=hashlib.md5(b).hexdigest()[:10]
    if b[:3]==b'GIF':
        import subprocess;rel=f'img/{h}.gif'
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-vf','fps=10,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle',f'{R}/{rel}'],check=True)
    else:
        rel=f'img/{h}.jpg';im=Image.open(src).convert('RGB');im.thumbnail((1600,1600),Image.LANCZOS);im.save(f'{R}/{rel}',quality=82,optimize=True,progressive=True)
    rels.append(rel)
for day in DAYS:
    p=f'{R}/{day}.html';s=open(p).read()
    m=re.search(r', G=(.*?), SLOT=',s);G=json.loads(m.group(1))
    keys=[k for k in G if k==sid or k==sid+' Alt']
    for k in keys: G[k]=(G[k]+[r for r in rels if r not in G[k]]) if os.environ.get('ADD') else rels
    if not keys:
        c=re.search(r', CUES=(.*?), G=',s);C=json.loads(c.group(1))
        for k in C:
            if k in (sid,sid+' Alt'): G[k]=rels;keys.append(k)
    if keys:
        s=s[:m.start(1)]+j(G)+s[m.end(1):];open(p,'w').write(s)
    print(day,keys)
w=open(f'{R}/sw.js').read()
for r in rels:
    if r not in w: w=w.replace('"img/','"'+r+'", "img/',1)
v=int(re.search(r"dropoff-ros-v(\d+)",w).group(1));w=w.replace(f'dropoff-ros-v{v}',f'dropoff-ros-v{v+1}')
open(f'{R}/sw.js','w').write(w);print(rels)
