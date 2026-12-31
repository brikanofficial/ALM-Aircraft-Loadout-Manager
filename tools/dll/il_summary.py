#!/usr/bin/env python3
"""IL-level summary of a .NET assembly without a decompiler (pure Python, no packages).
usage: il_summary.py <assembly.dll> <out.json.gz> [--listing <dir>]
Writes, per type: fields, attribute-bound members ([IniValue] etc.), and per method a hash of the
normalised IL (metadata tokens resolved to names, so the hash is stable across rebuilds), the code
size, the string literals in order, and the ini read calls with the literals/constants pushed just
before them. With --listing it also writes one normalised IL text file per top-level type
(used by il_diff.py to show what changed inside a method).
This is a disassembly aid for spotting what changed between two game builds. It is NOT a decompile:
anything read from it must be confirmed in decompiled source before it is stated as behaviour."""
import sys,struct,json,gzip,hashlib,os,re
u16=lambda d,o: struct.unpack_from('<H',d,o)[0]
u32=lambda d,o: struct.unpack_from('<I',d,o)[0]
class Asm:
    def __init__(self,path):
        d=self.d=open(path,'rb').read()
        pe=u32(d,0x3C); nsec=u16(d,pe+6); optsz=u16(d,pe+20); opt=pe+24; magic=u16(d,opt)
        dd=opt+(96 if magic==0x10b else 112)
        self.secs=[]
        so=opt+optsz
        for i in range(nsec):
            o=so+40*i; self.secs.append((u32(d,o+12),u32(d,o+8),u32(d,o+16),u32(d,o+20)))
        cli=self.off(u32(d,dd+14*8)); md=self.off(u32(d,cli+8)); self.md=md
        assert d[md:md+4]==b'BSJB'
        vl=u32(d,md+12); p=md+16+vl; ns=u16(d,p+2); p+=4; self.streams={}
        for i in range(ns):
            o,s=u32(d,p),u32(d,p+4); p+=8; e=d.index(b'\0',p); name=d[p:e].decode(); p=(e+4)&~3
            self.streams[name]=(md+o,s)
        self.S=self.streams['#Strings'][0]; self.US=self.streams['#US']; self.B=self.streams['#Blob'][0]
        self._tables()
    def off(self,rva):
        for va,vs,rs,ptr in self.secs:
            if va<=rva<va+max(vs,rs): return rva-va+ptr
        raise ValueError(hex(rva))
    def s(self,i):
        o=self.S+i; e=self.d.index(b'\0',o); return self.d[o:e].decode('utf-8','replace')
    def clen(self,o):
        d=self.d; b=d[o]
        if b&0x80==0: return b,o+1
        if b&0xC0==0x80: return ((b&0x3F)<<8)|d[o+1],o+2
        return ((b&0x1F)<<24)|(d[o+1]<<16)|(d[o+2]<<8)|d[o+3],o+4
    def blob(self,i):
        n,o=self.clen(self.B+i); return self.d[o:o+n]
    def us(self,i):
        n,o=self.clen(self.US[0]+i)
        return self.d[o:o+max(n-1,0)].decode('utf-16-le','replace')
    def _tables(self):
        d=self.d; t=self.streams.get('#~') or self.streams['#-']; o=t[0]
        hs=d[o+6]; valid=struct.unpack_from('<Q',d,o+8)[0]; p=o+24; rows=[0]*64
        for i in range(64):
            if valid>>i&1: rows[i]=u32(d,p); p+=4
        self.rows=rows
        S=4 if hs&1 else 2; G=4 if hs&2 else 2; Bz=4 if hs&4 else 2
        idx=lambda t: 4 if rows[t]>0xFFFF else 2
        def coded(tabs,bits): return 4 if max(rows[t] for t in tabs if t>=0)>=(1<<(16-bits)) else 2
        TDR=coded([2,1,0x1B],2); HC=coded([4,8,0x17],2)
        HCA=coded([6,4,1,2,8,9,0xA,0,0xE,0x17,0x14,0x11,0x1A,0x1B,0x20,0x23,0x26,0x27,0x28,0x2A,0x2C,0x2B],5)
        HFM=coded([4,8],1); HDS=coded([2,6,0x20],2); MRP=coded([2,1,0x1A,6,0x1B],3); HSem=coded([0x14,0x17],1)
        MDR=coded([6,0xA],1); MF=coded([4,6],1); IMP=coded([0x26,0x23,0x27],2); CAT=coded([6,0xA],3); RS=coded([0,0x1A,0x23,1],2); TMD=coded([2,6],1)
        sch={0:[2,S,G,G,G],1:[RS,S,S],2:[4,S,S,TDR,idx(4),idx(6)],3:[idx(4)],4:[2,S,Bz],5:[idx(6)],6:[4,2,2,S,Bz,idx(8)],7:[idx(8)],8:[2,2,S],
             9:[idx(2),TDR],0xA:[MRP,S,Bz],0xB:[2,HC,Bz],0xC:[HCA,CAT,Bz],0xD:[HFM,Bz],0xE:[2,HDS,Bz],0xF:[2,4,idx(2)],0x10:[4,idx(4)],0x11:[Bz],
             0x12:[idx(2),idx(0x14)],0x13:[idx(0x14)],0x14:[2,S,TDR],0x15:[idx(2),idx(0x17)],0x16:[idx(0x17)],0x17:[2,S,Bz],0x18:[2,idx(6),HSem],
             0x19:[idx(2),MDR,MDR],0x1A:[S],0x1B:[Bz],0x1C:[2,MF,S,idx(0x1A)],0x1D:[4,idx(4)],0x1E:[4,4],0x1F:[4],0x20:[4,2,2,2,2,4,Bz,S,S],
             0x21:[4],0x22:[4,4,4],0x23:[2,2,2,2,4,Bz,S,S,Bz],0x24:[4,idx(0x23)],0x25:[4,4,4,idx(0x23)],0x26:[4,S,Bz],0x27:[4,4,S,S,IMP],
             0x28:[4,4,S,IMP],0x29:[idx(2),idx(2)],0x2A:[2,2,TMD,S],0x2B:[MDR,Bz],0x2C:[idx(0x2A),TDR]}
        self.T={}
        for i in range(64):
            if not rows[i]: continue
            cols=sch[i]; rs=sum(cols); fmt='<'+''.join({2:'H',4:'I'}[c] for c in cols)
            self.T[i]=[struct.unpack_from(fmt,d,p+r*rs) for r in range(rows[i])]; p+=rs*rows[i]
        T=self.T
        # type names
        enc={n:e for n,e in T.get(0x29,[])}
        raw=[(self.s(r[2])+'.' if r[2] else '')+self.s(r[1]) for r in T[2]]
        def full(i,depth=0):
            if i in enc and depth<8: return full(enc[i],depth+1)+'/'+self.s(T[2][i-1][1])
            return raw[i-1]
        self.tname=[None]+[full(i+1) for i in range(len(raw))]
        self.top=[None]+[self.tname[i].split('/')[0] for i in range(1,len(raw)+1)]
        self.trname=[None]+[(self.s(r[2])+'.' if r[2] else '')+self.s(r[1]) for r in T.get(1,[])]
        # owners
        nt=len(T[2]); self.mowner=[0]*(rows[6]+2); self.fowner=[0]*(rows[4]+2)
        for i in range(nt):
            f0,m0=T[2][i][4],T[2][i][5]; f1=T[2][i+1][4] if i+1<nt else rows[4]+1; m1=T[2][i+1][5] if i+1<nt else rows[6]+1
            for f in range(f0,f1): self.fowner[f]=i+1
            for m in range(m0,m1): self.mowner[m]=i+1
    # ---- signatures / tokens
    def tdr(self,v):
        tag,i=v&3,v>>2
        if i==0: return 'null'
        return self.tname[i] if tag==0 else self.trname[i] if tag==1 else self.typespec(i)
    def typespec(self,i):
        try: return self.sig_type(self.blob(self.T[0x1B][i-1][0]),0)[0]
        except Exception: return 'typespec'
    def sig_type(self,b,p):
        e=b[p]; p+=1
        prim={1:'void',2:'bool',3:'char',4:'i1',5:'u1',6:'i2',7:'u2',8:'i4',9:'u4',0xA:'i8',0xB:'u8',0xC:'r4',0xD:'r8',0xE:'string',0x16:'typedref',0x18:'nint',0x19:'nuint',0x1C:'object'}
        def cint(p):
            x=b[p]
            if x&0x80==0: return x,p+1
            if x&0xC0==0x80: return ((x&0x3F)<<8)|b[p+1],p+2
            return ((x&0x1F)<<24)|(b[p+1]<<16)|(b[p+2]<<8)|b[p+3],p+4
        if e in prim: return prim[e],p
        if e in (0x11,0x12): v,p=cint(p); return self.tdr(v),p
        if e in (0x13,0x1E): v,p=cint(p); return ('!' if e==0x13 else '!!')+str(v),p
        if e==0x1D: t,p=self.sig_type(b,p); return t+'[]',p
        if e==0x0F: t,p=self.sig_type(b,p); return t+'*',p
        if e==0x10: t,p=self.sig_type(b,p); return t+'&',p
        if e in (0x1F,0x20): v,p=cint(p); return self.sig_type(b,p)
        if e==0x15:
            p+=1; v,p=cint(p); n,p=cint(p); a=[]
            for _ in range(n): t,p=self.sig_type(b,p); a.append(t)
            return self.tdr(v)+'<'+','.join(a)+'>',p
        if e==0x14:
            t,p=self.sig_type(b,p); r,p=cint(p); n,p=cint(p)
            for _ in range(n): _,p=cint(p)
            n,p=cint(p)
            for _ in range(n): _,p=cint(p)
            return t+'[%d]'%r,p
        raise ValueError(e)
    def mref(self,i):
        cls,name,_=self.T[0xA][i-1]; tag,j=cls&7,cls>>3
        par=self.tname[j] if tag==0 else self.trname[j] if tag==1 else self.typespec(j) if tag==4 else self.mdef(j) if tag==3 else 'moduleref'
        return par+'::'+self.s(name)
    def mdef(self,i): return self.tname[self.mowner[i]]+'::'+self.s(self.T[6][i-1][3])
    def tok(self,t):
        r=self._tok(t)
        return r if t>>24==0x70 else norm_name(r)
    def _tok(self,t):
        tab,i=t>>24,t&0xFFFFFF
        try:
            if tab==0x70: return json.dumps(self.us(i),ensure_ascii=False)
            if tab==6: return self.mdef(i)
            if tab==0xA: return self.mref(i)
            if tab==4: return self.tname[self.fowner[i]]+'::'+self.s(self.T[4][i-1][1])
            if tab==2: return self.tname[i]
            if tab==1: return self.trname[i]
            if tab==0x1B: return self.typespec(i)
            if tab==0x2B:
                m,inst=self.T[0x2B][i-1]; tag,j=m&1,m>>1; base=self.mdef(j) if tag==0 else self.mref(j)
                b=self.blob(inst); n=b[1]; p=2; a=[]
                for _ in range(n): t2,p=self.sig_type(b,p); a.append(t2)
                return base+'<'+','.join(a)+'>'
            if tab==0x11: return 'sig'
        except Exception: pass
        return 'tok%02x'%tab
