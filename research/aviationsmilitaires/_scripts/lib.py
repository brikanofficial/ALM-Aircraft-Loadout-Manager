import threading,os,re,json,time,hashlib,csv,urllib.request,urllib.parse,collections,html as H
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
ALM=os.path.abspath(os.path.join(ROOT,'..','..'))
CACHE=os.path.join(ROOT,'_cache')
BASE='https://aviationsmilitaires.net'
_last=[0];_lk=threading.Lock()
def get(url):
    if url.startswith('/'): url=BASE+url
    p=os.path.join(CACHE,hashlib.md5(url.encode()).hexdigest()+'.html')
    if os.path.exists(p) and os.path.getsize(p)>0: return open(p,encoding='utf-8').read(),False
    with _lk:
        w=1.0-(time.time()-_last[0])
        if w>0: time.sleep(w)
        _last[0]=time.time()
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    try: h=urllib.request.urlopen(req,timeout=15).read().decode('utf-8','replace')
    except Exception as e: h='<!--ERR %s-->'%e; return h,True
    open(p,'w',encoding='utf-8').write(h)
    return h,True
def search(q):
    h,_=get(BASE+'/v3/search/results/?pattern='+urllib.parse.quote(q))
    out=[];seen=set()
    for m in re.finditer(r'<a[^>]*href="(/v3/kb/aircraft/show/[^"]+)"[^>]*>(.*?)</a>',h,re.S):
        if m.group(1) in seen: continue
        seen.add(m.group(1)); out.append([m.group(1),H.unescape(re.sub(r'<[^>]+>','',m.group(2))).strip()])
    return out
def text(h):
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S)
    t=re.sub(r'<[^>]+>','\n',t);t=H.unescape(t).replace('\xa0',' ').replace(' ',' ')
    return [l.strip() for l in t.split('\n') if l.strip()]
def num(s):
    m=re.search(r'([\d][\d ]*(?:[.,]\d+)?)\s*(kg|t)\b',s)
    if not m: return None
    v=float(m.group(1).replace(' ','').replace(',','.'))
    return round(v*(1000 if m.group(2)=='t' else 1))
def parse(h):
    L=text(h)
    d={'title':'','mtow':None,'empty':None,'load':None,'hp':None,'arm_fr':[]}
    m=re.search(r'<title>(.*?)</title>',h,re.S); d['title']=H.unescape(m.group(1)).strip() if m else ''
    def val(label,start=0,end=None):
        for i in range(start,end or len(L)):
            if L[i]==label or L[i].startswith(label+' :'):
                s=L[i]+' '+(L[i+1] if i+1<len(L) else '')
                return s
        return None
    try: c=L.index('Caractéristiques')
    except ValueError: c=0
    try: a=L.index('Armement',c)
    except ValueError: a=None
    try: e=next(i for i in range(a or c,len(L)) if L[i].startswith('Sur le forum'))
    except StopIteration: e=len(L)
    s=val('Masse maxi au décollage',c,a or e); d['mtow']=num(s.split(':',1)[-1]) if s else None
    s=val('Masse à vide',c,a or e); d['empty']=num(s.split(':',1)[-1]) if s else None
    if a:
        d['arm_fr']=L[a+1:e]
        arm=L[a+1:e]
        for i,l in enumerate(arm):
            if l.startswith("Nombre de points d'emport"):
                m=re.search(r':\s*(\d+)',l+' '+arm[i+1]); d['hp']=int(m.group(1)) if m else None
            if l.startswith('Charge militaire'):
                d['load']=num((l+' '+arm[i+1]).split(':',1)[-1])
    d['has_spec']=a is not None or d['mtow'] is not None
    return d
