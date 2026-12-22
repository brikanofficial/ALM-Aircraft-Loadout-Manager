import json,re,sys
sys.path.insert(0,'/'.join(__file__.split('/')[:-1]))
from qterms import Q
V=json.load(open('variants.json'))
idx=[]
for l in open('index_wayback.txt'):
    m=re.search(r'/show/(\d+)/(.+?)\s*$',l.strip())
    if m: idx.append((m.group(1),m.group(2)))
def cands(i):
    out={}
    for t in Q[i]:
        t=t.lower()
        for id_,s in idx:
            n=s.replace('-','')
            k=n.find(t)
            if k<0: continue
            nxt=n[k+len(t):k+len(t)+1]
            if t[-1].isdigit() and nxt.isdigit(): continue
            if k>0 and t[0].isdigit() and n[k-1].isdigit(): continue
            out[id_]=s
    return out
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for i in range(a,b):
        c=cands(i)
        items=sorted(c.items(),key=lambda x:len(x[1]))[:10]
        print(i,V[i]['variant'],'(%d)'%len(c),'; '.join('%s:%s'%x for x in items))