def norm_name(x):
    """compiler-generated members are numbered by position in the file (<>c__DisplayClass12_0, <M>b__12_3, <M>d__7,
    <M>g__Local|12_0, <>9__12_0); the numbers shift when anything is added, so they are replaced by N"""
    if '__' not in x and '|' not in x: return x
    x=re.sub(r'DisplayClass\d+_\d+','DisplayClassN',x)
    x=re.sub(r'\|\d+_\d+','|N',x)
    return re.sub(r'(?<=[>\w])__\d+(_\d+)?','__N',x)
N1='nop break ldarg.0 ldarg.1 ldarg.2 ldarg.3 ldloc.0 ldloc.1 ldloc.2 ldloc.3 stloc.0 stloc.1 stloc.2 stloc.3 ldarg.s ldarga.s starg.s ldloc.s ldloca.s stloc.s ldnull ldc.i4.m1 ldc.i4.0 ldc.i4.1 ldc.i4.2 ldc.i4.3 ldc.i4.4 ldc.i4.5 ldc.i4.6 ldc.i4.7 ldc.i4.8 ldc.i4.s ldc.i4 ldc.i8 ldc.r4 ldc.r8 ? dup pop jmp call calli ret br.s brfalse.s brtrue.s beq.s bge.s bgt.s ble.s blt.s bne.un.s bge.un.s bgt.un.s ble.un.s blt.un.s br brfalse brtrue beq bge bgt ble blt bne.un bge.un bgt.un ble.un blt.un switch ldind.i1 ldind.u1 ldind.i2 ldind.u2 ldind.i4 ldind.u4 ldind.i8 ldind.i ldind.r4 ldind.r8 ldind.ref stind.ref stind.i1 stind.i2 stind.i4 stind.i8 stind.r4 stind.r8 add sub mul div div.un rem rem.un and or xor shl shr shr.un neg not conv.i1 conv.i2 conv.i4 conv.i8 conv.r4 conv.r8 conv.u4 conv.u8 callvirt cpobj ldobj ldstr newobj castclass isinst conv.r.un ? ? unbox throw ldfld ldflda stfld ldsfld ldsflda stsfld stobj conv.ovf.i1.un conv.ovf.i2.un conv.ovf.i4.un conv.ovf.i8.un conv.ovf.u1.un conv.ovf.u2.un conv.ovf.u4.un conv.ovf.u8.un conv.ovf.i.un conv.ovf.u.un box newarr ldlen ldelema ldelem.i1 ldelem.u1 ldelem.i2 ldelem.u2 ldelem.i4 ldelem.u4 ldelem.i8 ldelem.i ldelem.r4 ldelem.r8 ldelem.ref stelem.i stelem.i1 stelem.i2 stelem.i4 stelem.i8 stelem.r4 stelem.r8 stelem.ref ldelem stelem unbox.any'.split()
NAME={i:n for i,n in enumerate(N1) if n!='?'}
NAME.update({0xB3:'conv.ovf.i1',0xB4:'conv.ovf.u1',0xB5:'conv.ovf.i2',0xB6:'conv.ovf.u2',0xB7:'conv.ovf.i4',0xB8:'conv.ovf.u4',0xB9:'conv.ovf.i8',0xBA:'conv.ovf.u8',0xC2:'refanyval',0xC3:'ckfinite',0xC6:'mkrefany',0xD0:'ldtoken',0xD1:'conv.u2',0xD2:'conv.u1',0xD3:'conv.i',0xD4:'conv.ovf.i',0xD5:'conv.ovf.u',0xD6:'add.ovf',0xD7:'add.ovf.un',0xD8:'mul.ovf',0xD9:'mul.ovf.un',0xDA:'sub.ovf',0xDB:'sub.ovf.un',0xDC:'endfinally',0xDD:'leave',0xDE:'leave.s',0xDF:'stind.i',0xE0:'conv.u'})
OPS={}
for o in (0x0E,0x0F,0x10,0x11,0x12,0x13,0x1F,0xDE): OPS[o]=1
for o in range(0x2B,0x38): OPS[o]=1
for o in list(range(0x38,0x45))+[0x20,0x22,0xDD]: OPS[o]=4
OPS[0x21]=8; OPS[0x23]=8
TOK={0x27,0x28,0x29,0x6F,0x70,0x71,0x72,0x73,0x74,0x75,0x79,0x7B,0x7C,0x7D,0x7E,0x7F,0x80,0x81,0x8C,0x8D,0x8F,0xA3,0xA4,0xA5,0xC2,0xC6,0xD0}
FE={0:('arglist',0),1:('ceq',0),2:('cgt',0),3:('cgt.un',0),4:('clt',0),5:('clt.un',0),6:('ldftn','t'),7:('ldvirtftn','t'),9:('ldarg',2),0xA:('ldarga',2),0xB:('starg',2),0xC:('ldloc',2),0xD:('ldloca',2),0xE:('stloc',2),0xF:('localloc',0),0x11:('endfilter',0),0x12:('unaligned.',1),0x13:('volatile.',0),0x14:('tail.',0),0x15:('initobj','t'),0x16:('constrained.','t'),0x17:('cpblk',0),0x18:('initblk',0),0x19:('no.',1),0x1A:('rethrow',0),0x1C:('sizeof','t'),0x1D:('refanytype',0),0x1E:('readonly.',0)}
BR=set(range(0x2B,0x45))|{0xDD,0xDE}
def disasm(a,rva):
    """-> list of (name, operand-text, kind) ; kind: 's' string literal, 'c' numeric const, 'm' member/type, 'b' branch, 'l' local/arg index, '' none"""
    d=a.d; o=a.off(rva); b0=d[o]
    if b0&3==2: size=b0>>2; p=o+1
    else: size=u32(d,o+4); p=o+(u16(d,o)>>12)*4
    end=p+size; out=[]
    while p<end:
        op=d[p]; p+=1
        if op==0xFE:
            name,k=FE.get(d[p],('fe%02x'%d[p],0)); p+=1
            if k=='t': out.append((name,a.tok(u32(d,p)),'m')); p+=4
            elif k: out.append((name,str(int.from_bytes(d[p:p+k],'little')),'l')); p+=k
            else: out.append((name,'',''))
            continue
        name=NAME.get(op,'op%02x'%op)
        if op in TOK:
            t=u32(d,p); p+=4; out.append((name,a.tok(t),'s' if t>>24==0x70 else 'm'))
        elif op==0x45:
            n=u32(d,p); p+=4+4*n; out.append((name,str(n),'b'))
        elif op in OPS:
            k=OPS[op]; raw=d[p:p+k]; p+=k
            if op in BR: out.append((name,'','b'))
            elif op==0x22: out.append((name,repr(round(struct.unpack('<f',raw)[0],7)),'c'))
            elif op==0x23: out.append((name,repr(struct.unpack('<d',raw)[0]),'c'))
            elif op in (0x20,0x1F,0x21): out.append((name,str(int.from_bytes(raw,'little',signed=True)),'c'))
            else: out.append((name,str(raw[0]),'l'))
        else:
            out.append((name,'','c' if 0x15<=op<=0x1E else ''))
    return out,size
