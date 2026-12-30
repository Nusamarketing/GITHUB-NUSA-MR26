import numpy as np,json,wave,sys
sr=48000;T=float(sys.argv[1]);n=int(T*sr);rng=np.random.default_rng(5);E=json.load(open('ev.json'))
bpm=126;b=60/bpm;f=lambda m:440*2**((m-69)/12);tt=lambda d:np.arange(int(d*sr))/sr
def mk():return np.zeros((n,2))
def add(x,t,s,g=1,pan=0):
    i=int(t*sr)
    if 0<=i<n:s=s[:n-i];x[i:i+len(s),0]+=s*g*(1-pan*.6);x[i:i+len(s),1]+=s*g*(1+pan*.6)
def band(s,lo,hi):
    F=np.fft.rfft(s);q=np.fft.rfftfreq(len(s),1/sr);return np.fft.irfft(F/(1+(q/hi)**6)*(1-1/(1+(q/lo)**4)) if lo else F/(1+(q/hi)**6),len(s))
def kick():t=tt(.3);return np.sin(2*np.pi*(50*t+6*(1-np.exp(-t*32))))*np.exp(-t*11)
def clap():t=tt(.2);return band(rng.standard_normal(len(t)),900,5000)*(np.exp(-t*24)+.6*np.exp(-abs(t-.012)*300))
def hat(d=60):t=tt(.08);return band(rng.standard_normal(len(t)),7000,16000)*np.exp(-t*d)
def saw(m,d,k=9,det=0):
    t=tt(d);return sum(np.sin(2*np.pi*f(m+det)*h*t)/h*np.exp(-h*.18) for h in range(1,k))
def stab(c):t=tt(.32);s=sum(saw(m,.32,8,d) for m in c for d in(-.07,.07));return s*np.exp(-t*9)*np.minimum(1,t/.004)/len(c)
def bass(m):t=tt(b*.46);return saw(m,b*.46,5)*np.minimum(1,t/.005)*np.minimum(1,(b*.46-t)/.03)
def lead(m):t=tt(.4);return (np.sin(2*np.pi*f(m)*t)+.35*np.sin(4*np.pi*f(m)*t)+.15*np.sin(6*np.pi*f(m)*t))*np.exp(-t*9)*np.minimum(1,t/.003)
m=mk();ch=[(60,64,67),(55,59,62),(57,60,64),(53,57,60)];rt=[36,43,45,41]
mel=[76,79,84,79,76,79,83,79, 74,79,83,79,74,79,81,79, 76,81,84,81,76,81,84,88, 77,81,84,81,77,81,79,77]
nb=int(T/(4*b))+1
for i in range(nb):
    t0=i*4*b;c=ch[i%4]
    bk=E.get('b') or (27.1,30);brk=bk[0]<=t0+2*b<bk[1]  # bahagian "tapi cepat" lebih tegang
    for q in range(4):
        add(m,t0+q*b,kick(),.62)
        if q%2 and not brk:add(m,t0+q*b,clap(),.32)
        add(m,t0+(q+.5)*b,hat(35),.16,.2);add(m,t0+(q+.25)*b,hat(),.06,-.3);add(m,t0+(q+.75)*b,hat(),.06,-.3)
        add(m,t0+(q+.5)*b,bass(rt[i%4]),.2);add(m,t0+(q+.0)*b,bass(rt[i%4]),.1)
    for q in(0,1.5,3) if not brk else (0,1,2,3):add(m,t0+q*b,stab(c),.12)
    if t0>3 and not brk:
        for q in range(8):add(m,t0+q*b/2,lead(mel[(i%4)*8+q]),.06,(-1)**q*.6)
for i in range(n//sr):pass
m*=np.minimum(1,np.maximum(0,(T-np.arange(n)/sr)/1.2))[:,None]
if E.get('q'):
    u=np.arange(n)/sr;a,z=E['q'];m*=(1-.6*np.clip((u-a)/.25,0,1)*np.clip((z-u)/.25,0,1))[:,None] # rendah di bawah klip pengguna
x=mk()
def whoosh(d=.4,c=1300):
    s=band(rng.standard_normal(int(d*sr)),c/3,c*2.5);u=np.linspace(0,1,len(s));return s/abs(s).max()*np.sin(np.pi*u**1.6)**2
def boom():t=tt(.55);return np.sin(2*np.pi*(42*t+4*(1-np.exp(-t*22))))*np.exp(-t*7)+.25*band(rng.standard_normal(len(t)),300,3500)*np.exp(-t*28)
def popp():t=tt(.09);return np.sin(2*np.pi*(480*t+1000*t*t))*np.exp(-t*42)
def ding(ms):t=tt(1.1);return sum(np.sin(2*np.pi*f(q)*t)*np.exp(-t*5)+.3*np.sin(2*np.pi*f(q)*2.76*t)*np.exp(-t*11) for q in ms)/len(ms)
for c in E['c']:add(x,c-.22,whoosh(),.3)
for h in E['h']:add(x,h+.1,boom(),.42)
last=-1
for q in sorted(E['p']):
    if q-last>.07:add(x,q+.04,popp(),.17,rng.uniform(-.5,.5));last=q
for t,ms in E.get('d') or ((11.5,(84,88,91)),(13.7,(79,84,88)),(24.25,(84,88,91)),(31.95,(84,91,96))):add(x,t,ding(ms),.22)
def w(p,a):
    o=wave.open(p,'wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
w('music.wav',m*.8/abs(m).max());w('sfx.wav',x*.8/max(.8,abs(x).max()))
