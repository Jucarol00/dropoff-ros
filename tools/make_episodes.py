import re, json, sys
R = sys.argv[1]
def data(day):
    s = open(f'{R}/{day}.html').read()
    m = re.search(r'const DAY=(.*?), CUES=(.*?), G=(.*?), SLOT=(.*?), SHEET=(.*?), BUILT=(.*?);\n', s)
    return s, [json.loads(m.group(i)) for i in range(1, 7)]
src, (D, C, G, SL, SHEET, BUILT) = data('mon')
ALIAS = {'ep1': {}, 'ep2': {}}
TITLES = {}
SCHED = {'ep1': {}, 'ep2': {}}
IMGS = {'ep1': {}, 'ep2': {}}
for day in ['sun', 'mon', 'tue']:
    _, (D, C, G, SL, _s, _b) = data(day)
    eps = ['ep1', 'ep2'] if D['ep'] == 'both' else [D['ep']]
    for b in D['blocks']:
        for cid in b['cues']:
            base = cid.replace(' Alt', '')
            for ep in eps:
                sid = ALIAS[ep].get(base, base)
                if C[cid].get('title'): TITLES[sid] = C[cid]['title']
                SCHED[ep].setdefault(sid, []).append({'d': D['label'], 'k': day, 't': b['t'], 'alt': cid.endswith(' Alt')})
                if G.get(cid) and (sid not in IMGS[ep] or day != 'sun'):
                    IMGS[ep][sid] = G[cid]
