"""Build the website into an output folder (normally site/).

usage: python3 tools/make_site.py <out_dir> <pw.json>
The public pages show only the censored versions, with no password option.
The owner page (/owner/, not linked anywhere) opens the encrypted full versions of every
project with one password: pw.json is {"owner": "..."}. Never commit it.
The contact email shown on the site is read from the CONTACT_EMAIL environment variable.
Sources ($SRC, default /mnt/project-files/portfolio-site/build):
  port/ and cl-kab/  the 2612-001 pages (built earlier)
  jobs/<no>/         output of tools/ingest_job.py for each later job
Only the table abstract is published; the reference-layout abstract is always left out.
"""
import json,os,re,shutil,hashlib,secrets,sys
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
SRC=os.environ.get('SRC','/mnt/project-files/portfolio-site/build')
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1];PW=json.load(open(sys.argv[2])) if len(sys.argv)>2 else None;IT=310000

CONTACT={'name':'Duncan Wamwathi','phone':'0759 609 704','tel':'+254759609704','wa':'254759609704',
 'email':os.environ.get('CONTACT_EMAIL',''),'base':'Kenya',
 'intro':'Duncan Wamwathi. Measured work from drawings to tender: take-off, abstract, schedules and the bill of quantities, to SMM East Africa.'}
FIELDS=[{'id':'construction','name':'Construction and quantity surveying','short':'Construction'}]
FIN='Final issue, 21 December 2026'
JOBS=[  # later jobs, built from their final Complete documents
 {'id':'flats','no':'2612-002','pw':'rui','field':'construction','date':'December 2026','status':'Complete','done':True,
  'pub':{'name':'Five-level flats','place':'Ruiru, Kiambu County','kind':'Multi-dwelling development with ground-floor parking','design':'Architect’s Drawing 01, plans, sections and elevations','orig':'Drawing 01, multi-dwelling development (flats), Ruiru'},
  'full':{'name':'Proposed multi-dwelling development (flats), Ruiru','place':'Ruiru East Block, Kiambu County','kind':'Multi-dwelling development with ground-floor parking','design':'Drawing 01, floor plans, sections, elevations, site layout and location plans (February 2025)','orig':'Drawing 01, Proposed Multi-Dwelling Development (Flats), Plot L.R. No. Ruiru East Block 1/4154. Client: Francis G. Ngure'}},
 {'id':'ruiruflats','no':'2612-003','pw':'hel','field':'construction','date':'December 2026','status':'Complete','done':True,
  'pub':{'name':'Six-storey flats, 25 units','place':'Ruiru, Kiambu County','kind':'Ground plus five floors, 25 flats','design':'Architectural and structural drawings','orig':'Architectural approvals drawing and structural drawings (client name withheld)'},
  'full':{'name':'Hellen Wanjiku flats, Ruiru','place':'Ruiru East Block, Kiambu County','kind':'Ground plus five floors, 25 flats','design':'Architectural approvals drawing (November 2026) and structural drawings','orig':'Hellen Approvals, FINAL (architectural); Hellen Wanjiku Ruiru (structural). Plot Ruiru/Ruiru East Block 2/22309. Client: Hellen Wanjiku Kamau'}},
 {'id':'apartment','no':'2612-004','pw':'apt','field':'construction','date':'December 2026','status':'Complete','done':True,
  'pub':{'name':'Six-storey apartment block, 31 units','place':'Nyeri County','kind':'Ground plus five floors, 30 flats and a caretaker’s unit','design':'Architectural floor plans, elevations and section (1 sheet)','orig':'Proposed residential flats, architectural sheet 1/1, May 2025 (client name withheld)'},
  'full':{'name':'James Kabage Apartment','place':'Aguthi/Gatitu, Nyeri County','kind':'Ground plus five floors, 30 flats and a caretaker’s unit','design':'Architectural floor plans, site plan, location plan, elevations and section, sheet 1/1 (May 2025)','orig':'Proposed James Kabage Apartment Final Layouts. Plot Aguthi/Gatitu/6601. Client: Mr James Gitonga Kabage'}},
]

def projects(path):
    h=open(path).read();return json.loads(re.search(r'const PROJECTS=(\[.*?\]);\n',h,re.S).group(1))
def enc(key,data):
    iv=secrets.token_bytes(12);return iv+AESGCM(key).encrypt(iv,data,None)
def thumb(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    if not os.path.exists(dst):im=Image.open(src);im.thumbnail((520,520));im.save(dst,quality=70)
    return dst

shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)
if PW:
    _salt=secrets.token_hex(16);OWNER=(_salt,hashlib.pbkdf2_hmac('sha256',PW['owner'].encode(),_salt.encode(),IT,32))
