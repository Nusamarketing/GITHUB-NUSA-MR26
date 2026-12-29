import json,subprocess,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';SRC=R+'src/'
# audio segments: file,in,out,tempo,start
A=[('vo-syalala.mp3',.05,19.40,1.0),('vo-syalala-2.mp3',.12,10.55,1.1),('s02.mp4',72.10,84.78,1.0),('vo-syalala.mp3',19.45,21.30,1.0),('s02.mp4',22.80,31.50,1.0),('s02.mp4',36.72,44.50,1.0),('s02.mp4',47.62,51.45,1.0),('s02.mp4',53.36,60.14,1.0),('vo-syalala-2.mp3',10.68,16.48,1.05),('vo-syalala.mp3',21.36,33.84,1.0),('vo-syalala-cta.mp3',.04,3.84,1.0)]
st=[];t=0
for f,a,b,k in A: st.append(t); t+=(b-a)/k+(.06 if f!='x' else 0)
TOTAL=round(t+1.0,2)
# masa dalam skrip di bawah ikut VO lama (Aisyah); M menukarnya ke masa perkataan yang sama dalam VO Syalala
M={0:([0,1,1.52,2.72,4,5.2,6.6,6.72,7.68,8.56,9.76,11.1,11.2,12.08,13.28,14.04,15.6,15.68,16.48,17.8,18.8,20.1,20.12,21.76,22.67],
      [.05,.897,1.337,2.257,3.457,4.417,5.6,5.697,6.497,7.057,8.177,9.4,9.457,10.177,11.137,11.777,13.2,13.297,13.937,15.057,15.937,17.2,17.377,18.497,19.40]),
   3:([20.32,21.08,22.42],[19.45,20.097,21.30]),
   9:([84.7,86.2,87.8,88.0,88.88,91.5,91.8,93.2,96.3,98.9,99.25],[21.36,22.657,23.72,23.777,24.657,26.95,27.048,28.737,31.377,32.6,33.84])}
def conv(i,x):
    if i not in M: return x
    a,b=M[i]
    for j in range(len(a)-1):
        if x<=a[j+1]: return b[j]+(x-a[j])*(b[j+1]-b[j])/(a[j+1]-a[j])
    return b[-1]
at=lambda i,x:st[i]+(conv(i,x)-A[i][1])/A[i][3]
C=[]
def cap(i,txts,end):   # txts: [(srctime,text)]
    for j,(x,s) in enumerate(txts):
        e=txts[j+1][0] if j+1<len(txts) else end
        C.append([round(at(i,x),3),round(at(i,e),3),s])
cap(0,[(0,'Apa sebenarnya'),(1,'berlaku dalam *badan*'),(2.72,'bila anda amalkan'),(4,'*MR-26* setiap hari?'),(6.72,'Sebaik *kapsul* larut'),(8.56,'*4* bahan utama'),(9.76,'dilepaskan'),(11.2,'*Kunyit*'),(12.08,'*Peria katak*'),(13.28,'*Halia*'),(14.04,'dan *Vitamin C*'),(15.68,'Ia *diserap*'),(16.48,'melalui *usus*'),(17.8,'lalu masuk ke'),(18.8,'*aliran darah*'),(20.12,'Tapi apa kaitannya'),(21.76,'dengan *gula?*')],22.67)
cap(2,[(72.1,'Bila *metabolisme*'),(72.86,'you dah *reset*'),(73.72,'ataupun dah pulih'),(75.08,'you dah jumpa balik'),(76.05,'*kunci* dia'),(76.64,'You boleh buka'),(77.08,'*pintu* ni'),(77.98,'So *gula* boleh masuk'),(79.28,'dan *kilang* boleh'),(80.58,'hasilkan *tenaga*')],81.45)
cap(3,[(20.32,'Jom dengar'),(21.08,'*pengalaman* pengguna')],22.42)
cap(4,[(22.8,'Selepas saya'),(23.56,'mengamalkan *MR-26* ni'),(25.5,'kalau dalam masa'),(25.96,'*5 hari* tu'),(26.7,'perubahan pada saya'),(28.08,'ada sedikit'),(28.88,'nampak macam'),(29.64,'badan saya ni'),(30.94,'macam *sihat*')],31.5)
cap(5,[(36.72,'Selepas *2 minggu*'),(38.16,'badan saya dah rasa'),(39.18,'macam *ringan*'),(40.28,'rasa macam *cergas*'),(41.56,'Saya boleh'),(41.9,'naik *tangga* cepat'),(43.22,'Badan pun tak rasa'),(44.05,'*mengah*')],44.5)
cap(6,[(47.62,'Bila dah menghampiri'),(48.94,'*bulan yang ke-2*'),(50.28,'dah turun'),(50.74,'pada *6*')],51.45)
cap(9,[(84.7,'Jadi amalkan'),(86.2,'secara *konsisten*')],87.8)
cap(9,[(88.0,'Sekurang-kurangnya'),(88.88,'*45 hingga 60* hari')],91.5)
cap(1,[(.16,'Bila *sel* kurang'),(1.12,'respon kepada *insulin*'),(2.96,'*gula* susah nak'),(4.2,'masuk ke dalam *sel*'),(5.6,'Jadi *gula*'),(6.64,'*terkumpul* dalam darah'),(8.24,'dan badan pun'),(9.12,'cepat rasa *letih*')],10.5)
cap(8,[(10.72,'Cara amalkan pun'),(11.68,'*mudah!*'),(12.56,'*2 kapsul*'),(13.24,'selepas *sarapan*'),(14.32,'dan *2 kapsul*'),(15.28,'selepas *makan malam*')],16.48)
C=[c for c in C if not at(2,72.0)<=c[0]<at(2,74.95)]  # Dr. Wawi bingkai penuh: guna sari kata asal rakaman
L=[]  # badges: start,end,type,args
s=lambda i,x:round(at(i,x),3)
L+= [[0.05,s(0,6.6),'title',['APA BERLAKU DALAM BADAN','BILA AMALKAN MR-26','SETIAP HARI?']],
 [s(0,8.5),s(0,11.1),'num',['4','BAHAN UTAMA']],
 [s(0,11.2),s(0,12.08),'num',['KUNYIT','MAXICUMA™']],[s(0,12.08),s(0,13.28),'num',['PERIA KATAK','BITTER MELON™']],[s(0,13.28),s(0,14.04),'num',['HALIA','GINGEREN™']],[s(0,14.04),s(0,15.6),'num',['VITAMIN C','LIPOSOMAL']],
 [s(0,16.4),s(0,17.75),'num',['USUS','PENYERAPAN']],[s(0,18.6),s(0,20.05),'num',['DARAH','ALIRAN KE SELURUH BADAN']],[s(0,20.12),s(0,22.67),'num',['GULA','DI LUAR SEL']],
 [s(2,75.9),s(2,77.6),'num',['INSULIN','= KUNCI PINTU SEL']],[s(2,78),s(2,79.4),'num',['GULA','MASUK KE DALAM SEL']],[s(2,79.5),s(2,81.5),'num',['TENAGA','DIHASILKAN DALAM SEL']],
 [s(3,20.32),s(3,22.42),'title',['PENGALAMAN SEBENAR','PENGGUNA MR-26']],
 [s(4,22.8),s(6,51.45),'who',['Razin Deman','PENGALAMAN PENGGUNA']],
 [s(4,22.8),s(4,31.5),'seam',['5','HARI']],[s(5,36.72),s(5,44.5),'seam',['2','MINGGU']],[s(6,47.62),s(6,51.45),'seam',['2','BULAN KE-']],
 [s(5,39.18),s(5,44.5),'chk',['RINGAN',0]],[s(5,40.7),s(5,44.5),'chk',['CERGAS',1]],[s(5,42),s(5,44.5),'chk',['NAIK TANGGA CEPAT',2]],
 [s(9,88.0),s(9,91.7),'num',['45–60','HARI SECARA KONSISTEN']],
 [s(9,91.75),TOTAL+1,'end',[s(9,91.8),s(9,93.2),s(9,96.3),s(10,.07),s(10,1.04)]]]
