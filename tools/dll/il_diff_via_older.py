#!/usr/bin/env python3
"""Instruction-level method diffs for an update whose OLD dll is no longer at hand.
usage: il_diff_via_older.py <older.json.gz> <old.json.gz> <new.json.gz> <older_listing_dir> <new_listing_dir> <outdir> [<older version label>]
<old> is the il_summary of the build being replaced (no dll, no listing); <older> is an earlier build whose dll or listing
still exists. For every method that changed between <old> and <new>: if an <older> body has the same IL hash as the <old>
body, that listing block IS the old body and the diff is exact. Otherwise the old body is not available; the diff is then
shown against the <older> body and says so in its header (it also contains what the previous update changed).
Writes <outdir>/methods/<Type>.diff in the same layout as il_diff.py and prints a count of exact / inexact / new bodies.
Not needed when a listing (il_summary.py --listing) of the old build was kept: use il_diff.py with both listings then."""
import sys,gzip,json,os,re,difflib,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def load(p): return json.load(gzip.open(p,'rt',encoding='utf-8'))
def group(k): return re.sub(r'#\d+$','',k)
MASK=re.compile(r'^(\s+(?:ldloc|stloc|ldloca))(?:\.s|\.\d)?(?: \d+)?$')
def mask(ls): return [MASK.sub(r'\1',l) for l in ls]
def blocks(d,t):
    """listing blocks of type t keyed like the summary: Name, Name#2, Name#3 ... in file order"""
    p=os.path.join(d,re.sub(r'[^\w\.\-]','_',t)[:150]+'.il'); out=collections.OrderedDict(); seen=collections.Counter()
    if not os.path.exists(p): return out
    cur=None
    for l in open(p,encoding='utf-8'):
        l=l.rstrip('\n')
        if l.startswith('### '):
            n=l[4:]; seen[n]+=1; cur=n if seen[n]==1 else f'{n}#{seen[n]}'; out[cur]=[]
        elif cur is not None: out[cur].append(l)
    return out
def main(older,old,new,lolder,lnew,out,label=None):
    Z=load(older); A=load(old); B=load(new); stats=collections.Counter()
    vz=label or Z.get('version') or os.path.basename(older); os.makedirs(os.path.join(out,'methods'),exist_ok=True)
    for t in sorted(set(A['types'])&set(B['types'])):
        x,y=A['types'][t],B['types'][t]; z=Z['types'].get(t,{'methods':{}})
        ga=collections.defaultdict(list); gb=collections.defaultdict(list); gz=collections.defaultdict(list)
        for k,v in x['methods'].items(): ga[group(k)].append((k,v))
        for k,v in y['methods'].items(): gb[group(k)].append((k,v))
        for k,v in z['methods'].items(): gz[group(k)].append((k,v))
        chg=[g for g in sorted(set(ga)|set(gb)) if collections.Counter(v['h'] for _,v in ga.get(g,[]))!=collections.Counter(v['h'] for _,v in gb.get(g,[]))]
        if not chg: continue
        bz,bn=blocks(lolder,t),blocks(lnew,t); D=[]
        for g in chg:
            hb=collections.Counter(v['h'] for _,v in gb.get(g,[])); ha=collections.Counter(v['h'] for _,v in ga.get(g,[]))
            olds=[(k,v) for k,v in ga.get(g,[]) if v['h'] not in hb]; news=[(k,v) for k,v in gb.get(g,[]) if v['h'] not in ha]
            zbyh=collections.defaultdict(list)
            for k,v in gz.get(g,[]): zbyh[v['h']].append(k)
            pairs=[]
            for i in range(max(len(olds),len(news))):
                o=olds[i] if i<len(olds) else None; n=news[i] if i<len(news) else None
                if o is None: note='new method'; ob=[]; stats['new bodies']+=1
                elif zbyh.get(o[1]['h']):
                    ob=mask(bz.get(zbyh[o[1]['h']][0],[])); note='old body exact'; stats['exact']+=1
                else:
                    cand=[k for k,_ in gz.get(g,[])]
                    if cand:
                        ob=mask(bz.get(cand[min(i,len(cand)-1)],[])); note=f'OLD BODY NOT AVAILABLE (it changed in the previous update too): left side is the {vz} body'; stats['inexact']+=1
                    else:
                        ob=[]; note='OLD BODY NOT AVAILABLE (method was added by the previous update): whole new body shown'; stats['inexact']+=1
                nb=mask(bn.get(n[0],[])) if n else []
                if n is None: note='method removed'+('' if 'exact' in note else ' ('+note+')'); stats['removed bodies']+=1
                u=list(difflib.unified_diff(ob,nb,'old','new',n=4,lineterm=''))
                D.append(f'######## {g}'+(f' (#{i+1})' if max(len(olds),len(news))>1 else '')+f'   [{note}]'); D+=u[2:]
        open(os.path.join(out,'methods',re.sub(r'[^\w\.\-]','_',t)[:150]+'.diff'),'w',encoding='utf-8').write('\n'.join(D)+'\n')
    print(dict(stats))
if __name__=='__main__':
    if len(sys.argv)<7: print(__doc__)
    else: main(*sys.argv[1:8])
