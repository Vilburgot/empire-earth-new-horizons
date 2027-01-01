"""Moderniza as unidades originais (men_*) a partir da cópia do jogo de quem executa. Não inclui arte do jogo.

    python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold"            gera numa pasta, sem tocar no jogo
    python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold" --apply    gera, faz backup e instala
    python tools/modernize_units.py --game-root "C:/Games/GOG/Empire Earth Gold" --undo PASTA_DE_BACKUP

Precisa de numpy e Pillow. Os arquivos gerados derivam da arte do jogo: são de uso pessoal e não devem ser redistribuídos.
"""
from pathlib import Path
from multiprocessing import Pool
import argparse,datetime,hashlib,json,os,shutil,struct,subprocess,sys,zlib
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'installer'))
from vendor.blast import explode
GAMES={'ee':'Empire Earth','aoc':'Empire Earth - The Art of Conquest'}
class Reader:
    def __init__(s,d,p=0):s.d=d;s.p=p
    def take(s,f):v=struct.unpack_from('<'+f,s.d,s.p);s.p+=struct.calcsize('<'+f);return v
    def u32(s):return s.take('I')[0]
    def skip(s,n):s.p+=n
    def string(s):n=s.u32();v=s.d[s.p:s.p+n].split(b'\0')[0].decode('latin1');s.p+=n;return v
def index(path):
    """{nome: (primeiro byte, ultimo byte)} do pacote data.ssa."""
    with open(path,'rb') as f:
        n=struct.unpack('<I',f.read(16)[12:16])[0];r=Reader(f.read(n));out={}
    while r.p<n-4 and struct.unpack_from('<I',r.d,r.p)[0]:name=r.string().lower();a,b,_=r.take('III');out[name]=(a,b)
    return out
def read(path,span):
    with open(path,'rb') as f:f.seek(span[0]);d=f.read(span[1]-span[0]+1)
    return explode(d[12:]) if d[:4]==b'PK01' else d
def decode(d,kind):
    """(imagem RGBA, canais) de um .tga ou .sst de uma imagem so."""
    if kind=='sst':
        assert struct.unpack_from('<I',d,2)[0]==1,'varias imagens';d=d[15:]
    w,h,bpp,desc=struct.unpack_from('<HHBB',d,12);ch=bpp//8;assert d[2]==2 and ch in(3,4),'formato de textura';a=np.frombuffer(d,np.uint8,w*h*ch,18+d[0]).reshape(h,w,ch)
    if not desc&0x20:a=a[::-1]
    return Image.fromarray(np.ascontiguousarray(a[...,[2,1,0,3] if ch==4 else [2,1,0]])).convert('RGBA'),ch
def tga(im,ch):
    w,h=im.size;im=im if ch==4 else im.convert('RGB');return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,ch*8,0x28 if ch==4 else 0x20)+im.tobytes('raw','BGRA' if ch==4 else 'BGR')
