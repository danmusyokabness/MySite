import json,os,re,shutil,hashlib,secrets,sys,base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
SRC='/mnt/project-files/portfolio-site/build'
OUT=sys.argv[1]
PW=json.load(open(sys.argv[2]))
IT=310000
shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)

def clean(html):
    html=re.sub(r'<meta name="claude:search"[^>]*>\n','',html)
    html=re.sub(r"addEventListener\('claude:export'.*\n",'',html)
    html=re.sub(r'src="\$\{([^}]+)\}"',r'${S(\1)}',html)
    html=html.replace('<script>\n{','<script>\n{\nconst S=window.S||(s=>`src="${s}"`);',1)
    html=html.replace('<link rel="preconnect"','<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Crect width=%2232%22 height=%2232%22 fill=%22%23ffe600%22/%3E%3Ctext x=%2216%22 y=%2223%22 font-size=%2218%22 font-family=%22sans-serif%22 font-weight=%22700%22 text-anchor=%22middle%22%3EDW%3C/text%3E%3C/svg%3E">\n<link rel="preconnect"',1)
    html=html.replace('<div><span>Prepared</span><b>${esc(p.date)}</b></div>','<div><span>Prepared</span><b>${esc(p.date)}</b></div>${p.orig?`<div><span>Name on the drawings</span><b>${esc(p.orig)}</b></div>`:\'\'}',1)
    return html
ORIG={'maisonette':'Proposed maisonette layouts (client name withheld)','flats':'Drawing 01, multi-dwelling development (flats), Ruiru',
      'kabage':'Proposed James Kabage Maisonette Layouts, Sajmax Home Design','ruiru':'Drawing 01, plans, sections and elevations, Ruiru flats'}
def addorig(h):
    m=re.search(r'const PROJECTS=(\[.*?\]);\n',h,re.S);ps=json.loads(m.group(1))
    ps.sort(key=lambda p:p['no'])
    for p in ps: p['orig']=ORIG.get(p['id'],'')
    return h.replace(m.group(0),'const PROJECTS='+json.dumps(ps)+';\n')

# ---------- public portfolio ----------
h=addorig(clean(open(f'{SRC}/port/index.html').read()))
h=h.replace('<meta name="viewport"','<meta name="description" content="Duncan Wamwathi, estimator and quantity surveyor in Kenya. Take-offs, abstracts, schedules and bills of quantities measured to SMM East Africa.">\n<meta name="viewport"',1)
open(f'{OUT}/index.html','w').write(h)
shutil.copytree(f'{SRC}/port/img',f'{OUT}/img')

GATE=r'''<script>
(()=>{
const SALT='%%SALT%%',IT=%%IT%%,SK='k-'+SALT;
const $=i=>document.getElementById(i);
let K=null;const cache={};
window.S=p=>`data-e="${p}"`;
const b64=u=>btoa(String.fromCharCode(...new Uint8Array(u))),unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function dec(buf){const b=new Uint8Array(buf);return crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},K,b.slice(12))}
async function get(p){const r=await fetch(p,{cache:'force-cache'});if(!r.ok)throw new Error(p);return dec(await r.arrayBuffer())}
function img(el){const p=el.dataset.e;if(!p||el.dataset.l)return;el.dataset.l='1';
  (cache[p]||(cache[p]=get(p).then(b=>URL.createObjectURL(new Blob([b],{type:'image/jpeg'}))))).then(u=>{el.src=u}).catch(()=>{el.alt='This page could not be loaded. Refresh and try again.'})}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){io.unobserve(e.target);img(e.target)}}),{rootMargin:'1500px'});
const scan=r=>r.querySelectorAll&&r.querySelectorAll('img[data-e]:not([data-l])').forEach(el=>io.observe(el));
new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(scan))).observe(document.body,{childList:true,subtree:true});
async function unlock(key){K=key;const code=new TextDecoder().decode(await get('d/app.bin'));const s=document.createElement('script');s.textContent=code;document.body.appendChild(s)}
async function derive(pw){const m=await crypto.subtle.importKey('raw',new TextEncoder().encode(pw),'PBKDF2',false,['deriveKey']);
  return crypto.subtle.deriveKey({name:'PBKDF2',hash:'SHA-256',salt:new TextEncoder().encode(SALT),iterations:IT},m,{name:'AES-GCM',length:256},true,['decrypt'])}
function form(){
  $('app').innerHTML=`<div class="w"><form class="gate" id="gf"><h1>%%GT%%</h1><p class="mute">This page is for the client of this project. Enter the password Duncan gave you.</p>
  <label for="pw">Password</label><div class="gr"><input id="pw" type="password" autocomplete="current-password" required><button type="submit" id="gb">Open</button></div><p id="gm" role="status"></p></form></div>`;
  $('gf').addEventListener('submit',async e=>{e.preventDefault();$('gm').textContent='Checking…';$('gb').disabled=true;
    try{const k=await derive($('pw').value);await unlock(k);try{sessionStorage.setItem(SK,b64(await crypto.subtle.exportKey('raw',k)))}catch{}}
    catch{$('gm').textContent='That password is not right. Check it and try again.';$('gb').disabled=false;$('pw').select()}});
  $('pw').focus();
}
(async()=>{let s=null;try{s=sessionStorage.getItem(SK)}catch{}
  if(s){try{await unlock(await crypto.subtle.importKey('raw',unb64(s),'AES-GCM',true,['decrypt']));return}catch{}}
  form()})();
})();
</script>'''

