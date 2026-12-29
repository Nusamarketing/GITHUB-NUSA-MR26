# mk60.py <outdir>: "60 hari dalam badan" (satu VO, garis masa, sari kata perkataan demi perkataan)
import json,sys,os,re
O=sys.argv[1];SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src')
W=[(a,float(b)) for a,b in re.findall(r'(\S+?)\[([0-9.]+)\]',open(SRC+'/t1.txt').read())]
# '/' = pecah sari kata; _ = ruang; ^n = perkataan ini merangkumi n token transkrip
TX='''Ini yang berlaku / dalam badan anda / bila anda amalkan / MR-26 setiap hari / selama 60 hari / Hari pertama / kapsul larut / dalam perut / dan lepaskan / 4 bahan utama / Kunyit / peria katak / halia / dan Vitamin C / Semua_ni diserap / melalui usus / lalu masuk ke / dalam aliran darah / Anda mungkin / belum rasa / apa-apa^2 lagi / Itu normal / Badan baru / nak mula / Masuk hari ketujuh^2 / badan anda / dah terima / bahan aktif ni / setiap hari / pagi dan malam / Vitamin C liposomal / dan antioksida / bantu lindungi sel / daripada tekanan / oksidatif / Hari ke-14^2 / Ada pengguna kami / yang mula rasa / badan lebih ringan / Naik tangga pun / tak mudah mengah / Sebab bila sel / peka kepada insulin / gula boleh masuk / ke dalam sel / dan ditukar / jadi tenaga / Bukannya berlegar / dalam darah / Hari ke-30^2 / Rutin dah / jadi tabiat / 4 bahan ni / terus menyokong / metabolisme anda / dari dalam / Ada pengguna / yang kongsi / tidur mereka / lebih lena / dan bangun pagi / rasa lebih segar / Hari ke-45^2 / hingga 60 / Di_sini lah / konsisten itu / penting / Sebab metabolisme / tak berubah / dalam semalam / Ia dibina / hari demi hari / 2 kapsul pagi / 2 kapsul malam'''
TX=TX.replace('Di_sini lah','Di_sinilah^2');j=0;G=[]
for ch in TX.split(' / '):
    g=[]
    for w in ch.split():
        m=re.match(r'(.+?)(?:\^(\d))?$',w);g.append([m[1].replace('_',' '),W[j][1]]);j+=int(m[2] or 1)
    G.append(g)
assert W[j][0].startswith('Pak'),W[j-3:j+3]
ENDC=79.05;words=[[g[0][1],min(G[i+1][0][1] if i+1<len(G) else ENDC,g[-1][1]+1.15),g] for i,g in enumerate(G)]
T=90.3;V=[]
def v(end,clip,i,mode='full'):V.append((round(end*30),clip,i,mode,None))
for x in [(1.72,'stomach',1.35),(3.0,'h_cap',.15),(6.92,'h_take',0),(10.45,'stomach',.15),(12.0,'burst',.6),(12.86,'img:ing-maxicuma',0),(13.78,'img:ing-bittermelon',0),(14.5,'img:ing-gingeren',0),(15.7,'img:ing-vitc',0),(17.55,'villi',.3),(19.95,'vessel',1),(22.35,'body',0),(25.28,'cell',0),
 (28.0,'vessel',3),(30.3,'dose',0),(31.25,'dose_x',.3),(32.95,'lipo',.3),(37.45,'shield',0),(39.3,'body',5),(42.4,'h_run',0),(44.48,'h_stairs',0),(47.3,'cell',1.3),(49.38,'cell',4.5),(50.94,'mito',1),(52.92,'vessel_x',0),
 (56.1,'cal_x',0),(57.4,'burst',1.6),(60.0,'mito',1.8),(63.42,'h_sleep',0),(65.75,'h_wake',0),(68.25,'cal',0),(70.86,'h_cap',0),(72.3,'cell',6),(74.14,'night',1),(76.55,'h_run',3),(77.88,'dose',0),(79.1,'dose_x',0),(T,'red',0)]:v(*x)
L=[[6.98,10.4,'day','Hari 1'],[25.32,29.7,'day','Hari 7'],[37.5,42.38,'day','Hari 14'],[56.14,59.95,'day','Hari 30'],[68.3,70.8,'day','Hari 45–60']]
L+=[[a,15.68,'pill',[x,i]] for i,(a,x) in enumerate([(12.06,'KUNYIT'),(12.9,'PERIA KATAK'),(13.82,'HALIA'),(14.56,'VITAMIN C')])]
L+=[[79.12,T+1,'end',[79.2,80.74,82.82,85.66,87.08]]]
json.dump(dict(total=T,caps=[],words=words,layers=L),open(O+'/plan.json','w'),ensure_ascii=False);json.dump(V,open(O+'/cuts.json','w'));json.dump([('t1.mp3',0,89.7,1.0,0)],open(O+'/aud.json','w'));json.dump(3,open(O+'/n.json','w'))
print(len(G),'kapsyen');json.dump
