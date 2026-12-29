# mk.py <n> <outdir>: susun plan.json, cuts.json, aud.json untuk video siri n
import json,sys,os,re
n=int(sys.argv[1]);O=sys.argv[2];SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')
I=lambda x:('img:ing-'+x,0)
# shot: ([klip...],badge|None,[kapsyen]) ; klip=(nama,masa_mula[,mod])
S={
1:dict(k='k1',tempo=1.05,title=['DAH TIDUR CUKUP','TAPI MASIH LETIH?'],tn=1,shots=[
 ([('body',3,'dim'),('cell',4.6),('mito_x',1),('vessel',1),('mito',1.8)],None,['Dah makan,','dah *cukup tidur,*','tapi badan masih','cepat *letih?*']),
 ([('body',4.5,'dim')],None,['Mungkin bukan sebab','*kurang makan,*']),
 ([('cell_x',0)],['GULA','TAK SAMPAI KE DALAM SEL'],['tapi sebab *gula*','tak sampai ke','dalam *sel.*']),
 ([('mito',0)],['MITOKONDRIA','KILANG TENAGA DALAM SEL'],['Dalam setiap sel,','ada *kilang* kecil','bernama *mitokondria.*']),
 ([('cell',5.8)],['TENAGA','DIHASILKAN DARIPADA GULA'],['Kilang ni tukar','*gula* jadi *tenaga.*']),
 ([('cell_x',2)],['PINTU TUTUP','SEL KURANG RESPON'],['Tapi bila sel','kurang respon','kepada *insulin,*','pintu sel','susah nak *buka.*']),
 ([('vessel_x',0)],['GULA','TERSEKAT DI LUAR'],['Gula *tersekat*','di luar,']),
 ([('mito_x',0)],['KILANG','KURANG BAHAN BAKAR'],['kilang pula','kurang *bahan bakar.*']),
 ([('body',3,'dim')],['LESU','BADAN KURANG TENAGA'],['Sebab tu,','buat kerja sikit,','badan dah *lesu.*']),
 ([('burst',.2)],['4','BAHAN UTAMA'],['Empat bahan','dalam *MR-26*']),
 ([('pack',0)],None,['diformulasi untuk','sokong kesihatan','*metabolik* anda.'])],
 wawi=(67.78,79.95,230,[(77.25,79.95,'mito',.9,['LEBIH BERTENAGA','BILA GULA JADI TENAGA'],[(77.3,'Badan you akan'),(78.28,'rasa lebih *bertenaga*')])]),
 testi=[(3.72,14.36),(14.92,17.66),(21.66,25.3),(27.62,32.76)]),
2:dict(k='k2',tempo=1.04,title=['TERJAGA TENGAH MALAM?','TANGAN & KAKI KEBAS?'],tn=2,shots=[
 ([('night',0),('kidney',1),('night',2)],None,['Tengah malam *terjaga,*','pergi *tandas.*','Baru nak lelap,','*terjaga* lagi.']),
 ([('nerve',.5),('nerve_x',1.5)],None,['Tangan dan kaki','pula rasa *kebas.*']),
 ([('body',2)],None,['Kenapa jadi','macam ni?']),
 ([('vessel_x',0)],['GULA TINGGI','DALAM DARAH'],['Bila *gula* dalam','darah tinggi,']),
 ([('kidney',0)],['BUAH PINGGANG','KERJA LEBIH KUAT'],['*buah pinggang* kena','kerja lebih kuat,']),
 ([('kidney',1.9)],['GULA','DIBUANG MELALUI AIR KENCING'],['untuk buang gula','*berlebihan* melalui','air kencing.']),
 ([('night',.6)],['KERAP','KE TANDAS'],['Sebab tu *kerap*','ke tandas.']),
 ([('nerve',0)],['SARAF','HANTAR ISYARAT KE OTAK'],['Lama-kelamaan,','gula yang *tinggi* juga']),
 ([('nerve_x',0)],['SARAF HALUS','DI TANGAN & KAKI'],['boleh ganggu','*saraf halus* di','tangan dan kaki.']),
 ([('nerve_x',1.9)],['KEBAS','ISYARAT SARAF TERGANGGU'],['Itu yang boleh','buat kita rasa *kebas.*']),
 ([('pack',1)],None,['Jadi,','jaga *metabolisme*','dari dalam.'])],
 wawi=(59.36,69.2,230,[(61.05,62.72,'lipo',.6,['VITAMIN C','LIPOSOMAL'],[(61.1,'ada *liposomal*'),(62.02,'vitamin C')])]),
 testi=[(3.68,17.98),(25.8,31.25),(32.9,36.58),(37.6,43.6)]),
3:dict(k='k3',kw='k4',tempo=1.05,title=['SEBELUM BELI SUPPLEMENT','TENGOK ISI KAPSULNYA'],tn=1,shots=[
 ([('burst',.45),I('maxicuma'),I('bittermelon'),I('gingeren'),I('vitc'),('pack',1)],None,['Sebelum anda percaya','mana-mana *supplement,*','tengok dulu apa ada','dalam *kapsulnya.*']),
 ([('burst',0)],['4','BAHAN UTAMA'],['Dalam *MR-26,*','ada *empat*','bahan utama.']),
 ([I('maxicuma')],['MAXICUMA™','EKSTRAK KUNYIT'],['Pertama,','*Maxicuma,*','ekstrak *kunyit.*']),
 ([('villi',.2)],['KURKUMIN BIASA','SUSAH DISERAP BADAN'],['*Kurkumin* biasa','susah diserap badan,']),
 ([('stomach',1.3)],['EKSTRAK','BENTUK YANG PENTING'],['jadi bentuk *ekstrak*','memang penting.']),
 ([I('bittermelon')],['PERIA KATAK','BITTER MELON™'],['Kedua,','*peria katak,*']),
 ([('vessel',1)],['DIKAJI','SOKONG KAWALAN GULA'],['yang dikaji untuk','sokong kawalan *gula.*']),
 ([I('gingeren')],['GINGEREN™','EKSTRAK HALIA'],['Ketiga,','*Gingeren,*','ekstrak *halia.*']),
 ([I('vitc')],['VITAMIN C','LIPOSOMAL'],['Dan keempat,','*Vitamin C*','liposomal.']),
 ([('lipo',0)],['LIPOSOMAL','DIBALUT LAPISAN LEMAK'],['Vitamin C ni','dibalut *lapisan*','*lemak halus,*','untuk bantu *penyerapan.*']),
 ([('pack',2)],None,['Empat bahan,','satu *formula,*','untuk sokong','kesihatan *metabolik*','anda.'])],
 wawi=(46.22,55.95,1000,[(49.72,51.45,'burst',1.3,['4 BIOAKTIF','DALAM SATU FORMULA'],[(49.78,'So dengan adanya'),(50.6,'*4 bioaktif* ini')])]),
 testi=[(3.8,8.18),(17.24,19.2),(19.4,29.88),(29.98,35.1)]),
4:dict(k='k4',kw='k3',tempo=1.03,title=['LEPAS MAKAN NASI','APA JADI DALAM BADAN?'],tn=2,shots=[
 ([('rice',.6)],None,['Lepas makan','sepinggan *nasi putih,*']),
 ([('stomach',1),('vessel_x',.6),('liver',2)],None,['apa jadi dalam','*badan* anda?']),
 ([('rice',1.7)],['GULA','DARIPADA NASI'],['Nasi *dicerna*','jadi *gula,*']),
 ([('vessel_x',0)],['DARAH','GULA MASUK KE SINI'],['lalu masuk ke','dalam *darah.*']),
 ([('cell',1.2)],['INSULIN','= KUNCI PINTU SEL'],['*Insulin* pula','jadi *kunci* yang','buka pintu sel,']),
 ([('cell',4.6)],['TENAGA','GULA MASUK KE DALAM SEL'],['supaya gula boleh','masuk dan jadi','*tenaga.*']),
 ([('cell_x',3)],['PINTU TUTUP','SEL KURANG RESPON'],['Tapi bila sel','kurang respon','kepada *insulin,*']),
 ([('vessel_x',.3)],['GULA','BERLEGAR LAMA DALAM DARAH'],['gula *berlegar* lama','dalam darah.']),
 ([('liver',0)],['HATI','SIMPAN SEBAGAI LEMAK'],['Gula yang *berlebihan,*','hati simpan','sebagai *lemak.*']),
 ([('body',4)],['NAIK SEKALI','GULA, LEMAK & TEKANAN DARAH'],['Lama-kelamaan,','gula, *lemak* dan','tekanan darah','boleh naik sekali.']),
 ([('vessel',2)],['3 SERANGKAI','GULA, LEMAK & TEKANAN DARAH'],['Sebab tu orang','panggil,','*tiga serangkai.*'])],
 wawi=(66.6,78.35,230,[(72.25,75.68,'cell',4,['GULA','BOLEH MASUK KE DALAM SEL'],[(72.32,'So you punya *gula*'),(73.2,'yang you consume tu'),(74.3,'dah boleh masuk'),(75.08,'ke dalam *sel*')])]),
 testi=[(3.74,10.5),(16.1,23.5),(23.62,30.15)])}[n]
