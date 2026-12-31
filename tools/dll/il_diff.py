#!/usr/bin/env python3
"""Compare two il_summary.py outputs (and optionally their --listing dirs).
usage: il_diff.py <old.json.gz> <new.json.gz> <outdir> [<old_listing_dir> <new_listing_dir>]
Writes <outdir>/il_diff_report.txt (types/fields/attribute-bound keys/methods added, removed, changed, with the
string literals and ini reads that appeared or disappeared) and, when listings are given,
<outdir>/methods/<Type>.diff with a unified diff of the normalised IL of every changed method."""
import sys,gzip,json,os,re,difflib,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from il_summary import norm_name
def load(p): return json.load(gzip.open(p,'rt',encoding='utf-8'))
def group(k): return re.sub(r'#\d+$','',k)
def blocks(d,t):
    p=os.path.join(d,re.sub(r'[^\w\.\-]','_',t)[:150]+'.il'); out=collections.OrderedDict()
    if not os.path.exists(p): return out
    cur=None
    for l in open(p,encoding='utf-8'):
        l=l.rstrip('\n')
        if l.startswith('### '): cur=l[4:]; out[cur]=[]
        elif cur is not None: out[cur].append(l)
    return out
MASK=re.compile(r'^(\s+(?:ldloc|stloc|ldloca))(?:\.s|\.\d)?(?: \d+)?$')
def mask(ls): return [MASK.sub(r'\1',l) for l in ls]
def main(o,n,out,lo=None,ln=None):
    A=load(o); B=load(n); ta,tb=A['types'],B['types']; os.makedirs(out,exist_ok=True)
    R=[f"old {A['sha256']}",f"new {B['sha256']}",'']
    add=sorted(set(tb)-set(ta)); rem=sorted(set(ta)-set(tb))
    R.append(f'== top-level types: {len(ta)} -> {len(tb)}; added {len(add)}, removed {len(rem)}')
    for t in add: R.append(f'  + {t}  ({len(tb[t]["methods"])} methods, fields: {", ".join(tb[t]["fields"][:40])})')
    for t in rem: R.append(f'  - {t}')
    stats=collections.Counter(); changed_types=[]
    body=[]
    for t in sorted(set(ta)&set(tb)):
        x,y=ta[t],tb[t]; L=[]
        fa=collections.Counter(norm_name(f) for f in x['fields']); fb=collections.Counter(norm_name(f) for f in y['fields'])
        for f in sorted((fb-fa)): L.append(f'  + field {f}')
        for f in sorted((fa-fb)): L.append(f'  - field {f}')
        aa={json.dumps(z) for z in x['attrs']}; ab={json.dumps(z) for z in y['attrs']}
        for z in sorted(ab-aa): L.append(f'  + attr {z}')
        for z in sorted(aa-ab): L.append(f'  - attr {z}')
        ga=collections.defaultdict(list); gb=collections.defaultdict(list)
        for k,v in x['methods'].items(): ga[group(k)].append(v)
        for k,v in y['methods'].items(): gb[group(k)].append(v)
        chg=[]
        for g in sorted(set(ga)|set(gb)):
            ha=collections.Counter(v['h'] for v in ga.get(g,[])); hb=collections.Counter(v['h'] for v in gb.get(g,[]))
            if ha==hb: continue
            olds=[v for v in ga.get(g,[]) if v['h'] not in hb]; news=[v for v in gb.get(g,[]) if v['h'] not in ha]
            if not ga.get(g): kind='+ method'; stats['methods added']+=len(news)
            elif not gb.get(g): kind='- method'; stats['methods removed']+=len(olds)
            else: kind='~ method'; stats['methods changed']+=max(len(olds),len(news),1)
            sa=collections.Counter(s for v in olds for s in v['strings']); sb=collections.Counter(s for v in news for s in v['strings'])
            ra=collections.Counter(json.dumps(r,ensure_ascii=False) for v in olds for r in v['reads']); rb=collections.Counter(json.dumps(r,ensure_ascii=False) for v in news for r in v['reads'])
            sz=f"size {sum(v['size'] for v in olds)} -> {sum(v['size'] for v in news)}"
            L.append(f'  {kind} {g}  [{sz}]')
            if kind=='- method': 
                if sa: L.append('      had strings: '+', '.join(json.dumps(s,ensure_ascii=False) for s in list(sa)[:30]))
                continue
            for s in (sb-sa): L.append('      + str '+json.dumps(s,ensure_ascii=False)[:200])
            for s in (sa-sb): L.append('      - str '+json.dumps(s,ensure_ascii=False)[:200])
            for r in (rb-ra): L.append('      + read '+r[:200])
            for r in (ra-rb): L.append('      - read '+r[:200])
            chg.append(g)
        if L:
            body.append(f'\n== {t}'); body+=L; changed_types.append(t)
            if lo and ln and chg:
                bo,bn=blocks(lo,t),blocks(ln,t); D=[]
                go=collections.defaultdict(list); gn=collections.defaultdict(list)
                for k,v in bo.items(): go[group(k)].append(v)
                for k,v in bn.items(): gn[group(k)].append(v)
                for g in chg:
                    oa=[mask(v) for v in go.get(g,[])]; nb=[mask(v) for v in gn.get(g,[])]
                    same=[v for v in oa if v in nb]
                    for v in same:
                        if v in oa and v in nb: oa.remove(v); nb.remove(v)
                    for i in range(max(len(oa),len(nb))):
                        u=list(difflib.unified_diff(oa[i] if i<len(oa) else [],nb[i] if i<len(nb) else [],'old','new',n=4,lineterm=''))
                        D.append(f'######## {g}'+(f' (#{i+1})' if max(len(oa),len(nb))>1 else '')); D+=u[2:]
                os.makedirs(os.path.join(out,'methods'),exist_ok=True)
                open(os.path.join(out,'methods',re.sub(r'[^\w\.\-]','_',t)[:150]+'.diff'),'w',encoding='utf-8').write('\n'.join(D)+'\n')
    R.append(f'== existing types with any change: {len(changed_types)}; '+', '.join(f'{k} {v}' for k,v in stats.items()))
    R+=body
    open(os.path.join(out,'il_diff_report.txt'),'w',encoding='utf-8').write('\n'.join(R)+'\n')
    print('\n'.join(R[:4+len(add)+len(rem)+1]))
if __name__=='__main__': main(*sys.argv[1:])
