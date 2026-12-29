import numpy as np,json,wave
sr=48000;T=json.load(open('plan.json'))['total'];n=int(T*sr);x=np.zeros((n,2));import os
N=json.load(open('n.json')) if os.path.exists('n.json') else 0
rng=np.random.default_rng(3+N);bpm=[104,110,96,106,100][N];b=60/bpm
def add(t,s,g=1,pan=0):
    i=int(t*sr)
    if i>=n or i<0:return
    s=s[:n-i];x[i:i+len(s),0]+=s*g*(1-pan*.5);x[i:i+len(s),1]+=s*g*(1+pan*.5)
f=lambda m:440*2**((m-69)/12)
def pad(ms,d):
    t=np.arange(int((d+.6)*sr))/sr;e=np.minimum(1,t/.5)*np.minimum(1,(d+.6-t)/.6);s=0
    for m in ms:
        for k,a in((1,1),(2,.35),(3,.12)):s=s+a*np.sin(2*np.pi*f(m)*k*t+rng.random()*6)*(1+.15*np.sin(2*np.pi*.4*t+m))
    return s*e/len(ms)
def pl(m):t=np.arange(int(.5*sr))/sr;return (np.sin(2*np.pi*f(m)*t)+.4*np.sin(4*np.pi*f(m)*t)*np.exp(-t*12))*np.exp(-t*8)*np.minimum(1,t/.004)
def kick():t=np.arange(int(.28*sr))/sr;return np.sin(2*np.pi*(48*t+5.5*(1-np.exp(-t*30))))*np.exp(-t*13)
def hat():t=np.arange(int(.05*sr))/sr;return np.diff(rng.standard_normal(len(t)+1))*np.exp(-t*90)
ch=[[(45,57,60,64),(41,53,57,60),(48,55,60,64),(43,55,59,62)],[(48,55,60,64),(43,55,59,62),(45,57,60,64),(41,53,57,60)],[(38,53,57,62),(46,53,58,62),(41,53,57,60),(48,55,60,64)],[(43,55,59,62),(40,55,59,64),(48,55,60,64),(50,54,57,62)],[(41,53,57,60),(43,55,59,62),(45,57,60,64),(48,55,60,64)]][N];bar=4*b;t=0;i=0
while t<T:
    c=ch[i%4];add(t,pad(c,bar),.16)
    for q in range(8):add(t+q*b/2,pl(c[1+[0,1,2,1,0,2,1,2][q]]+12),.075,(-1)**q*.5)
    if t>5.5:
        for q in range(4):add(t+q*b,kick(),.3 if q%2==0 else .16);add(t+(q+.5)*b,hat(),.035,.3)
    t+=bar;i+=1
def whoosh():
    L=int(.42*sr);t=np.arange(L)/L;w=np.fft.rfft(rng.standard_normal(L));fr=np.fft.rfftfreq(L,1/sr);w*=np.exp(-((np.log(fr+1)-np.log(1100))/.75)**2);s=np.fft.irfft(w,L);return s/abs(s).max()*np.sin(np.pi*t)**2
def popp():t=np.arange(int(.09*sr))/sr;return np.sin(2*np.pi*(520*t+900*t*t))*np.exp(-t*45)
fx=x*0;x,fx=fx,x
for c in json.load(open('cuts.json'))[:-1]:add(c[0]/30-.2,whoosh(),.13)
for l in json.load(open('plan.json'))['layers']:add(l[0],popp(),.2)
mus=fx*np.minimum(1,(T-np.arange(n)/sr)/1.5)[:,None]
def w(p,a):
    o=wave.open(p,'wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
w('music.wav',mus*.8);w('sfx.wav',x)