def ustr(s):b=s.encode('latin1')+b'\0';return struct.pack('<I',len(b))+b
def load(d,r=None):
    """Lê tudo, inclusive todos os quadros e as partes filhas. Só versão 2."""
    top=r is None;r=r or Reader(d);assert d[r.p:r.p+4]==b'SSMF';r.skip(4);ver=r.take('HH');assert ver[0]==2;nt,nv,ng,nm,nf,nc,nl=r.take('7I')
    m=dict(ver=ver,name=r.string(),c=r.take('3f'));L=[]
    for _ in range(nl):
        n=r.u32();L.append(np.frombuffer(d,'<u4',n*3,r.p).reshape(-1,3).astype(int));r.skip(n*12)
    M=[]
    for _ in range(nm):
        name=r.string();img=r.u32();rg=[r.take('II') for _ in range(nl)];vf,vc=r.take('II');M.append(dict(name=name,img=img,vf=vf,vc=vc,tex=r.string(),lod=[L[i][a:a+n]+vf for i,(a,n) in enumerate(rg)]))
    m['tags']=[r.string() for _ in range(ng)];m['mats']=M;V=[];tail=[]
    for _ in range(nf):
        r.skip(4);V.append(np.frombuffer(d,'<f4',nv*8,r.p).reshape(nv,8));r.skip(nv*32);n=ng*12+64+24;tail.append(d[r.p:r.p+n]);r.skip(n)
    kids=[load(d,r) for _ in range(nc)];assert not top or r.p==len(d),(r.p,len(d));V=np.array(V,np.float64);
    if sum(x['vc'] for x in M)!=nv or any(x['vf']!=sum(y['vc'] for y in M[:i]) for i,x in enumerate(M)):  # materiais que dividem vertices: um bloco para cada
        idx=[];n=0
        for x in M:idx.append(np.arange(x['vf'],x['vf']+x['vc']));x['lod']=[l-x['vf']+n for l in x['lod']];x['vf']=n;n+=x['vc']
        V=V[:,np.concatenate(idx)]
    m.update(P=V[...,:3],N=V[...,3:6],UV=V[...,6:8],tail=tail,kids=kids);ln=np.linalg.norm(m['N'],axis=2,keepdims=True);m['ns']=float(np.median(ln));m['N']=m['N']/np.maximum(ln,1e-9)  # a expansao guarda normais numa escala menor
    return m
