#!/usr/bin/env python3
"""Print one method's IL with offsets and branch targets (il_summary.py listings leave the targets out).
usage: il_dump.py <assembly.dll> <Namespace.Type::Method>   (prints every overload / match)"""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from il_summary import Asm,NAME,OPS,TOK,FE,BR,u16,u32,norm_name
def dump(a,rva):
    d=a.d; o=a.off(rva); b0=d[o]
    if b0&3==2: size=b0>>2; p=o+1
    else: size=u32(d,o+4); p=o+(u16(d,o)>>12)*4
    s=p; end=p+size
    while p<end:
        at=p-s; op=d[p]; p+=1
        if op==0xFE:
            name,k=FE.get(d[p],('fe%02x'%d[p],0)); p+=1
            if k=='t': x=a.tok(u32(d,p)); p+=4
            elif k: x=str(int.from_bytes(d[p:p+k],'little')); p+=k
            else: x=''
        else:
            name=NAME.get(op,'op%02x'%op)
            if op in TOK: x=a.tok(u32(d,p)); p+=4
            elif op==0x45:
                n=u32(d,p); base=p+4+4*n-s; x=' '.join('IL_%04x'%(base+struct.unpack_from('<i',d,p+4+4*i)[0]) for i in range(n)); p+=4+4*n
            elif op in OPS:
                k=OPS[op]; raw=d[p:p+k]; p+=k
                if op in BR: x='IL_%04x'%(p-s+int.from_bytes(raw,'little',signed=True))
                elif op==0x22: x=repr(struct.unpack('<f',raw)[0])
                elif op==0x23: x=repr(struct.unpack('<d',raw)[0])
                else: x=str(int.from_bytes(raw,'little',signed=op in (0x1F,0x20,0x21)))
            else: x=''
        print('  IL_%04x  %s %s'%(at,name,x))
if __name__=='__main__':
    a=Asm(sys.argv[1]); want=sys.argv[2]
    for m in range(1,a.rows[6]+1):
        own=a.mowner[m]
        if own and a.T[6][m-1][0] and norm_name(a.tname[own]+'::'+a.s(a.T[6][m-1][3]))==want:
            print('###',want); dump(a,a.T[6][m-1][0])