INI_CALLS=('readValue','doesKeyExist','doesSectionExist','GetAllKeysOfSection','GetSectionKeyValues','GetAllValuesOfSection','CreateCurveFromIni','Read','Measured')
def serstrings(b):
    """loose parse of a custom-attribute blob: every length-prefixed printable string found"""
    out=[];p=2
    while p<len(b):
        n=b[p]
        if 0<n<0x80 and p+1+n<=len(b):
            s=b[p+1:p+1+n]
            if all(32<=c<127 for c in s) and n>=2: out.append(s.decode()); p+=1+n; continue
        p+=1
    return out
def summarise(path,listing=None):
    a=Asm(path); T=a.T; types={}
    for i in range(1,len(T[2])+1): types.setdefault(a.top[i],{'fields':[],'methods':{},'attrs':[]})
    for f in range(1,a.rows[4]+1):
        types[a.top[a.fowner[f]]]['fields'].append((a.tname[a.fowner[f]]+'::' if '/' in a.tname[a.fowner[f]] else '')+a.s(T[4][f-1][1]))
    # property owners
    powner={}
    pm=T.get(0x15,[])
    for k,(par,p0) in enumerate(pm):
        p1=pm[k+1][1] if k+1<len(pm) else a.rows[0x17]+1
        for p in range(p0,p1): powner[p]=par
    for par,typ,val in T.get(0xC,[]):
        tag,i=par&31,par>>5
        if tag not in (1,9,3): continue
        ct,cj=typ&7,typ>>3
        try: an=(a.tname[a.mowner[cj]] if ct==2 else a.mref(cj).split('::')[0])
        except Exception: an='?'
        short=an.split('.')[-1]
        if not re.search(r'Ini|Measured|Schema|Unit|Range|Tooltip|Description|Header|FormerlySerializedAs',short): continue
        if tag==1: own=a.fowner[i]; mem=a.s(T[4][i-1][1])
        elif tag==9: own=powner.get(i,0); mem=a.s(T[0x17][i-1][1])
        else: own=i; mem='(type)'
        if not own: continue
        types[a.top[own]]['attrs'].append([a.tname[own],mem,short,serstrings(a.blob(val))])
    lst={}
    for m in range(1,a.rows[6]+1):
        rva=T[6][m-1][0]; own=a.mowner[m]
        if not rva or not own: continue
        name=norm_name(a.tname[own]+'::'+a.s(T[6][m-1][3]))
        try: ins,size=disasm(a,rva)
        except Exception as e: ins,size=[('ERR',str(e),'')],0
        # [CallerFilePath]/[CallerLineNumber] arguments of the game's logging helpers: the line number moves whenever
        # anything above it in the source file changes, so it is masked (otherwise half the file looks changed)
        last=-9
        for j,(n,x,k) in enumerate(ins):
            if k=='s' and x.endswith('.cs"'): last=j
            elif k=='c' and n in ('ldc.i4','ldc.i4.s') and 0<j-last<=3: ins[j]=(n,'LINE',k)
        norm='\n'.join(n+' '+x for n,x,k in ins)
        h=hashlib.sha1(norm.encode('utf-8','replace')).hexdigest()[:12]
        strs=[json.loads(x) for n,x,k in ins if k=='s']
        reads=[]
        for j,(n,x,k) in enumerate(ins):
            if n in ('call','callvirt') and x.split('<')[0].split('::')[-1] in INI_CALLS:
                fn=x.split('<')[0].split('::')[-1]
                if fn in ('Read','Measured') and 'Measured' not in x: continue
                s=[];c=[]
                for n2,x2,k2 in reversed(ins[max(0,j-8):j]):
                    if n2 in ('call','callvirt','newobj') and x2.split('<')[0].split('::')[-1] in INI_CALLS: break
                    if k2=='s': s.insert(0,json.loads(x2))
                    elif k2=='c': c.insert(0,(n2+' '+x2).strip())
                reads.append([fn,s[-2:],c[-2:]])
        mm=types[a.top[own]]['methods']; key=name; n=2
        while key in mm: key=f'{name}#{n}'; n+=1
        mm[key]={'h':h,'size':size,'strings':strs,'reads':reads}
        if listing is not None: lst.setdefault(a.top[own],[]).append('### '+key+'\n'+'\n'.join(('  '+n2+' '+x2).rstrip() for n2,x2,k2 in ins))
    if listing:
        os.makedirs(listing,exist_ok=True)
        for t,parts in lst.items():
            open(os.path.join(listing,re.sub(r'[^\w\.\-]','_',t)[:150]+'.il'),'a',encoding='utf-8').write('\n'.join(parts)+'\n')
    return {'file':os.path.basename(path),'sha256':hashlib.sha256(a.d).hexdigest(),'types':types}
if __name__=='__main__':
    lst=sys.argv[sys.argv.index('--listing')+1] if '--listing' in sys.argv else None
    r=summarise(sys.argv[1],lst)
    with gzip.open(sys.argv[2],'wt',encoding='utf-8') as f: json.dump(r,f,ensure_ascii=False,separators=(',',':'))
    print(r['sha256'],len(r['types']),'top-level types',sum(len(t['methods']) for t in r['types'].values()),'method bodies')