def refine(m,eps=(.0022,.0034),minlen=.03):
    P,N,UV=m['P'],m['N'],m['UV'];nf=len(P);mat=np.zeros(P.shape[1],int)
    for i,a in enumerate(m['mats']):mat[a['vf']:a['vf']+a['vc']]=i
    T=np.concatenate([a['lod'][0] for a in m['mats']]);tm=np.concatenate([np.full(len(a['lod'][0]),i) for i,a in enumerate(m['mats'])])
    fk=sorted({0,nf//4,nf//2,3*nf//4})
    def weld(P):return np.unique(np.round(P[fk].transpose(1,0,2).reshape(P.shape[1],-1),4),axis=0,return_inverse=True)[1].ravel()
    for e in eps:
        g=weld(P);E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);E=np.unique(E,axis=0);a,b=E.T
        d=P[:,b]-P[:,a];off=-((d*N[:,a]).sum(2,keepdims=True)*N[:,a]-(d*N[:,b]).sum(2,keepdims=True)*N[:,b])/8
        ln=np.linalg.norm(d,axis=2,keepdims=True);off*=np.minimum(1,.16*ln/(np.linalg.norm(off,axis=2,keepdims=True)+1e-9))
        ge=np.unique(np.sort(np.stack([g[a],g[b]],1),1),axis=0,return_inverse=True)[1].ravel();n=ge.max()+1;S=np.zeros((nf,n,3));np.add.at(S,(slice(None),ge),off);S/=np.bincount(ge,minlength=n)[None,:,None]
        size=np.linalg.norm(S,axis=2).mean(0);length=np.zeros(n);np.maximum.at(length,ge,ln[...,0].mean(0));mark=((size>e)&(length>minlen))[ge]
        ids=np.full(len(E),-1);ids[mark]=P.shape[1]+np.arange(mark.sum());look={(x,y):i for (x,y),i in zip(E.tolist(),ids)}
        A,B=a[mark],b[mark];D=d[:,mark];q=N[:,A]+N[:,B];v=2*(D*q).sum(2,keepdims=True)/((D*D).sum(2,keepdims=True)+1e-12);nn=q-v*D*.5;ln2=np.linalg.norm(nn,axis=2,keepdims=True);nn=np.where(ln2>.2,nn/(ln2+1e-9),N[:,A])
        P=np.concatenate([P,(P[:,A]+P[:,B])/2+S[:,ge[mark]]],1);N=np.concatenate([N,nn],1);UV=np.concatenate([UV,(UV[:,A]+UV[:,B])/2],1);mat=np.concatenate([mat,mat[A]])
        out=[];om=[]
        for t,k in zip(T.tolist(),tm):
            h=[look[min(t[i],t[(i+1)%3]),max(t[i],t[(i+1)%3])] for i in range(3)];c=sum(x>=0 for x in h)
            if c==0:n_=[t]
            elif c==3:n_=[[t[0],h[0],h[2]],[h[0],t[1],h[1]],[h[2],h[1],t[2]],[h[0],h[1],h[2]]]
            elif c==1:
                i=next(i for i in range(3) if h[i]>=0);x,y,z=t[i],t[(i+1)%3],t[(i+2)%3];n_=[[x,h[i],z],[h[i],y,z]]
            else:
                i=next(i for i in range(3) if h[i]<0);x,y,z=t[i],t[(i+1)%3],t[(i+2)%3];p,q_=h[(i+1)%3],h[(i+2)%3];n_=[[x,y,p],[x,p,q_],[q_,p,z]]
            out+=n_;om+=[k]*len(n_)
        T=np.array(out);tm=np.array(om)
    return P,N,UV,T,tm,mat
def save(m,keep=None):
    """Nivel 0 a 3: malha refinada. Os demais usam os niveis 0 a 5 do original, para custar pouco de longe."""
    if 'new' not in m:m['new']=refine(m)
    P,N,UV,T,tm,mat=m['new'];N=N*m['ns'];order=np.argsort(mat,kind='stable');new=np.empty(len(mat),int);new[order]=np.arange(len(mat));first=[int((mat<i).sum()) for i in range(len(m['mats']))];nl=len(m['mats'][0]['lod']);src=[0]*min(4,nl)+list(range(max(0,nl-4)))
    lists=[];rg=[[] for _ in m['mats']]
    for l in range(nl):
        o=0;L=[]
        for i,a in enumerate(m['mats']):
            t=T[tm==i] if l<4 else a['lod'][src[l]];L.append(new[t]-first[i] if len(t) else np.zeros((0,3),int));rg[i].append((o,len(t)));o+=len(t)
        lists.append(np.concatenate(L))
    raw=bytearray(b'SSMF'+struct.pack('<HH7I',*m['ver'],len(lists[0]),len(mat),len(m['tags']),len(m['mats']),len(P),len(m['kids']),nl))+ustr(m['name'])+struct.pack('<3f',*m['c'])
    for t in lists:raw+=struct.pack('<I',len(t))+t.astype('<u4').tobytes()
    for i,a in enumerate(m['mats']):raw+=ustr(a['name'])+struct.pack('<I',a['img'])+b''.join(struct.pack('<II',*x) for x in rg[i])+struct.pack('<II',first[i],int((mat==i).sum()))+ustr(a['tex'])
    for t in m['tags']:raw+=ustr(t)
    c=np.array(m['c'])
    for k in range(len(P)):
        raw+=struct.pack('<f',float(np.linalg.norm(P[k]-c,axis=1).max()))+np.hstack([P[k],N[k],UV[k]])[order].astype('<f4').tobytes()+m['tail'][k][:-24]+np.hstack([P[k].min(0),P[k].max(0)]).astype('<f4').tobytes()
    return bytes(raw)+b''.join(save(k) for k in m['kids'])
# ---------------- textura
def gauss(a,s):
    r=int(3*s+1);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum()
    for ax in(0,1):
        p=np.pad(a,[(r,r) if i==ax else (0,0) for i in range(a.ndim)],mode='edge');a=np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),ax,p)
    return a
def up2(a):
    h,w=a.shape[:2];return np.stack([np.asarray(Image.fromarray(a[...,i].astype(np.float32)).resize((w*2,h*2),Image.LANCZOS)) for i in range(a.shape[2])],2)
def sample(a,y,x):
    h,w=a.shape[:2];y=np.clip(y,0,h-1.001);x=np.clip(x,0,w-1.001);i,j=y.astype(int),x.astype(int);f,g=(y-i)[...,None],(x-j)[...,None];return (a[i,j]*(1-g)+a[i,j+1]*g)*(1-f)+(a[i+1,j]*(1-g)+a[i+1,j+1]*g)*f
