import os,re,sys,time,urllib.request
sys.path.insert(0,os.path.dirname(__file__))
from picks import P
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'));C=os.path.join(ROOT,'_cache')
idx={}
for l in open(os.path.join(ROOT,'index_wayback.txt')):
    m=re.search(r'/show/(\d+)/(.+?)\s*$',l.strip())
    if m: idx[int(m.group(1))]=l.strip()
order=[]
for k in sorted(P):
    for i in P[k][0]+P[k][1]:
        if i not in order: order.append(i)
for i in extra if False else []: pass
def fetch_all(ids,deadline):
    last=0;retry=[]
    ids=list(ids)
    for i in ids+[]:
        ok=os.path.join(C,'wb_%d.html'%i);fl=os.path.join(C,'wb_%d.fail'%i)
        if os.path.exists(ok) or os.path.exists(fl): continue
        if time.time()>deadline: return 'deadline'
        w=3.0-(time.time()-last)
        if w>0: time.sleep(w)
        last=time.time()
        url='https://web.archive.org/web/2026id_/'+idx[i]
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40)
            h=r.read().decode('utf-8','replace');open(ok,'w',encoding='utf-8').write(h)
            print('ok',i,len(h),flush=True)
        except Exception as e:
            code=getattr(e,'code',None)
            print('FAIL',i,e,flush=True)
            if code==429:
                if time.time()+70>deadline: return 'rate-limited'
                time.sleep(65); last=time.time(); retry.append(i); continue
            if code in (404,403,410): open(fl,'w').write(str(e))
    return 'done'
if __name__=='__main__':
    ids=order
    if len(sys.argv)>1: ids=[int(x) for x in sys.argv[1:]]
    print(fetch_all(ids,time.time()+float(os.environ.get("DL","150"))))
