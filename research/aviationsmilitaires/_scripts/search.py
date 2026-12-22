import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
def queries(name):
    base=re.sub(r'\(.*?\)','',name).strip()
    segs=[s.strip() for s in re.split(r'\s+/\s+|,',base) if s.strip()]
    inner=re.findall(r'\((.*?)\)',name)
    qs=[]
    def add(q):
        q=q.strip()
        if q and q not in qs and len(q)>2: qs.append(q)
    add(base)
    for s in segs: add(s)
    for s in segs:
        t=s.split()[0]
        add(t); add(t.replace('-','').replace('.',''))
    for i in inner:
        if re.search(r'\d',i) and not re.search(r'fictional|game|never|user|ex-',i,re.I): add(re.split(r'[,;]',i)[0])
    return qs[:6]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    V=json.load(open(ROOT+'/variants.json'))
    P=ROOT+'/searches.json'
    S=json.load(open(P)) if os.path.exists(P) else {}
    todo=[]
    for v in V:
        for q in queries(v['variant']):
            if q not in S and q not in todo: todo.append(q)
    print('todo',len(todo))
    t0=time.time()
    def run(q):
        if time.time()-t0>100000: return
        S[q]=search(q)
    with ThreadPoolExecutor(8) as ex: list(ex.map(run,todo))
    json.dump(S,open(P,'w'),indent=0,ensure_ascii=False)
    print('done',len(S))