def enc(key,data):
    iv=secrets.token_bytes(12);return iv+AESGCM(key).encrypt(iv,data,None)

def client(code,job):
    src=f'{SRC}/cl-{code}';root=f'{OUT}/clients/{job}';os.makedirs(f'{root}/d')
    h=addorig(clean(open(f'{src}/index.html').read()))
    head,rest=h.split('<script>\n',1);app,tail=rest.rsplit('</script>',1)
    m=re.search(r'const SITE=(\{.*?\});\n',app);site=json.loads(m.group(1));gt=site['gateTitle'];site.pop('gate')
    app=app.replace(m.group(0),'const SITE='+json.dumps(site)+';\n')
    app=app.replace("const _route=route;route=function(){if(SITE.gate&&!ok())return gateView();_route()};",'')
    salt=secrets.token_hex(16)
    key=hashlib.pbkdf2_hmac('sha256',PW[code].encode(),salt.encode(),IT,32)
    names={}
    def sub(mm):
        p=mm.group(1)
        if p not in names:
            n='d/'+hashlib.sha256((salt+p).encode()).hexdigest()[:20]+'.bin'
            open(f'{root}/{n}','wb').write(enc(key,open(f'{src}/{p}','rb').read()));names[p]=n
        return '"'+names[p]+'"'
    app=re.sub(r'"(img/[^"]+\.jpg)"',sub,app)
    assert 'img/' not in re.sub(r'const R=.*\n|const one=.*\n','',app), 'unencrypted path left'
    open(f'{root}/d/app.bin','wb').write(enc(key,app.encode()))
    head=head.replace('<meta name="viewport"','<meta name="robots" content="noindex,nofollow">\n<meta name="referrer" content="no-referrer">\n<meta name="viewport"',1)
    head=head.replace('</style>','img[data-e]:not([src]){min-height:160px;background:var(--con2)}\n</style>',1)
    gate=GATE.replace('%%SALT%%',salt).replace('%%IT%%',str(IT)).replace('%%GT%%',gt)
    open(f'{root}/index.html','w').write(head+gate+tail)
    print(job,len(names),'images encrypted')

client('kab','2612-001');client('rui','2612-002')
open(f'{OUT}/robots.txt','w').write('User-agent: *\nDisallow: /clients/\n')
open(f'{OUT}/_headers','w').write('/clients/*\n  X-Robots-Tag: noindex, nofollow\n  Referrer-Policy: no-referrer\n')
open(f'{OUT}/404.html','w').write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title></head><body style="font:18px/1.5 system-ui,sans-serif;max-width:560px;margin:80px auto;padding:0 20px"><h1>Page not found</h1><p><a href="/">Go to the portfolio</a></p></body></html>')