def crisp(a,k=1.6):
    """Afina as transicoes borradas da ampliacao puxando cada pixel para longe da borda."""
    L=a[...,:3]@[.3,.59,.11];gy,gx=np.gradient(gauss(L,.7));e=np.tanh(np.hypot(gx,gy)/14);e=gauss(e,1.1);ey,ex=np.gradient(e);Y,X=np.mgrid[:a.shape[0],:a.shape[1]].astype(float);return sample(a,Y-ey*k*6,X-ex*k*6)
def texture(im,seed=0,size=256):
    a=np.asarray(im.convert('RGBA')).astype(float);al=a[...,3];rgb=a[...,:3].copy();known=al>118
    for _ in range(14):  # cor vizinha por baixo do recorte, para nao criar halo
        if known.all():break
        k=np.pad(known.astype(float),1);c=np.pad(rgb*known[...,None],((1,1),(1,1),(0,0)));s=sum(np.roll(c,(i,j),(0,1)) for i in(-1,0,1) for j in(-1,0,1))[1:-1,1:-1];n=sum(np.roll(k,(i,j),(0,1)) for i in(-1,0,1) for j in(-1,0,1))[1:-1,1:-1]
        new=(~known)&(n>0);rgb[new]=s[new]/n[new][:,None];known|=new
    first=True
    while rgb.shape[0]<size:
        lo,hi=rgb.min((0,1)),rgb.max((0,1));u=np.clip(up2(rgb),lo,hi);rgb=u*.35+crisp(u,.62 if first else .5)*.65;al=up2(al[...,None])[...,0];first=False
    rng=np.random.default_rng(seed);h,w_=al.shape;mx,mn=rgb.max(2),rgb.min(2);sat=(mx-mn)/(mx+1);r,g,b=np.moveaxis(rgb,2,0)
    skin=((r>g*1.08)&(g>b*1.02)&(sat>.15)&(sat<.62)&(r>95)).astype(float);metal=((sat<.16)&(mx>60)).astype(float);skin,metal=gauss(skin,2),gauss(metal,2)
    Y,X=np.mgrid[:h,:w_];weave=np.sin(X*np.pi*.9)*np.sin(Y*np.pi*.9);n=lambda sy,sx:(lambda q:q/q.std())(np.apply_along_axis(lambda v:np.convolve(v,np.ones(max(1,sx))/max(1,sx),'same'),1,np.apply_along_axis(lambda v:np.convolve(v,np.ones(max(1,sy))/max(1,sy),'same'),0,rng.normal(size=(h,w_)))))
    d=(1-np.clip(skin+metal,0,1))*(.030*weave+.040*n(5,1)+.030*n(5,5))+skin*(.014*n(2,2)+.018*n(7,7))+metal*(.030*n(1,6)+.025*n(6,6))
    L=rgb@[.3,.59,.11];loc=(L-gauss(L,6))*.12+(L-gauss(L,1.2))*.5
    rgb=(rgb+loc[...,None])*(1+d[...,None]);return Image.fromarray(np.clip(np.concatenate([rgb,np.where(al>125,255,0)[...,None]],2),0,255).astype(np.uint8),'RGBA')
def sst(im):
    w,h=im.size;return struct.pack('<BBIII',0,1,1,w,h)+b'\0'+struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,32,0x28)+im.tobytes('raw','BGRA')
# ---------------- linha de comando
def job(a):
    ssa,name,span,out=a
    try:
        d=read(ssa,span);stem,kind=name.split('\\')[1].rsplit('.',1)
        if kind=='cem':
            m=load(d);n=sum(len(x['lod'][0]) for x in m['mats']);raw=save(m);q=load(raw)
            assert all(l.size==0 or (l.min()>=z['vf'] and l.max()<z['vf']+z['vc']) for z in q['mats'] for l in z['lod']),'indice fora do bloco'
            info=(n,len(m['new'][3]))
        else:
            im,ch=decode(d,kind);o=texture(im,zlib.crc32(stem.encode()));raw=sst(o) if kind=='sst' else tga(o,ch);info=(im.size[0],o.size[0])
        (Path(out)/f'{stem}.{kind}').write_bytes(raw);return name,kind,info,None
    except AssertionError as e:return name,'',None,str(e) or 'formato antigo, mantido como no original'
