"""Render a job's final Complete PDFs into page images for the website.

usage: python3 tools/ingest_job.py <job.json> <out_dir>
job.json: {"no","full_pdf","public_pdf","redact":[words...]}
Writes <out_dir>/full/*.jpg, <out_dir>/pub/*.jpg (client details blacked out) and
<out_dir>/docs.json describing the sections found from the PDF bookmarks.
Abstract B (reference layout) is always left out.
"""
import json,os,re,subprocess,sys,html
import pypdf
from PIL import Image,ImageDraw
DPI=110
job=json.load(open(sys.argv[1]));OUT=sys.argv[2]

def outline(pdf):
    r=pypdf.PdfReader(pdf);n=len(r.pages);items=[]
    def walk(o,d):
        for x in o:
            if isinstance(x,list):walk(x,d+1)
            else:items.append((d,x.title.strip(),r.get_destination_page_number(x)+1))
    walk(r.outline,0)
    res=[]
    for i,(d,t,p) in enumerate(items):
        end=n
        for d2,t2,p2 in items[i+1:]:
            if d2<=d:end=p2-1;break
        res.append({'level':d,'title':t,'a':p,'b':end})
    return res,n

def sections(pdf):
    ol,n=outline(pdf);S={}
    def find(rx,level=None):
        for s in ol:
            if re.search(rx,s['title'],re.I) and (level is None or s['level']==level):return s
    bq=find(r'^Bills of Quantities',0);app=find(r'^Appendices$')
    S['bq']=(bq['a'],(app['a']-1) if app else bq['b'])
    for k,rx in [('queries',r'Queries'),('takeoff',r'Appendix .*Take-?off'),('abstract',r'Appendix .*Abstract(?!.*reference)'),
                 ('absB',r'Appendix .*Abstract.*reference'),('schedules',r'Appendix .*Schedules'),('rates',r'Appendix .*Rate build'),
                 ]:
        s=find(rx)
        if s:S[k]=(s['a'],s['b'])
    S['drawings']=[(s['title'].split(':',1)[-1].strip(),s['a'],s['b']) for s in ol if re.search(r'^Appendix .*drawing',s['title'],re.I)]
    return S,n

def render(pdf,dst,redact):
    os.makedirs(dst,exist_ok=True)
    subprocess.run(['pdftoppm','-r',str(DPI),'-jpeg','-jpegopt','quality=75',pdf,f'{dst}/p'],check=True)
    files=sorted(f for f in os.listdir(dst) if f.startswith('p-'))
    if not redact:return files
    bad={w.lower() for w in redact}
    x=subprocess.run(['pdftotext','-bbox',pdf,'-'],capture_output=True,text=True).stdout
    s=DPI/72;tot=0
    for i,pg in enumerate(re.split(r'<page ',x)[1:]):
        im=Image.open(f'{dst}/{files[i]}').convert('RGB');d=ImageDraw.Draw(im);hit=False
        for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',pg):
            w=html.unescape(m[5]).strip('|,;:().').lower()
            if w in bad or any(b in w for b in bad if len(b)>5):
                x0,y0,x1,y1=[float(v)*s for v in m.groups()[:4]];d.rectangle([x0-2,y0-1,x1+2,y1+1],fill=(40,40,38));hit=True;tot+=1
        if hit:im.save(f'{dst}/{files[i]}',quality=75)
    print(pdf.split('/')[-1],'redacted words:',tot)
    return files

def summary(pdf):
    ol,n=outline(pdf)
    sm=next((s for s in ol if s['title'].strip().lower()=='summary'),None)
    if not sm:return None,None
    t=subprocess.run(['pdftotext','-layout','-f',str(sm['a']),'-l',str(sm['b']),pdf,'-'],capture_output=True,text=True).stdout
    rows=[];total=None
    for line in t.splitlines():
        m=re.match(r'\s*(.+?)\s{2,}([\d,]+\.\d\d)\s*$',line)
        if not m:continue
        name,amt=m[1].strip(),float(m[2].replace(',',''))
        if re.match(r'(Preliminaries|Section |Prime cost|Provisional)',name,re.I):
            rows.append([re.sub(r'^Section ([A-Z]): ',r'\1. ',name).replace(' including profit and attendance',''),amt])
        if 'TOTAL CARRIED' in name.upper():total=m[2]
    return rows,total
out={}
for key,pdf,red in [('full',job['full_pdf'],[]),('pub',job['public_pdf'],job['redact'])]:
    S,n=sections(pdf);files=render(pdf,f'{OUT}/{key}',red)
    assert len(files)==n,(len(files),n)
    keep=[p for p in range(1,n+1) if not ('absB' in S and S['absB'][0]<=p<=S['absB'][1])]
    out[key]={'sections':S,'pages':n,'keep':keep,'files':files}
out['summary'],out['total']=summary(job['full_pdf'])
json.dump(out,open(f'{OUT}/docs.json','w'),indent=1)
print('ok',out['total'])
