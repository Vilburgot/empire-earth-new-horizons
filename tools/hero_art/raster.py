import numpy as np
from PIL import Image
def render(P,T,UV,N,tex,size=(200,260),yaw=-30,pitch=15,scale=None,center=None,bg=(74,92,60),ss=2,amb=.55,pc=None,cull=True,light=(-.45,.65,.75)):
    """P verts, +Y = frente, +Z = cima. tex HxWx3/4 uint8"""
    W,H=size[0]*ss,size[1]*ss
    a,b=np.radians(yaw),np.radians(pitch)
    R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    Q=P@R.T; Nn=N@R.T
    # camera olhando de +Y para -Y, inclinada
    x=-Q[:,0]; y=Q[:,1]*np.cos(b)+Q[:,2]*np.sin(b); z=Q[:,2]*np.cos(b)-Q[:,1]*np.sin(b)
    if center is None: center=((x.min()+x.max())/2,(z.min()+z.max())/2)
    if scale is None: scale=.92*min(W/(np.ptp(x)+1e-6),H/(np.ptp(z)+1e-6))
    else: scale=scale*ss
    X=(x-center[0])*scale+W/2; Y=H/2-(z-center[1])*scale
    img=np.zeros((H,W,3),np.float32)+np.array(bg,np.float32); zb=np.full((H,W),-1e9,np.float32)
    L=np.array(light);L=L/np.linalg.norm(L);L=L*np.array([-1,1,1])
    sh=amb+(1.15-amb)*np.clip(Nn@L,0,1)
    th,tw=tex.shape[:2];t=tex.astype(np.float32)
    for k,(i,j,l) in enumerate(T):
        ax,ay,bx,by,cx,cy=X[i],Y[i],X[j],Y[j],X[l],Y[l]
        x0,x1=max(0,int(min(ax,bx,cx))),min(W-1,int(max(ax,bx,cx))+1);y0,y1=max(0,int(min(ay,by,cy))),min(H-1,int(max(ay,by,cy))+1)
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if x1<x0 or y1<y0 or abs(d)<1e-9 or (cull and d>0): continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1]
        u=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/d;v=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/d;w=1-u-v
        m=(u>=-1e-4)&(v>=-1e-4)&(w>=-1e-4)
        zz=u*y[i]+v*y[j]+w*y[l];sub=zb[y0:y1+1,x0:x1+1];m&=zz>sub
        if not m.any(): continue
        tu=(u*UV[i,0]+v*UV[j,0]+w*UV[l,0])[m]%1;tv=(u*UV[i,1]+v*UV[j,1]+w*UV[l,1])[m]%1
        px=tu*tw-.5;py=tv*th-.5;ix=np.floor(px).astype(int);iy=np.floor(py).astype(int);fx=(px-ix)[:,None];fy=(py-iy)[:,None]
        g=lambda yy,xx:t[yy%th,xx%tw]
        c=(g(iy,ix)*(1-fx)+g(iy,ix+1)*fx)*(1-fy)+(g(iy+1,ix)*(1-fx)+g(iy+1,ix+1)*fx)*fy
        s=(u*sh[i]+v*sh[j]+w*sh[l])[m][:,None]
        rgb=c[:,:3]
        if pc is not None and pc[k]: rgb=rgb.mean(1,keepdims=True)/150*np.array([60,90,215])
        keep=np.ones(len(rgb),bool)
        if c.shape[1]==4: keep=c[:,3]>100
        sel=np.zeros_like(m);sel[m]=keep
        sub[sel]=zz[sel];img[y0:y1+1,x0:x1+1][sel]=(rgb*s)[keep]
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8)).resize(size,Image.LANCZOS)