TH='/tmp/site-thumbs'

def public_copy(src,rel):
    """copy a public image into the site, return its site path"""
    dst=f'{OUT}/{rel}';os.makedirs(os.path.dirname(dst),exist_ok=True);shutil.copy(src,dst);return rel

def seal(p,full,files,code,job):
    """encrypt the full version of project p; files maps site placeholder -> source path"""
    if PW is None:
        os.makedirs(f'{OUT}/clients/{job}',exist_ok=True)
        open(f'{OUT}/clients/{job}/index.html','w').write(f'<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Redirecting</title><meta http-equiv="refresh" content="0;url=/#p-{p["id"]}"><a href="/#p-{p["id"]}">Open the project</a>')
        return
    salt,key=OWNER
    d=f'clients/{job}/d/';os.makedirs(f'{OUT}/{d}');names={}
    def sub(m):
        s=m.group(1)
        if s not in names:
            n=d+hashlib.sha256((salt+s).encode()).hexdigest()[:20]+'.bin'
            open(f'{OUT}/{n}','wb').write(enc(key,open(files(s),'rb').read()));names[s]='../'+n
        return '"'+names[s]+'"'
    blob=re.sub(r'"((?:img|src)/[^"]+\.jpg)"',sub,json.dumps(full))
    assert '"img/' not in blob and '"src/' not in blob
    open(f'{OUT}/{d}data.bin','wb').write(enc(key,blob.encode()))
    p['lock']={'salt':salt,'it':IT,'dir':'../'+d}
    open(f'{OUT}/clients/{job}/index.html','w').write(f'<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Redirecting</title><meta http-equiv="refresh" content="0;url=/#p-{p["id"]}"><a href="/#p-{p["id"]}">Open the project</a>')
    print(job,len(names),'images encrypted')

def drop_abstract_b(p,prefix):
    """2612-001: keep only the table abstract (pages 16-28 of the full pack); drop the reference layout (29-51)"""
    gone={f'img/{prefix}/full-{i:02d}.jpg' for i in range(29,52)}
    for k in p['folders']:p['folders'][k]=[d for d in p['folders'][k] if not d['id'].endswith('-abs')]
    for d in p['folders']['takeoff']:
        if d['id'].endswith('-abw'):d['title']='Abstract (table layout)';d['sub']='By work section'
    c=p['cover'];c['pages']=[x for x in c['pages'] if x not in gone]
    c['parts']=[c['parts'][0],'Abstract, table layout (16 to 28)','Schedules (29 to 36)',c['parts'][3].split(' (')[0]+' (37 to 59)']

# ---------- 2612-001, from the earlier build ----------
pub=[p for p in projects(f'{SRC}/port/index.html') if p['id']=='maisonette']
m=pub[0];drop_abstract_b(m,'a');m['image']='img/a/drw-1.jpg';m['orig']='Proposed maisonette layouts (client name withheld)'
shutil.copytree(f'{SRC}/port/img',f'{OUT}/img',ignore=shutil.ignore_patterns('b','b-*'))
for i in range(29,52):
    f=f'{OUT}/img/a/full-{i:02d}.jpg'
    if os.path.exists(f):os.remove(f)
kab=projects(f'{SRC}/cl-kab/index.html')[0];drop_abstract_b(kab,'kab');kab['orig']='Proposed James Kabage Maisonette Layouts, Sajmax Home Design'
seal(m,kab,lambda s:f'{SRC}/cl-kab/{s}','kab','2612-001')

