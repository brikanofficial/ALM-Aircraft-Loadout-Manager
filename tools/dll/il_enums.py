#!/usr/bin/env python3
"""Enum members of a .NET assembly without a decompiler (pure Python; uses il_summary.Asm).
usage: il_enums.py make <assembly.dll> <out.json.gz> [version]
       il_enums.py diff <old.json.gz> <new.json.gz>      (prints enum types added or removed and members added, removed or renumbered)
       il_enums.py check <enums.json> <build.json.gz>    (compares a list of enums you keep yourself with one build)
Member names are in declaration order, values are the constants stored in the metadata (Constant table), so this is exact
and needs no confirmation in decompiled source. il_summary.py lists enum members as fields but not their values.
Nested enums are written with '.' (metadata name `Namespace.Outer/Inner`).
<enums.json> is {"Namespace.Enum": [entries]}; an entry is either a plain name (value = position in the list, from 0) or "Name = value"."""
import sys,os,json,gzip,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from il_summary import Asm
FMT={2:'<?',3:'<H',4:'<b',5:'<B',6:'<h',7:'<H',8:'<i',9:'<I',0xA:'<q',0xB:'<Q'}
def read(path):
    a=Asm(path); T=a.T; const={}
    for typ,par,val in T[0xB]:                       # HasConstant coded index: tag 0 = Field
        if par&3==0: const[par>>2]=(typ&0xFF,a.blob(val))
    nt=len(T[2]); out={}
    for i in range(nt):
        if a.tdr(T[2][i][3])!='System.Enum': continue
        f0=T[2][i][4]; f1=T[2][i+1][4] if i+1<nt else a.rows[4]+1; mem=[]
        for f in range(f0,f1):
            flags,name,_=T[4][f-1]
            if not flags&0x40: continue              # literal fields only; skips value__
            typ,b=const[f]; mem.append([a.s(name),struct.unpack(FMT[typ],b[:struct.calcsize(FMT[typ])])[0]])
        out[a.tname[i+1].replace('/','.')]=mem
    return out
def make(path,out,version=''):
    e=read(path)
    with gzip.open(out,'wt',encoding='utf-8') as f: json.dump({'version':version,'enums':e},f,separators=(',',':'))
    print(len(e),'enums')
def load(p): return json.load(gzip.open(p,'rt',encoding='utf-8'))
def diff(a,b):
    A=load(a); B=load(b); ea,eb=A['enums'],B['enums']; n=0
    print(f"# {A.get('version')} -> {B.get('version')}")
    for k in sorted(set(eb)-set(ea)): n+=1; print(f'+ {k}  {eb[k]}')
    for k in sorted(set(ea)-set(eb)): n+=1; print(f'- {k}  {ea[k]}')
    for k in sorted(set(ea)&set(eb)):
        if ea[k]==eb[k]: continue
        n+=1; o=dict(map(tuple,ea[k])); w=dict(map(tuple,eb[k])); print(f'~ {k}')
        for x in w:
            if x not in o: print(f'    + {x} = {w[x]}')
            elif o[x]!=w[x]: print(f'    ~ {x}: {o[x]} -> {w[x]}')
        for x in o:
            if x not in w: print(f'    - {x} = {o[x]}')
        if [x for x,_ in ea[k] if x in w]!=[x for x,_ in eb[k] if x in o]: print('    (declaration order changed)')
    print(f'# {n} enum types differ ({len(ea)} -> {len(eb)} enums)')
def check(ref,b):
    R=json.load(open(ref,encoding='utf-8')); B=load(b); eb=B['enums']; bad=0
    print(f"# {os.path.basename(ref)} against {B.get('version')}")
    for k,v in R.items():
        if k not in eb: bad+=1; print(f'- {k}: not in this build'); continue
        want=[]
        for i,x in enumerate(v):
            if ' = ' in x: nm,val=x.split(' = '); want.append([nm,int(val,0)])
            else: want.append([x,i])
        if want!=eb[k]: bad+=1; print(f'~ {k}\n    enums.json: {want}\n    build     : {eb[k]}')
    print(f'# {len(R)} enums checked, {bad} differ')
if __name__=='__main__':
    if len(sys.argv)>=4 and sys.argv[1]=='make': make(*sys.argv[2:5])
    elif len(sys.argv)==4 and sys.argv[1]=='diff': diff(sys.argv[2],sys.argv[3])
    elif len(sys.argv)==4 and sys.argv[1]=='check': check(sys.argv[2],sys.argv[3])
    else: print(__doc__)
