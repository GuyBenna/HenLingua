"""python dem.py <name> lon0 lat0 lon1 lat1 <zoom> <px per degree>  -> <name>_dem.npy on a regular lat/lon grid (metres, north up)"""
import sys,math,os,io,numpy as np,urllib.request,concurrent.futures as cf; from PIL import Image; from scipy.ndimage import map_coordinates
n,x0,y0,x1,y1,z,P=sys.argv[1],*map(float,sys.argv[2:6]),int(sys.argv[6]),int(sys.argv[7]); N=2**z
X=lambda lo:(lo+180)/360*N; Y=lambda la:(1-np.log(np.tan(np.radians(la))+1/np.cos(np.radians(la)))/math.pi)/2*N
a,b,c,d=int(X(x0)),int(X(x1)),int(Y(y1)),int(Y(y0)); M=np.zeros(((d-c+1)*256,(b-a+1)*256),'f4')
def g(t):
    x,y=t; p=f'dem/{z}-{x}-{y}.png'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=40).read())
    q=np.asarray(Image.open(p).convert('RGB')).astype('f4'); M[(y-c)*256:(y-c+1)*256,(x-a)*256:(x-a+1)*256]=q[...,0]*256+q[...,1]+q[...,2]/256-32768
with cf.ThreadPoolExecutor(16) as ex: list(ex.map(g,[(x,y) for x in range(a,b+1) for y in range(c,d+1)]))
H,W=round((y1-y0)*P)+1,round((x1-x0)*P)+1; la=np.linspace(y1,y0,H); lo=np.linspace(x0,x1,W); yy=(Y(la)-c)*256-.5; xx=(X(lo)-a)*256-.5
G=map_coordinates(M,np.meshgrid(yy,xx,indexing='ij'),order=1,mode='nearest'); np.save(n+'_dem.npy',G.astype('f4')); print(n,G.shape,G.min(),G.max())
