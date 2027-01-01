"""Gera modelos, texturas e icones dos 150 personagens. Arte propria, no padrao das unidades a pe do jogo.

    python tools/generate_hero_assets.py

Precisa de numpy e Pillow. Cada linha de assets/heroes/looks.txt descreve o personagem da mesma posicao do catalogo
(ver tools/hero_art/spec.py). Os 28 quadros mantem as faixas gravadas em dbgraphics.dat: parado 0-1, andar 2-13,
ataque 14-21 com contato no 18, morte 22-27.
"""
from pathlib import Path
from multiprocessing import Pool
import hashlib,json,struct,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
R=Path(__file__).resolve().parents[1];D=R/'assets/heroes';A=D/'generated'
sys.path.insert(0,str(R/'tools'))
from hero_art.build import make
from hero_art.raster import render
FRAMES=28;TAGS=['attack','impact_00','impact_01','water_ripple_00','weapon_mount_00']
def ustr(s):
    b=s.encode()+b'\0';return struct.pack('<I',len(b))+b
def sst(im):
    im=im.convert('RGBA');w,h=im.size;return struct.pack('<BBIII',0,1,1,w,h)+b'\0'+struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,w,h,32,0x28)+im.tobytes('raw','BGRA')
def cem(name,tex,m,frames,tags):
    """Dois materiais, como nas unidades originais: o comum e 'player color', que recebe a cor do jogador."""
    order=[];T=[];parts=[]
    for flag in(False,True):
        tris=[t for t,p in zip(m.T,m.PC) if p==flag];used=sorted({i for t in tris for i in t});local={v:i for i,v in enumerate(used)};parts.append((len(T),len(tris),len(order),len(used)));order+=used;T+=[tuple(local[i] for i in t) for t in tris]
    assert parts[0][1] and parts[1][1],(name,'sem cor do jogador')
    uv=np.array(m.UV)[order];nt,nv=len(T),len(order);c=frames[0][0].mean(0)
    raw=bytearray(b'SSMF'+struct.pack('<HH7I',2,0,nt,nv,len(TAGS),2,FRAMES,0,1))+ustr(name)+struct.pack('<3f',*c)+struct.pack('<I',nt)+np.array(T,'<u4').tobytes()
    for label,(t0,tn,v0,vn) in zip(('','player color'),parts):raw+=ustr(label)+struct.pack('<5I',0,t0,tn,v0,vn)+ustr('textures\\'+tex)
    for t in TAGS:raw+=ustr(t)
    for (V,N),tg in zip(frames,tags):
        V=V[order];N=N[order];raw+=struct.pack('<f',float(np.linalg.norm(V-c,axis=1).max()))+np.hstack([V,N,uv]).astype('<f4').tobytes()+np.asarray(tg,'<f4').tobytes()+np.eye(4,dtype='<f4').tobytes()+np.hstack([V.min(0),V.max(0)]).astype('<f4').tobytes()
    return bytes(raw),nt,nv
def portrait(s,m,V,N,tex,seed):
    """Botao 64x64 como os originais: fundo manchado, personagem da cintura para cima, sombra."""
    rng=np.random.default_rng(seed);base=np.array([(92,100,92),(112,88,74),(84,92,98)][seed%3],np.float32);n=np.asarray(Image.fromarray(rng.normal(0,1,(7,5)).astype(np.float32)).resize((256,256),Image.BICUBIC))[...,None]
    g=np.linspace(1.15,.62,256)[:,None,None];bg=Image.fromarray(np.clip(base*(1+.16*n)*g,0,255).astype(np.uint8));z=V[[i for i,w in enumerate(m.W) if 'head' in w]];top=min(z[:,2].max(),z[:,2].mean()+.13);k=dict(yaw=-32,pitch=8,scale=490,center=(.0,top-.228),pc=m.PC)
    a,b=(np.asarray(render(V,m.T,np.array(m.UV),N,tex,(256,256),bg=c,amb=.72,**k)).astype(int) for c in((255,0,255),(0,255,0)));mask=Image.fromarray(((np.abs(a-b).sum(2)<60)*255).astype(np.uint8))
    sh=Image.new('L',(256,256));sh.paste(mask.filter(ImageFilter.GaussianBlur(7)),(12,10));bg=Image.composite(Image.new('RGB',(256,256),(14,14,14)),bg,sh.point(lambda v:int(v*.75)));bg.paste(Image.fromarray(a.astype(np.uint8)),(0,0),mask)
    return bg.resize((64,64),Image.LANCZOS).filter(ImageFilter.UnsharpMask(.7,70,0))
def one(job):
    row,look=job;s,m,fr,tags,tex=make(look,row['index']+1);name=row['model'];t=np.asarray(tex);raw,nt,nv=cem(row['name'],name,m,fr,tags);icon=portrait(s,m,*fr[0],t,row['index'])
    for n,data in((name+'.cem',raw),(name+'.sst',sst(tex)),('but_'+name+'.sst',sst(icon))):(A/n).write_bytes(data)
    pic=render(fr[0][0],m.T,np.array(m.UV),fr[0][1],t,(135,190),yaw=-28,pitch=14,scale=148,center=(0,.585),pc=m.PC)
    return dict(id=row['id'],name=row['name'],triangles=nt,vertices=nv,player_color_triangles=sum(m.PC),texture=list(tex.size),frames=FRAMES,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),pic,icon
def generate():
    rows=json.loads((D/'catalog.json').read_text(encoding='utf8'))['units'];looks=(D/'looks.txt').read_text(encoding='utf8').splitlines();assert len(rows)==len(looks)==150;A.mkdir(exist_ok=True)
    with Pool() as p:out=p.map(one,zip(rows,looks),2)
    S=Image.new('RGB',(1350,15*207),(22,22,24));d=ImageDraw.Draw(S);B=Image.new('RGB',(10*96,15*110),(22,22,24));e=ImageDraw.Draw(B)
    for row,(rep,pic,icon) in zip(rows,out):
        x,y=row['index']%10,row['index']//10;S.paste(pic,(x*135,y*207));d.text((x*135+3,y*207+191),f"{row['name'][:15]} {rep['triangles']}",fill=(230,228,216));B.paste(icon.resize((88,88),Image.LANCZOS),(x*96+4,y*110));e.text((x*96+2,y*110+90),row['name'][:15],fill=(230,228,216))
    S.save(D/'roster-preview.png');B.save(D/'portraits-preview.png');reps=[o[0] for o in out];(D/'models.json').write_text(json.dumps(reps,indent=2)+'\n');t=[r['triangles'] for r in reps];print('triangulos',min(t),sorted(t)[75],max(t),'| vertices max',max(r['vertices'] for r in reps),'| MB',sum(r['bytes'] for r in reps)/1e6)
if __name__=='__main__':generate()