s = src
a = s.index('function align'); b = s.index('const sameSeg')
ALIGN = s[a:b]
a = s.index('/* each \'-\' bullet'); b = s.index('let syncState')
PARSE = s[a:b]
SU = re.search(r"const SCRIPT_URL_DEFAULT='(.*?)';", s).group(1)
TABS = re.search(r"const SHEET_TABS=(\{.*?\});", s).group(1)
SID = re.search(r"const SHEET_ID='(.*?)';", s).group(1)
j = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
html = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Drop-Off Episodes in story order</title>
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0f1013">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Drop-Off">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:dark;--bg:#0f1013;--panel:#17191e;--panel2:#1e2128;--line:#2a2e37;--ink:#eef0f4;--mute:#9aa1ad;--live:#ff6a13;--ok:#21b36b;--a:#ff7a2e;--b:#3d8bff;--c:#2fbf75;--o:#a46bff}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}
button{font:inherit;color:inherit;cursor:pointer}
.cn{font-family:"Barlow Condensed",Inter,sans-serif;font-weight:700}
.bar{position:sticky;top:0;z-index:20;background:rgba(15,16,19,.96);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;padding:max(10px,env(safe-area-inset-top)) max(2vw,12px) 10px}
.homebtn{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:8px 12px;border:1px solid var(--line);border-radius:10px;background:var(--panel);color:var(--ink);text-decoration:none;font-weight:600;font-size:14px}
.bar h1{margin:0;font-size:28px;line-height:1.05}.bar h1 span{color:var(--live)}
.seg{display:inline-flex;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:3px}
.seg button{border:0;background:none;padding:8px 14px;border-radius:7px;min-height:40px;color:var(--mute);font-weight:600}
.seg button[aria-pressed=true]{background:var(--live);color:#fff}
.sync{border:1px solid var(--line);background:var(--panel);color:var(--mute);border-radius:999px;padding:4px 10px;font-size:12px;min-height:32px}
.opt{display:inline-flex;align-items:center;gap:6px;color:var(--mute);font-size:13px}
.sub{color:var(--mute);font-size:13px;flex-basis:100%;margin:-6px 0 0}
main{padding:16px max(2vw,12px) 60px;max-width:1200px;margin:0 auto}
.sum{color:var(--mute);font-size:13px;margin:0 0 14px}
.sg{border-top:1px solid var(--line);padding:14px 0 6px}
.sgh{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 12px}
.sgh .id{font-size:30px;line-height:1;color:var(--live)}
.sgh .act{font:600 11px Inter;letter-spacing:.06em;color:var(--mute);text-transform:uppercase}
.sgk{margin:4px 0 0;font-weight:600;font-size:15px}
.meta{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.meta span{font-size:12px;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:2px 9px;color:#c9ced7}
.sgs{margin:8px 0 0;white-space:pre-line;font-size:14px;color:#c9ced7;border-left:3px solid var(--line);padding-left:10px}
.shots{display:grid;gap:8px;margin-top:10px}
.sh{display:grid;grid-template-columns:200px 70px minmax(0,1fr);background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.sh>div{padding:8px 10px}
.th{padding:4px!important;background:#0b0c0f;display:flex;gap:4px;overflow-x:auto}
.th img{height:100px;width:auto;max-width:180px;object-fit:cover;border-radius:4px;cursor:zoom-in}
.th img:first-child{width:180px}
.noimg{display:grid;place-items:center;width:180px;height:100px;color:var(--mute);font-size:11px;background:repeating-linear-gradient(45deg,#1a1c22 0 8px,#16181d 8px 16px);border-radius:4px}
.sid{font-size:24px;line-height:1;border-left:1px solid var(--line)}
.body{border-left:1px solid var(--line)}
.body strong{display:block;font-size:15px;line-height:1.35}
.when{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.when a,.when span{font-size:12px;border-radius:999px;padding:2px 9px;text-decoration:none;border:1px solid}
.when a{color:#ffd1b3;border-color:#7a4a2a;background:rgba(255,106,19,.08)}
.when a.alt{color:#d9c2ff;border-color:#5b3f99;background:rgba(164,107,255,.1)}
.when .no{color:#ff9aa8;border-color:#7a2a36;background:rgba(232,69,90,.1)}
.sc{white-space:pre-line;margin:6px 0 0;font-size:14px}
details{margin-top:6px}summary{cursor:pointer;color:var(--mute);font-size:12px}
details ul{margin:4px 0 0;padding-left:18px;font-size:14px}
.gx{white-space:pre-line;font-size:13px;color:#ffd6ee;margin:4px 0 0}
.sgrid{overflow-x:auto;margin-top:6px}.sgrid table{width:100%;border-collapse:collapse;font-size:13px;min-width:620px;table-layout:fixed}
.sgrid th,.sgrid td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left;white-space:pre-line;overflow-wrap:anywhere}
.sgrid thead th{font:700 11px Inter;background:#14161a}.sgrid tbody th{font:700 11px Inter;color:var(--mute);width:78px;background:#14161a}.sgrid thead th:first-child{width:78px}.sgrid tr.emp td{height:22px}
.ttl{display:inline-block;background:var(--live);color:#fff;font:700 11px Inter;padding:2px 8px;border-radius:999px;margin-bottom:4px;text-transform:uppercase;letter-spacing:.04em}
.cams{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:6px;margin-top:4px;font-size:13px}
.cams div b{display:block;font:700 10px Inter}
.note{margin-top:6px;padding:6px 10px;border-radius:8px;background:rgba(255,213,74,.1);border:1px solid rgba(255,213,74,.35);color:#ffe9a6;font-size:13px}
body.read .th,body.read details.cm{display:none}body.read .sh{grid-template-columns:70px minmax(0,1fr)}
.lb{position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.92);display:grid;place-items:center;padding:20px;cursor:zoom-out}.lb[hidden]{display:none}.lb img{max-width:100%;max-height:100%;border-radius:8px}
@media(max-width:720px){.sh{grid-template-columns:64px minmax(0,1fr)}.th{grid-column:1/-1}.sid{border-left:0;font-size:20px}.bar h1{font-size:24px}}
</style>
</head>
<body>
<header class="bar"><a class="homebtn" href="./" aria-label="All days">&#9664; Days</a>
 <h1 class="cn">The Drop-Off · <span>Episodes</span></h1>
 <div class="seg" role="group" aria-label="Episode"><button data-ep="ep1" aria-pressed="true">Ep 1 · Badchieff</button><button data-ep="ep2" aria-pressed="false">Ep 2 · Mariana</button></div>
 <label class="opt"><input type="checkbox" id="read"> Script read-through</label>
 <button class="sync" id="sync">Sheet sync…</button>
 <p class="sub">Story order from the sheet. Each shot shows the day and slot it's shot in. Tap a day to jump to it.</p>
</header>
<main><p class="sum" id="sum"></p><div id="eps"></div></main>
<div class="lb" id="lb" hidden><img id="lbi" alt="Enlarged frame"></div>
<script>
{
const SHEET_ID='__SID__';const SHEET_TABS=__TABS__;const SCRIPT_URL_DEFAULT='__SU__';
const SCRIPT_URL=()=>{try{return localStorage.getItem('dropoff-script-url')||SCRIPT_URL_DEFAULT}catch(e){return SCRIPT_URL_DEFAULT}};
let SHEET=__SHEET__;const BUILT=__BUILT__,SCHED=__SCHED__,IMGS=__IMGS__,TITLES=__TITLES__;
let SORDER={ep1:BUILT.ep1.slice(),ep2:BUILT.ep2.slice()},SIMG={ep1:{},ep2:{}};
try{for(const ep of ['ep1','ep2']){const c=JSON.parse(localStorage.getItem('dropoff-sheet-'+ep)||'null');if(c&&c.map){SHEET[ep]=c.map;if(c.order)SORDER[ep]=c.order;if(c.img)SIMG[ep]=c.img}}}catch(e){}
const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
__ALIGN__
__PARSE__
const SUCAMS=[['A','CAM A','var(--a)'],['B','CAM B','var(--b)'],['C','CAM C','var(--c)'],['O','OSMO / iPHONE','var(--o)']];
function setupGrid(c){let su=c.su&&c.su.length?c.su:null;if(!su){su=[];for(const f of ['A','B','C','O'])splitItems(c[f]).forEach((t,i)=>su.push({n:i+1,[f]:t}))}const max=Math.max(4,...su.map(s=>s.n));
 let h='<div class="sgrid"><table><thead><tr><th></th>'+SUCAMS.map(([f,l,col])=>`<th style="color:${col}">${l}</th>`).join('')+'</tr></thead><tbody>';
 for(let n=1;n<=max;n++){const rs=su.filter(s=>s.n===n);h+=`<tr${rs.length?'':' class="emp"'}><th>SETUP ${n}</th>`+SUCAMS.map(([f])=>`<td>${esc(rs.map(s=>s[f]).filter(Boolean).join('\n'))}</td>`).join('')+'</tr>'}
 return h+'</tbody></table></div>'}
const segOf=id=>id==='0.1'?'0.1':id.split('-')[0];
let EP='ep1';try{EP=localStorage.getItem('dropoff-ep-view')||'ep1'}catch(e){}
function render(){
 const ep=EP,S=SHEET[ep]||{},order=SORDER[ep];
 /* schedule is keyed by the ids the app was built with: follow renames in the sheet */
 const r=align(BUILT[ep],order),inv={};for(const [a,b] of Object.entries(r.ren))if(a.split('-')[0]===b.split('-')[0])inv[b]=a;
 const segs=[];let last=null;
 for(const id of order){const sg=segOf(id);if(sg!==last){segs.push({sg,ids:[]});last=sg}segs[segs.length-1].ids.push(id)}
 let nSched=0,nNo=0;
 const html=segs.map(({sg,ids})=>{const m=(S._segm||{})[sg]||{},ss=(S._seg||{})[sg],sgx=(S._seggfx||{})[sg];
  const rows=ids.map(id=>{const e=S[id]||{},old=inv[id]||id,when=SCHED[ep][old]||[],imgs=IMGS[ep][old]||[];
   if(id!=='0.1'||when.length){when.length?nSched++:nNo++}
   const w=when.length?when.map(x=>`<a class="${x.alt?'alt':''}" href="${x.k}.html#day">${esc(x.d)} · ${esc(x.t)}${x.alt?' · ALT':''}</a>`).join(''):'<span class="no">Not scheduled</span>';
   const cams=[['A','CAM A','var(--a)'],['B','CAM B','var(--b)'],['C','CAM C','var(--c)'],['O','OSMO / iPHONE','var(--o)']].filter(([f])=>e[f]);
   return `<div class="sh"><div class="th">${imgs.length?imgs.map(u=>`<img src="${esc(u)}" alt="" data-z loading="lazy">`).join(''):'<div class="noimg">No frame</div>'}</div>
   <div class="sid cn">${esc(id)}${old!==id?`<div style="font:500 11px Inter;color:#ffd54a">was ${esc(old)}</div>`:''}</div>
   <div class="body">${TITLES[old]?`<b class="ttl">${esc(TITLES[old])}</b>`:''}<strong>${esc(e.k||'')}</strong>${e.loc?`<div style="color:var(--mute);font-size:12px">${esc(e.loc)}</div>`:''}<div class="when">${w}</div>
   ${e.s?`<p class="sc">${esc(e.s)}</p>`:''}
   ${e.p?`<details><summary>Prompts</summary><ul>${e.p.split('|').map(p=>`<li>${esc(p)}</li>`).join('')}</ul></details>`:''}
   ${e.g?`<details><summary>Graphics</summary><p class="gx">${esc(e.g)}</p></details>`:''}
   ${cams.length||(e.su&&e.su.length)?`<details class="cm"><summary>Cameras · setups</summary>${setupGrid(e)}</details>`:''}
   ${e.n?`<div class="note">${esc(e.n)}</div>`:''}</div></div>`}).join('');
  return `<section class="sg"><div class="sgh"><span class="id cn">${esc(sg)}</span>${m.act?`<span class="act">${esc(m.act)}</span>`:''}</div>
  ${m.k?`<p class="sgk">${esc(m.k)}</p>`:''}
  ${m.tc||m.dur||m.loc||m.cast?`<div class="meta">${m.tc?`<span>TC ${esc(m.tc)}</span>`:''}${m.dur?`<span>${esc(m.dur)}</span>`:''}${m.loc?`<span>${esc(m.loc)}</span>`:''}${m.cast?`<span>${esc(m.cast)}</span>`:''}</div>`:''}
  ${ss?`<p class="sgs">${esc(ss)}</p>`:''}${sgx?`<details><summary>Segment graphics</summary><p class="gx">${esc(sgx)}</p></details>`:''}
  <div class="shots">${rows}</div></section>`}).join('');
 $('#eps').innerHTML=html;
 $('#sum').textContent=`${order.length} shots in story order · ${nSched} scheduled · ${nNo} not scheduled`;
 document.querySelectorAll('[data-ep]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ep===ep));
}
function keep(ep,m){const order=m._order,img=m._img;delete m._order;delete m._img;SHEET[ep]=m;SORDER[ep]=order;if(img&&Object.keys(img).length)SIMG[ep]=img;
 try{localStorage.setItem('dropoff-sheet-'+ep,JSON.stringify({at:Date.now(),map:m,order,img:SIMG[ep]}))}catch(e){}}
async function syncSheet(){let ok=0;const su=SCRIPT_URL();
 if(su){try{const r=await fetch(su+(su.includes('?')?'&':'?')+'_='+Date.now(),{cache:'no-store'});const j=await r.json();
  for(const ep of ['ep1','ep2']){const x=j[ep];if(!x)continue;const m=parseSheet(x.rows,x.imgs);if(m&&m._order.length>10){keep(ep,m);ok++}}}catch(e){}}
 const d=new Date(),hm=`${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`;
 if(ok){render();$('#sync').textContent=`Synced with sheet ${hm}`}else $('#sync').textContent='Sheet not reachable · using saved copy'}
document.querySelectorAll('[data-ep]').forEach(b=>b.onclick=()=>{EP=b.dataset.ep;try{localStorage.setItem('dropoff-ep-view',EP)}catch(e){}render();scrollTo(0,0)});
$('#read').onchange=e=>document.body.classList.toggle('read',e.target.checked);
$('#sync').onclick=()=>{$('#sync').textContent='Syncing…';syncSheet()};
document.addEventListener('click',e=>{const z=e.target.closest('img[data-z]');if(z){$('#lbi').src=z.src;$('#lb').hidden=false;return}if(e.target.closest('#lb'))$('#lb').hidden=true});
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('#lb').hidden=true});
render();syncSheet();setInterval(()=>{if(navigator.onLine)syncSheet()},5*60000);
}
</script>
<script>if("serviceWorker" in navigator)navigator.serviceWorker.register("sw.js")</script>
</body>
</html>
'''
SH = json.loads(json.dumps(SHEET))
for k, v in {'__SID__': SID, '__TABS__': TABS, '__SU__': SU, '__SHEET__': j(SH), '__BUILT__': j(BUILT),
             '__SCHED__': j(SCHED), '__IMGS__': j(IMGS), '__TITLES__': j(TITLES), '__ALIGN__': ALIGN, '__PARSE__': PARSE}.items():
    html = html.replace(k, v)
open(f'{R}/episodes.html', 'w').write(html)
print(len(html), {ep: len(SCHED[ep]) for ep in SCHED})