def generate(root,out):
    jobs=[]
    for k,folder in GAMES.items():
        ssa=root/folder/'Data/data.ssa'
        if not ssa.is_file():continue
        (out/k).mkdir(parents=True,exist_ok=True)
        jobs+=[(str(ssa),n,s,str(out/k)) for n,s in index(ssa).items() if n.startswith(('models\\men_','textures\\men_')) and n.endswith(('.cem','.sst','.tga'))]
    assert jobs,'data.ssa nao encontrado em '+str(root)
    with Pool(min(8,os.cpu_count() or 2)) as p:done=p.map(job,jobs,2)
    m=[r[2] for r in done if r[1]=='cem'];print('modelos',len(m),'| mediana de triangulos',int(np.median([a for a,_ in m])),'->',int(np.median([b for _,b in m])),'| texturas',sum(r[1] in('sst','tga') for r in done))
    for r in done:
        if r[3]:print('mantido:',r[0],'-',r[3])
def closed():
    if os.name=='nt' and subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-Process EE-AOC,'Empire Earth' -ErrorAction SilentlyContinue).Count"],text=True).strip()!='0':sys.exit('Feche o jogo antes de continuar.')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
def apply(root,out):
    closed();plan={}
    for folder,src in((GAMES['ee'],('ee',)),(GAMES['aoc'],('ee','aoc'))):
        if (root/folder/'Data/data.ssa').is_file():
            for s in src:
                for p in sorted((out/s).glob('men_*')):plan[f"{folder}/Data/{'Models' if p.suffix=='.cem' else 'Textures'}/{p.name}"]=p
    plan={r:p for r,p in plan.items() if sha(root/r)!=sha(p)}
    if not plan:print('Nada a instalar: as unidades ja estao modernizadas.');return
    bk=root/f'backup-units-{datetime.datetime.now():%Y%m%d-%H%M%S}';bk.mkdir();rows=[]
    for rel,p in plan.items():
        old=sha(root/rel);rows.append(dict(path=rel,before=old,after=sha(p)))
        if old:(bk/'files'/rel).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/rel,bk/'files'/rel)
    (bk/'plan.json').write_text(json.dumps(rows,indent=1));done=[]
    try:
        for r in rows:t=root/r['path'];t.parent.mkdir(parents=True,exist_ok=True);tmp=t.with_name(t.name+'.nh-tmp');shutil.copyfile(plan[r['path']],tmp);os.replace(tmp,t);done.append(r)
    except BaseException:back(root,bk,done);raise
    print('instalados',len(rows),'arquivos. Para desfazer: --undo',bk.name)
def back(root,bk,rows):
    for r in rows:
        t=root/r['path']
        if r['before']:shutil.copy2(bk/'files'/r['path'],t)
        else:t.unlink(missing_ok=True)
def undo(root,name):
    closed();bk=root/name;assert Path(name).name==name and name.startswith('backup-units-') and (bk/'plan.json').is_file(),'backup nao encontrado'
    rows=[r for r in json.loads((bk/'plan.json').read_text()) if sha(root/r['path'])!=r['before']];changed=[r['path'] for r in rows if sha(root/r['path'])!=r['after']]
    if changed:sys.exit('Arquivos alterados depois da instalacao; nada foi desfeito: '+', '.join(changed[:5]))
    back(root,bk,rows);print('restaurados',len(rows),'arquivos')
if __name__=='__main__':
    a=argparse.ArgumentParser(description='Moderniza as unidades originais a partir da sua copia do jogo.');a.add_argument('--game-root',type=Path,required=True);a.add_argument('--output',type=Path,default=Path('modernized-units'));a.add_argument('--apply',action='store_true');a.add_argument('--undo');o=a.parse_args()
    if o.undo:undo(o.game_root,o.undo)
    else:
        generate(o.game_root,o.output)
        if o.apply:apply(o.game_root,o.output)
        else:print('Gerado em',o.output.resolve(),'- o jogo nao foi alterado.')
