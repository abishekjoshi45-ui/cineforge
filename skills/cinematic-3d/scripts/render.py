#!/usr/bin/env python3
"""Render an original moving 3D bridge scene to an H.264 preview."""
import argparse,json,math,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageColor

def unit(a):
    a=np.asarray(a,dtype=float); n=np.linalg.norm(a)
    if n<1e-8: raise ValueError('Degenerate camera or normal')
    return a/n

def camera_basis(eye,target):
    forward=unit(np.asarray(target)-eye)
    right=unit(np.cross(forward,[0,0,1]))
    up=np.cross(right,forward)
    return np.stack((right,up,forward))

def project(points,eye,target,w,h):
    cam=(np.asarray(points,dtype=float)-eye) @ camera_basis(eye,target).T
    if (cam[:,2]<=.1).any(): return None
    f=h*.78
    return np.stack((w/2+f*cam[:,0]/cam[:,2],h/2-f*cam[:,1]/cam[:,2]),axis=1),cam[:,2].mean()

def box(center,size,color):
    x,y,z=center; a,b,c=np.asarray(size)/2
    v=np.array([[x+i*a,y+j*b,z+k*c] for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
    return [(v[list(f)],color) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]

def peak(x,y,z,r,color):
    base=np.array([[x-r,y-r,0],[x+r,y-r,0],[x+r,y+r,0],[x-r,y+r,0]])
    top=np.array([x+r*.12,y,z]);faces=[]
    for i in range(4):
        p,q=base[i],base[(i+1)%4]; m=p+(top-p)*.72;n=q+(top-q)*.72
        faces += [(np.array([p,q,n,m]),color),(np.array([m,n,top]),'#e6edf0')]
    return faces

def scene(t,coat,scarf):
    faces=[]
    def b(c,s,col): faces.extend(box(c,s,col))
    b((0,4,-.6),(35,65,.45),'#3d8c9e')
    for x,y,h,r,col in [(-8,17,13,8,'#477b80'),(7,21,16,10,'#607e91'),(0,27,18,10,'#7795a6'),(-11,7,7,5,'#67866b'),(11,10,8,6,'#5e806b')]: faces.extend(peak(x,y,h,r,col))
    b((0,-9,.1),(15,6,1.3),'#677c49');b((0,10,.1),(16,6,1.3),'#697f50')
    for i in range(19): b((0,-5.4+i*.6,1.05),(3.4,.57,.24),'#b48253' if i%2 else '#d09b65')
    for x in [-1.62,1.62]:
        for y in [-5.4,-2.7,0,2.7,5.4]: b((x,y,1.8),(.19,.19,1.45),'#774b3d')
        for z in [1.65,2.4]: b((x,0,z),(.14,10.8,.14),'#a67452')
    for y in [-4.8,4.8]: b((0,y,.2),(.65,1.0,1.7),'#675b58')
    y=-3.2+4.6*t; phase=math.sin(t*math.pi*12); bob=.045*abs(phase)
    for x,sign in [(-.16,1),(.16,-1)]:
        b((x,y+sign*.12*phase,1.48+bob),(.23,.24,.58),'#25374a')
        b((x,y+sign*.12*phase+.05,1.23+bob),(.25,.38,.14),'#202b36')
    b((0,y,1.98+bob),(.65,.40,.73),coat)
    for x,sign in [(-.43,1),(.43,-1)]: b((x,y-sign*.12*phase,1.97+bob),(.20,.25,.65),coat)
    b((0,y,2.43+bob),(.49,.43,.19),scarf);b((.2,y-.24,2.19+bob),(.17,.10,.45),scarf)
    b((0,y,2.72+bob),(.49,.43,.50),'#dca982');b((0,y-.025,2.98+bob),(.53,.48,.18),'#342c32')
    b((-.12,y-.225,2.74+bob),(.054,.02,.05),'#262734');b((.12,y-.225,2.74+bob),(.054,.02,.05),'#262734')
    return faces

def render_frame(cfg,t):
    w,h=cfg['width'],cfg['height'];e=t*t*(3-2*t)
    eye=np.asarray(cfg['camera_start'])*(1-e)+np.asarray(cfg['camera_end'])*e;target=np.asarray(cfg['target'])
    top=np.array([27,54,80]);bottom=np.array([237,188,136]);grad=np.linspace(0,1,h)[:,None];arr=(top*(1-grad)+bottom*grad).astype('uint8')
    im=Image.fromarray(np.repeat(arr[:,None,:],w,axis=1));d=ImageDraw.Draw(im)
    d.ellipse((w*.12,h*.16,w*.29,h*.16+w*.17),fill='#ffd19a')
    polys=[];light=unit([-4,-6,9])
    for v,col in scene(t,cfg['coat'],cfg['scarf']):
        pr=project(v,eye,target,w,h)
        if pr is None: continue
        coords,depth=pr;n=unit(np.cross(v[1]-v[0],v[2]-v[0]));factor=.58+.42*max(0,float(np.dot(n,light)))
        rgb=tuple(int(x*factor) for x in ImageColor.getrgb(col));polys.append((depth,coords,rgb))
    for _,coords,rgb in sorted(polys,key=lambda p:-p[0]):d.polygon([tuple(p) for p in coords],fill=rgb)
    return im

def validate(c):
    for k in ('width','height'):
        if type(c.get(k)) is not int or not 128<=c[k]<=1920 or c[k]%2:raise ValueError(k+' must be even and 128..1920')
    if type(c.get('fps')) is not int or not 1<=c['fps']<=60:raise ValueError('fps must be 1..60')
    if not isinstance(c.get('duration'),(float,int)) or not .25<=c['duration']<=60 or c['fps']*c['duration']>1800:raise ValueError('Invalid duration/frame count')
    for k in ('camera_start','camera_end','target'):
        a=np.asarray(c[k],dtype=float)
        if a.shape!=(3,) or not np.isfinite(a).all():raise ValueError('Invalid camera coordinate: '+k)
        c[k]=a
    for t in np.linspace(0,1,21): camera_basis(c['camera_start']*(1-t)+c['camera_end']*t,c['target'])
    for k in ('coat','scarf'):ImageColor.getrgb(c[k])
    return c

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    if a.output.exists() or a.output.suffix.lower()!='.mp4':p.error('Choose a new .mp4 output')
    c=validate(json.loads(a.manifest.read_text()));w,h,fps=c['width'],c['height'],c['fps'];n=max(1,round(fps*c['duration']))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    proc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(a.output)],stdin=subprocess.PIPE)
    try:
        for i in range(n):proc.stdin.write(render_frame(c,i/max(1,n-1)).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('FFmpeg failed')
    except BaseException:
        proc.kill();proc.wait();a.output.unlink(missing_ok=True);raise
if __name__=='__main__':main()
