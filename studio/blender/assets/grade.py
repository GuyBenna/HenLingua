"""Raw reflectance -> graded colour map + water mask. python grade.py <name> <px per degree>"""
import sys,numpy as np; from PIL import Image; from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None; n=sys.argv[1]; P=int(sys.argv[2]); A=np.load(n+'.npy',mmap_mode='r'); H,W=A.shape[1:]; k=max(1,round(P/300)); kmpp=111/P*k
s=A[:,::k,::k].astype('f4')/1e4; none=s.max(0)==0; nir,g=s[3],s[1]; wat=none|((g-nir)/(g+nir+1e-4)>.02)&(nir<.16); 
if len(sys.argv)>3:
    bx=[float(v) for v in sys.argv[3:7]]; big=np.load('israel_sea.npy') if n!='nyc' else np.ones((10,10),bool); h,w=wat.shape; la=np.linspace(bx[3],bx[1],h); lo=np.linspace(bx[0],bx[2],w); sea=wat&(nd.maximum_filter(big,5)[np.clip(((34-la)*big.shape[0]/5).astype(int),0,big.shape[0]-1)][:,np.clip(((lo-33)*big.shape[1]/4).astype(int),0,big.shape[1]-1)])
else: lab,m=nd.label(wat); ids=np.unique(lab[none]); sea=np.isin(lab,ids[ids>0]); np.save(n+'_sea.npy',sea)
dist=nd.distance_transform_edt(sea)*kmpp
up=lambda a,o=1:np.asarray(Image.fromarray(a.astype('f4')).resize((W,H),Image.BICUBIC))
sm=np.clip(up(nd.gaussian_filter(sea.astype('f4'),.7)),0,1); ds=up(dist); w8=np.clip(up(nd.gaussian_filter(wat.astype('f4'),.6)),0,1)
sh=np.array([.030,.150,.165],'f4'); mid=np.array([.010,.062,.110],'f4'); dp=np.array([.004,.024,.060],'f4'); out=np.zeros((H,W,3),'u1')
for r in range(0,H,1000):
    a=A[:3,r:r+1000].astype('f4').transpose(1,2,0)/1e4; d=ds[r:r+1000,:,None]; q=np.exp(-d/1.6); t=np.exp(-d/9); see=dp*(1-t)+(mid*(1-q)+sh*q)*t
    v=np.clip(a,0,1); Y=(v@np.array([.3,.6,.1],'f4'))[...,None]; v=Y+(v-Y)*1.18; v=v*np.array([.93,.97,1.06],'f4'); v=np.clip(v,0,1); v=v**1.22*1.12; v=v/(1+.35*np.clip(v-.35,0,1)); m=sm[r:r+1000,:,None]; has=(a.max(-1,keepdims=True)>0); real=np.clip(1-d/2.2,0,1)*has*.6; se=see*(1-real)+v*real; v=v*(1-m)+se*m
    v=np.clip(v,0,1); v=np.where(v<.0031308,v*12.92,1.055*v**(1/2.4)-.055); out[r:r+1000]=(v*255+.5).astype('u1')
Image.fromarray(out).save(n+'_rgb.jpg',quality=95,subsampling=0); Image.fromarray((w8*255).astype('u1')).resize((W//2,H//2)).save(n+'_water.png'); print(n,out.shape)
