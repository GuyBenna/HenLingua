"""High-resolution pieces of ground, cut from the same imagery and graded like the big map. python patch.py <name> lon0 lat0 lon1 lat1 <px/deg>"""
import sys,subprocess,numpy as np,os; from PIL import Image; from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None; n=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6]); P=int(sys.argv[6]); py=sys.executable; H=os.path.dirname(os.path.abspath(__file__))
subprocess.run([py,H+'/fetch.py',n,*sys.argv[2:6],str(P)],check=True); subprocess.run([py,H+'/dem.py',n,*sys.argv[2:6],'11',str(min(1200,P//4))],check=True)
