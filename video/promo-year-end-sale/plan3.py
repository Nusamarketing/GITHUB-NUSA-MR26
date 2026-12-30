# susunan masa, trek suara (VO + klip), bingkai klip
import subprocess as sp,json,numpy as np,wave,os
sr=48000
def au(f,ln=None):
    a=['-af',f'highpass=f=80,loudnorm=I=-15:TP=-2:LRA=7,aresample={sr}'];return np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f]+a+['-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
V=au('src/t.mp3');H=au('src/h.mp3');P=[]
A=15.8;L=[('azrin',2.42),('razin',4.1),('intan',4.2),('noraini',2.52),('anita',3.46)]
def fade(s,d=.012):
    k=int(d*sr);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);return s
P.append((0,H[:int(15.8*sr)]));t=A;C=[]
for n,d in L:
    N=round(d*30);d=N/30;os.makedirs(f'work/clf/{n}',exist_ok=True)
    sp.run(['ffmpeg','-v','error','-y','-i',f'cl/{n}.mov','-frames:v',str(N),'-vf','scale=in_color_matrix=bt470bg:in_range=tv:out_color_matrix=bt601:out_range=pc','-q:v','1',f'work/clf/{n}/%03d.jpg'],check=True)
    P.append((t,au(f'cl/{n}.mov')[:int(d*sr)]));C.append([n,round(t,4),round(t+d,4),len(os.listdir(f'work/clf/{n}'))]);t+=d
def q(x,lo,hi): # titik paling senyap
    r=[(np.abs(V[int(u*sr):int((u+.02)*sr)]).mean(),u) for u in np.arange(lo,hi,.01)];return min(r)[1]+.01
c1,c2,c3=q(10.0,10,10.24),q(11.9,11.7,12.05),q(13.8,13.6,13.9)
B=t;P.append((B,V[int(5.88*sr):int(c1*sr)]));p1=B+c1-5.88+.1;S=2.6
P+= [(p1,V[int(c1*sr):int(c2*sr)]),(p1+S,V[int(c2*sr):int(c3*sr)]),(p1+2*S,V[int(c3*sr):int(16.0*sr)])]
W=p1+3*S;C0=W+.15;P.append((C0,H[int(16.36*sr):]));T=round(C0+28.2-16.36+2.6,1)
x=np.zeros(int(T*sr))
for s,a in P:
    a=fade(a.copy());i=int(s*sr);a=a[:len(x)-i];x[i:i+len(a)]+=a
o=wave.open('work/voice3.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
J=dict(A=A,clips=C,B=B-5.88,p1=p1,S=S,W=W,C=C0-16.36,T=T,clipEnd=t);open('work/plan3.js','w').write('const PL='+json.dumps(J,default=float));json.dump(J,open('work/plan3.json','w'),default=float);print(J,c1,c2,c3)