# ---------- later jobs ----------
for J in JOBS:
    no=J['no'];D=json.load(open(f'{SRC}/jobs/{no}/docs.json'))
    def build(ver):
        v=D[ver];S=v['sections'];keep=set(v['keep']);w=len(v['files'][0])-6  # digits in p-NN.jpg
        pg=lambda a,b:[f'src/{no}/{ver}/p-{i:0{w}d}.jpg' for i in range(a,b+1) if i in keep]
        full=ver=='full';drw=[x for x in S['drawings']]
        cover_pages=[f'src/{no}/{ver}/p-{i:0{w}d}.jpg' for i in sorted(keep) if full or not any(a<=i<=b for _,a,b in drw)]
        doc=lambda id,title,sub,ps:{'id':id,'title':title,'sub':sub,'thumb':ps[0],'pages':ps}
        F={'drawings':[doc(f'{no}-d{i}',t,'From the architect and engineer',pg(a+1,b)) for i,(t,a,b) in enumerate(drw)] if full else [],
           'details':[doc(f'{no}-sch','Schedules','Doors, windows, finishes and fittings',pg(S['schedules'][0]+1,S['schedules'][1])),
                      doc(f'{no}-qry','Queries and assumptions','Everything used that the drawings do not show',pg(*S['queries']))],
           'takeoff':[doc(f'{no}-to','Take-off sheets','Dimension paper, all sections',pg(S['takeoff'][0]+1,S['takeoff'][1])),
                      doc(f'{no}-abs','Abstract (table layout)','By work section',pg(S['abstract'][0]+1,S['abstract'][1]))],
           'bq':[doc(f'{no}-bq','Bill of quantities, '+('priced' if full else 'unpriced'),'Form of tender to summary',pg(*S['bq']))]}
        if full and 'rates' in S:F['bq'].append(doc(f'{no}-rb','Rate build-ups','How each rate is made up',pg(S['rates'][0]+1,S['rates'][1])))
        parts=['Bill of quantities','Take-off','Abstract (table layout)','Schedules']+(['Rate build-ups','Drawings'] if full else [])
        c=doc(f'{no}-full','Full Bill of Quantities, with all details',(f'Priced BQ, take-off, abstract, schedules, rate build-ups and drawings. {FIN}' if full else f'Unpriced BQ, take-off, abstract and schedules. Client details removed. {FIN}'),cover_pages)
        c['parts']=parts
        p={'id':J['id'],'field':J['field'],'no':'Job '+no,'status':J['status'],'done':J['done'],'date':J['date'],**J[ver],'cover':c,'folders':F,
           'emptyNote':{} if full else {'drawings':'The architect’s and engineer’s drawings are shared with the client only.'},
           'image':F['takeoff'][0]['pages'][0]}
        if full:p['total']='KES '+D['total'];p['totalNote']='Total carried to form of tender, including VAT at 16%';p['summary']=D['summary']
        return p
    P,FULLP=build('pub'),build('full')
    # thumbs and public copies
    def localize(proj,public):
        for d in [proj['cover']]+[x for v in proj['folders'].values() for x in v]:
            src=f'{SRC}/jobs/'+d['thumb'][4:]
            t=thumb(src,f"{TH}/{no}/{'pub' if public else 'full'}/{d['id']}.jpg")
            d['thumb']=(public_copy(t,f"img/{no}/th/{d['id']}.jpg") if public else 'src/TH/'+t[len(TH)+1:])
            if public:d['pages']=[public_copy(f'{SRC}/jobs/'+x[4:],f"img/{no}/"+x.split('/')[-1]) for x in d['pages']]
        if public:proj['image']=public_copy(f'{SRC}/jobs/'+proj['image'][4:],f"img/{no}/main.jpg")
        else:proj['image']=proj['cover']['thumb']
    localize(P,True);localize(FULLP,False)
    FULLP['image']=(FULLP['folders']['drawings'] or FULLP['folders']['takeoff'])[0]['pages'][0]
    pub.append(P)
    seal(P,FULLP,lambda s:(f'{TH}/'+s[7:]) if s.startswith('src/TH/') else f'{SRC}/jobs/'+s[4:],J['pw'],no)

pub.sort(key=lambda p:p['no'])
import copy
TPL=open(f'{HERE}/template.html').read()
def page(c,ps):return TPL.replace('/*DATA*/','const C='+json.dumps(c)+';\nconst FIELDS='+json.dumps(FIELDS)+';\nconst PROJECTS='+json.dumps(ps)+';')
public=[{k:v for k,v in p.items() if k!='lock'} for p in pub]
open(f'{OUT}/index.html','w').write(page({**CONTACT,'owner':False},public))
if PW:
    own=json.loads(re.sub(r'"img/','"../img/',json.dumps(pub)))
    os.makedirs(f'{OUT}/owner',exist_ok=True)
    h=page({**CONTACT,'owner':True},own).replace('<meta name="referrer"','<meta name="robots" content="noindex,nofollow">\n<meta name="referrer"',1)
    open(f'{OUT}/owner/index.html','w').write(h)
open(f'{OUT}/robots.txt','w').write('User-agent: *\nDisallow: /clients/\nDisallow: /owner/\n')
open(f'{OUT}/_headers','w').write('/clients/*\n  X-Robots-Tag: noindex, nofollow\n/owner/*\n  X-Robots-Tag: noindex, nofollow\n')
open(f'{OUT}/404.html','w').write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title></head><body style="font:18px/1.5 system-ui,sans-serif;max-width:560px;margin:80px auto;padding:0 20px"><h1>Page not found</h1><p><a href="/">Go to the home page</a></p></body></html>')
print('projects:',[p['no'] for p in pub])
