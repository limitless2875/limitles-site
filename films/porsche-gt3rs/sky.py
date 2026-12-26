import cv2,numpy as np
im=cv2.imread('env/pano/evening_road_01.png')[...,:3].astype(np.float32)/255;im=cv2.resize(im,(4096,2048),interpolation=cv2.INTER_AREA)[:,::-1];im=np.roll(im,-int(.10*4096),1)
l=im**2.2;l=l/(1-.8*l);L=l.mean(2,keepdims=True)
H,W=L.shape[:2];v=(np.arange(H)/H)[:,None,None];el=(.5-v)*180
# separate cloud (neutral/bright) from blue sky
b=l[...,:1];r=l[...,2:];cl=np.clip((r/np.maximum(b,1e-3)-.35)/.6,0,1);cl=cv2.GaussianBlur(cl[...,0],(0,0),1.2)[...,None]
det=L/np.maximum(cv2.GaussianBlur(L[...,0],(0,0),60)[...,None],1e-3)
u=(np.arange(W)/W)[None,:,None];wh=np.exp(-((u-.515)/.075)**2)            # azimuth of the last glow
e=np.clip(el,0,90)/90
top=np.array([.105,.034,.009]);mid=np.array([.27,.115,.034]);hor=np.array([.25,.170,.085])   # BGR
sky=mid*(1-e)**2.2+top*(1-(1-e)**2.2);sky=sky+hor*np.exp(-np.clip(el,0,90)/7.)*.55
glow=np.array([.10,.42,1.25])*np.exp(-np.clip(el,0,90)/4.2)*wh*2.0+np.array([.10,.15,.30])*np.exp(-np.clip(el,0,90)/16)*wh*.9
sky=sky+glow
ce=np.exp(-np.clip(el,0,90)/26);cloudc=np.array([.055,.040,.036])+np.array([.085,.115,.27])*ce*(.12+1.25*wh);cl=np.clip((cl-.42)/.55,0,1)*.9
cl=cl*np.clip((el-5.5)/5,0,1);o=sky*(1-.88*cl)+cloudc*cl*np.clip(det,.45,1.9)**1.3
g=np.clip(-el/2,0,1);o=o*(1-g)+np.array([.03,.024,.02])*g
cv2.imwrite('env/dusk1.hdr',o.astype(np.float32));p=np.clip(o*1.6,0,None);p=(p/(1+p*.6))**.4545*255;cv2.imwrite('obj/look.jpg',cv2.resize(np.clip(p,0,255).astype(np.uint8)[:1100],(1800,483)))
