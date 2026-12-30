"""Satellite mosaic: python fetch.py <name> lon0 lat0 lon1 lat1 <pixels per degree>. Missing tiles stay 0."""
import sys,os,numpy as np,rasterio,concurrent.futures as cf
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY='3')
n,x0,y0,x1,y1,P=sys.argv[1],*map(float,sys.argv[2:6]),int(sys.argv[6]); W=round((x1-x0)*P); H=round((y1-y0)*P); A=np.zeros((4,H,W),'uint16')
T=[(la,lo) for la in range(int(np.floor(y0)),int(np.ceil(y1))) for lo in range(int(np.floor(x0)),int(np.ceil(x1)))]
def one(t):
    la,lo=t; b=la//3*3; q=lambda v,p,m,w:f"{p if v>=0 else m}{abs(v):0{w}d}"
    u=f"https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{q(la,'N','S',2)}/ESA_WorldCover_10m_2021_v200_{q(la,'N','S',2)}{q(lo,'E','W',3)}_S2RGBNIR.tif"
    a0,a1,b0,b1=max(x0,lo),min(x1,lo+1),max(y0,la),min(y1,la+1)
    try:
        with rasterio.open(u) as d: 
            r0,r1=round((y1-b1)*P),round((y1-b0)*P); c0,c1=round((a0-x0)*P),round((a1-x0)*P)
            A[:,r0:r1,c0:c1]=d.read([1,2,3,4],window=from_bounds(a0,b0,a1,b1,d.transform),out_shape=(4,r1-r0,c1-c0),resampling=rasterio.enums.Resampling.average); return 1
    except rasterio.errors.RasterioIOError as e: return 0
with cf.ThreadPoolExecutor(10) as ex: k=sum(ex.map(one,T))
np.save(n+'.npy',A); print(n,A.shape,k,'of',len(T))
