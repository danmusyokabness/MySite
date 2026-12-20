"""Build the website into an output folder (normally site/).

usage: python3 tools/make_site.py <out_dir> <pw.json>
pw.json maps client code to password, e.g. {"kab": "...", "rui": "..."}. Never commit it.
The contact email shown on the site is read from the CONTACT_EMAIL environment variable.
Sources: $SRC/port (public, redacted) and $SRC/cl-<code> (full client versions).
"""
import json,os,re,shutil,hashlib,secrets,sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
SRC=os.environ.get('SRC','/mnt/project-files/portfolio-site/build')
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1];PW=json.load(open(sys.argv[2]));IT=310000

CONTACT={'name':'Duncan Wamwathi','phone':'0759 609 704','tel':'+254759609704','wa':'254759609704',
 'email':os.environ.get('CONTACT_EMAIL',''),'base':'Kenya',
 'intro':'Duncan Wamwathi. Measured work from drawings to tender: take-off, abstract, schedules and the bill of quantities, to SMM East Africa.'}
FIELDS=[{'id':'construction','name':'Construction and quantity surveying','short':'Construction'}]
CLIENT={'maisonette':('kab','2612-001'),'flats':('rui','2612-002')}
IMAGE={'maisonette':'img/a/drw-1.jpg','flats':'img/b/to-01.jpg'}
ORIG={'maisonette':'Proposed maisonette layouts (client name withheld)','flats':'Drawing 01, multi-dwelling development (flats), Ruiru',
      'kabage':'Proposed James Kabage Maisonette Layouts, Sajmax Home Design','ruiru':'Drawing 01, plans, sections and elevations, Ruiru flats'}

def projects(path):
    h=open(path).read();return json.loads(re.search(r'const PROJECTS=(\[.*?\]);\n',h,re.S).group(1))
def enc(key,data):
    iv=secrets.token_bytes(12);return iv+AESGCM(key).encrypt(iv,data,None)

shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)
shutil.copytree(f'{SRC}/port/img',f'{OUT}/img')
pub=sorted(projects(f'{SRC}/port/index.html'),key=lambda p:p['no'])
for p in pub:
    p['image']=IMAGE[p['id']];p['orig']=ORIG.get(p['id'],'')
    code,job=CLIENT[p['id']];full=projects(f'{SRC}/cl-{code}/index.html')[0];full['orig']=ORIG.get(full['id'],'')
    salt=secrets.token_hex(16);key=hashlib.pbkdf2_hmac('sha256',PW[code].encode(),salt.encode(),IT,32)
    d=f'clients/{job}/d/';os.makedirs(f'{OUT}/{d}');names={}
    def sub(m):
        s=m.group(1)
        if s not in names:
            n=d+hashlib.sha256((salt+s).encode()).hexdigest()[:20]+'.bin'
            open(f'{OUT}/{n}','wb').write(enc(key,open(f'{SRC}/cl-{code}/{s}','rb').read()));names[s]=n
        return '"'+names[s]+'"'
    blob=re.sub(r'"(img/[^"]+\.jpg)"',sub,json.dumps(full))
    assert '"img/' not in blob
    open(f'{OUT}/{d}data.bin','wb').write(enc(key,blob.encode()))
    p['lock']={'salt':salt,'it':IT,'dir':d}
    open(f'{OUT}/clients/{job}/index.html','w').write(f'<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Redirecting</title><meta http-equiv="refresh" content="0;url=/#p-{p["id"]}"><a href="/#p-{p["id"]}">Open the project</a>')
    print(job,len(names),'images encrypted')
data='const C='+json.dumps(CONTACT)+';\nconst FIELDS='+json.dumps(FIELDS)+';\nconst PROJECTS='+json.dumps(pub)+';'
open(f'{OUT}/index.html','w').write(open(f'{HERE}/template.html').read().replace('/*DATA*/',data))
open(f'{OUT}/robots.txt','w').write('User-agent: *\nDisallow: /clients/\n')
open(f'{OUT}/_headers','w').write('/clients/*\n  X-Robots-Tag: noindex, nofollow\n')
open(f'{OUT}/404.html','w').write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title></head><body style="font:18px/1.5 system-ui,sans-serif;max-width:560px;margin:80px auto;padding:0 20px"><h1>Page not found</h1><p><a href="/">Go to the home page</a></p></body></html>')