A=[];t=0;C=[];L=[];V=[]
def seg(f,a,b,k=1.0):
    global t
    s=t;A.append((f,a,b,k,s));t+=(b-a)/k+.06;return lambda x:round(s+(x-a)/k,3)
def v(end,clip,i,mode='full'):V.append((round(end*30),clip,i,mode,None))
def caps(at,l,end):
    for j,(x,s) in enumerate(l):C.append([at(x),at(l[j+1][0] if j+1<len(l) else end),s])
# 1. VO baru
W=[w for w in json.load(open(f'{SRC}/n{n}b.json'))];W=W[next(i for i,w in enumerate(W) if w[0].endswith(']'))+1:]
at=seg(f'n{n}b.mp3',max(0,W[0][1]-.03),W[-1][2]+.12,S['tempo']);norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower());j=0;st=[]
for cl,bd,cp in S['shots']:
    st.append(W[j][1])
    for c in cp:
        ws=c.split();assert [norm(w) for w in ws]==[norm(w[0]) for w in W[j:j+len(ws)]],(c,W[j:j+len(ws)])
        C.append([at(W[j][1]),None,c]);j+=len(ws)
assert j==len(W);end=W[-1][2]+.12
for a,b in zip(C,C[1:]):a[1]=b[0]
C[-1][1]=at(end)
for q,(cl,bd,cp) in enumerate(S['shots']):
    a=at(st[q]) if q else 0;b=at(st[q+1]) if q+1<len(st) else t
    for m,c in enumerate(cl):v(a+(b-a)*(m+1)/len(cl),*c)
    if bd:L.append([a+.03,b-.02,'num',bd])