L+=[[s(1,.5),s(1,2.9),'num',['SEL','KURANG RESPON']],[s(1,3.0),s(1,5.5),'num',['PINTU TUTUP','GULA SUSAH MASUK']],[s(1,5.6),s(1,8.15),'num',['GULA','TERKUMPUL DALAM DARAH']],[s(1,8.25),s(1,10.5),'num',['LETIH','BADAN KURANG TENAGA']],
 [s(8,12.56),s(8,14.27),'num',['2 KAPSUL','SELEPAS SARAPAN']],[s(8,14.32),s(8,16.48),'num',['2 KAPSUL','SELEPAS MAKAN MALAM']]]
Lx=[x for x in L]
for x in Lx:
    if x[2]=='seam' and x[3][1]=='BULAN KE-': x[3]=['KE-2','BULAN']
json.dump(dict(total=TOTAL,caps=C,layers=L),open(R+'work/plan.json','w'),ensure_ascii=False)
# video cuts: end time, clip, in, mode
V=[]
def v(end,clip,i,mode='full',bot=None): V.append((round(end*30),clip,i,mode,bot))
v(.85,'pack',0);v(1.75,'stomach',.4);v(2.55,'villi',.4);v(3.35,'cell',4.2);v(4.15,'vessel',1);v(5.0,'body',1);v(s(0,6.65),'pack',2)
v(s(0,11.15),'stomach',.15)
v(s(0,12.08),'img:ing-maxicuma',0);v(s(0,13.28),'img:ing-bittermelon',0);v(s(0,14.04),'img:ing-gingeren',0);v(s(0,15.62),'img:ing-vitc',0)
v(s(0,17.78),'villi',.8);v(s(0,20.08),'vessel',2.4);v(s(0,22.67)+.06,'cell_x',0)
v(s(1,5.55),'cell_x',2.2);v(s(1,8.18),'vessel_x',0);v(s(1,10.55)+.06,'body',3,'dim')
v(s(2,74.95),'s02',72.10,'wawi');v(s(2,81.5),'cell',1.6);v(s(3,20.32),'s02',81.5,'wawi')
v(s(4,22.8),'body',0)
v(s(4,31.5)+.06,'s02',22.8,'split',('stomach',1.2,'villi',0));v(s(5,44.5)+.06,'s02',36.72,'split',('vessel',0,'body',2));v(s(7,53.36),'s02',47.62,'split',('cell',5,None,0))
v(s(8,10.68),'s02',53.36,'wawi');v(s(8,12.5),'pack',1);v(s(8,14.3),'dose',0);v(s(9,84.7),'dose_x',0)
v(s(9,88),'pack',3);v(s(9,91.75),'pack',.2,'zoom');v(TOTAL,'red',0)
json.dump(V,open(R+'work/cuts.json','w'));json.dump([(f,a,b,k,x) for (f,a,b,k),x in zip(A,st)],open(R+'work/aud.json','w'))
print(TOTAL,[round(x,2) for x in st]);p=0
for x in V: print(round(p/30,2),round(x[0]/30,2),x[1:],); p=x[0]
