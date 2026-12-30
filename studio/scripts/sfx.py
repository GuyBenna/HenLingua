"""Synthesises every sound effect in the project from scratch, so nothing needs a licence.
Run: python3 scripts/sfx.py   (needs numpy)   -> public/sfx/*.wav"""
import numpy as np, wave, os
SR=44100; OUT=os.path.join(os.path.dirname(__file__),'..','public','sfx'); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)
T=lambda d: np.arange(int(SR*d))/SR
def lp(x,fc,n=2):
    f=np.fft.rfft(x); w=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(f/(1+(w/fc)**(2*n))**.5,len(x))
def hp(x,fc,n=2): return x-lp(x,fc,n)
def bp(x,a,b): return hp(lp(x,b),a)
noise=lambda d: rng.standard_normal(int(SR*d))
def env(n,a,r):
    e=np.ones(n); a=int(a*SR); r=int(r*SR); e[:a]=np.linspace(0,1,a)**2; e[-r:]*=np.linspace(1,0,r)**2; return e
def loopable(x,f=.6):
    k=int(f*SR); y=x[:-k].copy(); w=np.linspace(0,1,k); y[:k]=y[:k]*w**.5+x[-k:]*(1-w)**.5; return y
def save(name,x,peak=.8):
    x=x/np.abs(x).max()*peak; w=wave.open(f'{OUT}/{name}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def sweep(f0,f1,d,curve=1.):
    t=T(d); f=f0*(f1/f0)**((t/d)**curve); return np.sin(2*np.pi*np.cumsum(f)/SR)

# beds (loopable)
t=T(8.6); prop=sum(np.sin(2*np.pi*78*k*t+k)/k**1.1 for k in range(1,9))*(1+.25*np.sin(2*np.pi*6.1*t)); save('bed_prop',loopable(prop*.5+lp(noise(8.6),500)*3),.5)
save('bed_jet',loopable(bp(noise(8.6),90,900)+.12*np.sin(2*np.pi*410*T(8.6))+.06*np.sin(2*np.pi*823*T(8.6))),.5)
w=noise(8.6); save('bed_wind',loopable(bp(w,150,700)*(1+.5*np.sin(2*np.pi*.23*t))+.4*bp(w,900,1600)*(1+np.sin(2*np.pi*.37*t+1))),.5)
save('bed_rain',loopable(hp(noise(8.6),1800)*.6+bp(noise(8.6),300,1500)*.5),.5)
def pad(freqs,d=12.6):
    t=T(d); return loopable(lp(sum(np.sin(2*np.pi*f*t+i)+.5*np.sin(2*np.pi*f*1.004*t)+.25*np.sin(4*np.pi*f*t) for i,f in enumerate(freqs)),1400)*(1+.18*np.sin(2*np.pi*.16*t)))
save('pad_tense',pad([55,82.4,110,130.8,164.8]),.5); save('pad_open',pad([65.4,98,130.8,196,246.9]),.5); save('pad_dark',pad([41.2,61.7,82.4,97.9]),.5)
def pulse(bpm,d=9.6,f=52):
    x=np.zeros(int(SR*d)); step=60/bpm
    for i in range(int(d/step)):
        tt=T(.35); k=np.sin(2*np.pi*(f*tt+18*(1-np.exp(-tt*28))/28*3))*np.exp(-tt*11); s=int(i*step*SR); x[s:s+len(k)]+=k[:len(x)-s]*(1 if i%4==0 else .6)
        h=hp(noise(.05),6000)*np.exp(-T(.05)*90)*.10; s2=s+int(step/2*SR); 
        if s2+len(h)<len(x): x[s2:s2+len(h)]+=h
    return x
save('pulse_100',pulse(100),.7)
# one-shots
def whoosh(d,a,b):
    x=noise(d); n=len(x); out=np.zeros(n); k=24
    for i in range(k):
        c=(i+.5)/k; fc=a*(b/a)**c; g=np.exp(-((np.linspace(0,1,n)-c)/.12)**2); out+=bp(x,fc*.6,fc*1.5)*g
    return out*np.sin(np.pi*np.linspace(0,1,n))**1.3
save('whoosh',whoosh(.7,300,2600)); save('whoosh_low',whoosh(1.3,90,700)); save('whoosh_down',whoosh(1.0,2400,160))
save('tick',hp(noise(.03),2500)*np.exp(-T(.03)*200)+.5*np.sin(2*np.pi*2100*T(.03))*np.exp(-T(.03)*160),.6)
save('blip',np.sin(2*np.pi*1180*T(.09))*env(len(T(.09)),.004,.05),.4)
c=T(1.1); save('chime',(np.sin(2*np.pi*784*c)+.4*np.sin(2*np.pi*1568*c))*np.exp(-c*4)*env(len(c),.004,.1),.5)
def caution(): # three-stroke master caution
    seg=np.concatenate([(np.sign(np.sin(2*np.pi*f*T(.11)))*.3+np.sin(2*np.pi*f*T(.11)))*env(len(T(.11)),.004,.02) for f in (1000,800)]); return lp(np.tile(np.concatenate([seg,np.zeros(int(.03*SR))]),4),3800)
save('caution',caution(),.5)
h=T(1.6); reed=sum(np.sin(2*np.pi*438*k*h*(1+.004*np.sin(2*np.pi*31*h)))/k for k in range(1,14)); save('stall_horn',bp(reed+.3*noise(1.6),350,4200)*env(len(h),.12,.15),.5)
sp=sweep(520,45,3.4,.8)+.4*sweep(1040,92,3.4,.8); save('spool_down',(sp*.5+bp(noise(3.4),80,900)*1.2)*np.linspace(1,0,len(sp))**1.4)
b=T(1.6); save('boom',(np.sin(2*np.pi*np.cumsum(70*np.exp(-b*3)+32)/SR)*np.exp(-b*3.2)+lp(noise(1.6),160)*4*np.exp(-b*5)))
d=4.2; tt=T(d); th=lp(noise(d),190,1)*(np.exp(-tt*1.1)+.8*np.exp(-((tt-.8)/.25)**2)+.5*np.exp(-((tt-1.9)/.4)**2)); cr=hp(noise(d),900)*np.exp(-tt*16)*.35; save('thunder',th*6+cr,.95)
save('power_off',np.concatenate([hp(noise(.02),800)*.8,sweep(900,60,.5,.6)*np.linspace(1,0,int(SR*.5))**2]),.6)
s=noise(.9); m=np.abs(np.sin(2*np.pi*3.4*T(.9)))**.6; save('pencil',bp(s,2200,7000)*m*env(len(s),.03,.08),.35)
save('stamp',lp(noise(.25),420)*np.exp(-T(.25)*26)*5+hp(noise(.25),1500)*np.exp(-T(.25)*70)*.3,.85)
save('touchdown',np.concatenate([bp(noise(.5),700,3200)*np.exp(-T(.5)*6),np.zeros(int(.02*SR)),lp(noise(.9),220)*4*np.exp(-T(.9)*3)]),.8)
save('riser',whoosh(1.8,120,3800)*np.linspace(.1,1,int(SR*1.8))**1.5,.7)
print(sorted(os.listdir(OUT)))