L.append([.05,at(st[S['tn']])-.02,'title',S['title']])
# 2. Dr. Wawi bingkai penuh + potongan 3D
a,b,y,cut=S['wawi'];kw=S.get('kw',S['k']);w=seg(kw+'.mp4',a,b);p=a
L.append([w(a)+.1,w(cut[0][0] if cut[0][0]-a>1 else b),'doc',['Dr. Wawi','Medical Doctor (MD)',y]])
for c0,c1,clip,i,bd,cp in cut:
    v(w(c0),kw,p,'wawi');v(w(c1) if c1<b else t,clip,i);L.append([w(c0)+.03,w(c1)-.02,'num',bd]);caps(w,cp,c1);p=c1
if p<b:v(t,kw,p,'wawi')
# 3. jom dengar
w=seg('vo-syalala.mp3',19.45,21.30);v(t,'body',0);L.append([w(19.45),w(21.3),'title',['PENGALAMAN SEBENAR','PENGGUNA MR-26']]);caps(w,[(19.45,'Jom dengar'),(20.097,'*pengalaman* pengguna')],21.3)
# 4. testimoni bingkai penuh, label & sari kata asal
for a,b in S['testi']:seg(S['k']+'.mp4',a,b);v(t,S['k'],a,'wawi')
# 5. cara amalkan
w=seg('vo-syalala-2.mp3',10.68,16.48,1.05);v(w(12.5),'pack',1);v(w(14.3),'dose',0);v(t,'dose_x',0)
caps(w,[(10.72,'Cara amalkan pun'),(11.68,'*mudah!*'),(12.56,'*2 kapsul*'),(13.24,'selepas *sarapan*'),(14.32,'dan *2 kapsul*'),(15.28,'selepas *makan malam*')],16.48)
L+=[[w(12.56),w(14.27),'num',['2 KAPSUL','SELEPAS SARAPAN']],[w(14.32),w(16.48),'num',['2 KAPSUL','SELEPAS MAKAN MALAM']]]
# 6. tawaran + CTA
w=seg('vo-syalala.mp3',21.36,33.84);caps(w,[(21.36,'Jadi amalkan'),(22.657,'secara *konsisten*')],23.72);caps(w,[(23.777,'Sekurang-kurangnya'),(24.657,'*45 hingga 60* hari')],26.95)
v(w(23.777),'pack',3);v(w(27.02),'pack',.2,'zoom');L.append([w(23.777),w(27.0),'num',['45–60','HARI SECARA KONSISTEN']])
z=seg('vo-syalala-cta.mp3',.04,3.84);T=round(t+1,2);L.append([w(27.02),T+1,'end',[w(27.048),w(28.737),w(31.377),z(.07),z(1.04)]]);v(T,'red',0)
json.dump(dict(total=T,caps=C,layers=L),open(O+'/plan.json','w'),ensure_ascii=False);json.dump(V,open(O+'/cuts.json','w'));json.dump(A,open(O+'/aud.json','w'));json.dump(n,open(O+'/n.json','w'))
print(n,T);p=0
dur=dict(pack=7,stomach=4.4,villi=3.4,vessel=6,vessel_x=3,body=9,cell=9,cell_x=7.6,dose=2.4,dose_x=2.6,mito=4.5,mito_x=4,night=4,nerve=3,nerve_x=4,kidney=5,lipo=5,burst=4,rice=4,liver=4)
for x in V:
    d=(x[0]-p)/30;o=x[2]+d-dur.get(x[1],999)
    if o>.05 or d<.4:print('  beku/pendek',round(p/30,2),round(d,2),x[1:4],round(o,2))
    p=x[0]
