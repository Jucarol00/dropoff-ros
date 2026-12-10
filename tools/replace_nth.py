import sys,re,json,hashlib
from PIL import Image
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
day,sid,idx,src=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
j=lambda o: json.dumps(o, ensure_ascii=False, separators=(',',':')).replace('</','<\\/')
b=open(src,'rb').read();rel=f'img/{hashlib.md5(b).hexdigest()[:10]}.jpg'
im=Image.open(src).convert('RGB');im.thumbnail((1600,1600),Image.LANCZOS);im.save(f'{R}/{rel}',quality=82,optimize=True,progressive=True)
p=f'{R}/{day}.html';s=open(p).read();m=re.search(r', G=(.*?), SLOT=',s);G=json.loads(m.group(1));print('before',G.get(sid))
L=G.setdefault(sid,[])
if len(L)>idx: L[idx]=rel
else: L.append(rel)
print('after',L);s=s[:m.start(1)]+j(G)+s[m.end(1):];open(p,'w').write(s)
w=open(f'{R}/sw.js').read();w=w.replace('"img/','"'+rel+'", "img/',1)
v=int(re.search(r"dropoff-ros-v(\d+)",w).group(1));w=w.replace(f'dropoff-ros-v{v}',f'dropoff-ros-v{v+1}');open(f'{R}/sw.js','w').write(w)
