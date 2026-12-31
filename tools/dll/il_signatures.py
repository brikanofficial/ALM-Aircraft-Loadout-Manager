#!/usr/bin/env python3
"""Method signatures of a .NET assembly without a decompiler (pure Python; uses il_summary.Asm).
usage: il_signatures.py make <assembly.dll> <out.json.gz> [version]
       il_signatures.py diff <old.json.gz> <new.json.gz>      (prints methods whose parameter or return types changed, and names that disappeared)
il_summary.py hashes method bodies but does not record parameters, so a method that only gained or lost a parameter shows up
there as "changed" at best. Code that patches game methods (Harmony) breaks on exactly these, so keep one signature file per
game build next to the il_summary file. Names are normalised like il_summary (compiler-generated numbers replaced by N)."""
import sys,os,json,gzip,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from il_summary import Asm,norm_name
def make(path,out,version=''):
    a=Asm(path); sigs=collections.defaultdict(list)
    for i,row in enumerate(a.T[6],1):
        name=norm_name(a.mdef(i)); b=a.blob(row[4]); p=1
        def cint(p):
            x=b[p]
            if x&0x80==0: return x,p+1
            if x&0xC0==0x80: return ((x&0x3F)<<8)|b[p+1],p+2
            return ((x&0x1F)<<24)|(b[p+1]<<16)|(b[p+2]<<8)|b[p+3],p+4
        if b[0]&0x10: _,p=cint(p)          # generic parameter count
        n,p=cint(p)
        try:
            ret,p=a.sig_type(b,p); ps=[]
            for _ in range(n):
                t,p=a.sig_type(b,p); ps.append(t)
            sig=f"{ret} ({', '.join(ps)})"
        except Exception:
            sig=f"? ({n} parameters)"
        sigs[name].append(sig)
    with gzip.open(out,'wt',encoding='utf-8') as f: json.dump({'version':version,'signatures':sigs},f,separators=(',',':'))
    print(len(sigs),'method names')
def diff(a,b):
    A=json.load(gzip.open(a,'rt',encoding='utf-8')); B=json.load(gzip.open(b,'rt',encoding='utf-8')); sa,sb=A['signatures'],B['signatures']
    print(f"# {A.get('version')} -> {B.get('version')}")
    skip=lambda k: 'DisplayClass' in k or '<>c' in k or 'BurstDirectCall' in k or '>d__' in k
    for k in sorted(set(sa)&set(sb)):
        if not skip(k) and sorted(sa[k])!=sorted(sb[k]): print(f'~ {k}\n    old: {sa[k]}\n    new: {sb[k]}')
    for k in sorted(set(sa)-set(sb)):
        if not skip(k): print(f'- {k}  {sa[k]}')
if __name__=='__main__':
    if len(sys.argv)>=4 and sys.argv[1]=='make': make(*sys.argv[2:5])
    elif len(sys.argv)==4 and sys.argv[1]=='diff': diff(sys.argv[2],sys.argv[3])
    else: print(__doc__)
