import json,subprocess as sp,os,sys
from concurrent.futures import ThreadPoolExecutor
V=json.load(open('cuts.json'));P=json.load(open('plan.json'));A=json.load(open('aud.json'));os.makedirs('seg',exist_ok=True)
E=['-r','30','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-an']
run=lambda c:sp.run(c,check=True)
FX=json.load(open('fix.json')) if os.path.exists('fix.json') else {}
def fx(k,i): # buang bingkai kad/orang lain di hujung klip; beku bingkai sah terdekat
    s,z=FX.get(str(k),[0,0])
    if not s and not z:return ''
    s=s+.01 if s else 0
    return f"trim=start={s}"+(f":end={z-.01}" if z else '')+f",setpts=PTS-STARTPTS,tpad=start_duration={s}:start_mode=clone:stop_mode=clone:stop_duration=1,"
def seg(k):
    p=V[k-1][0] if k else 0;e,c,i,m,bot=V[k];n=e-p;d=n/30;o=f'seg/{k:02d}.mp4';ff=['ffmpeg','-v','error','-y','-threads','2']
    F='scale=1080:1920:flags=lanczos,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=3'
    if c.startswith('img:'):
        run(ff+['-loop','1','-r','30','-t',str(d+.2),'-i','../src/'+c[4:]+'.png','-vf',f"split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=40[a];[b]scale=2400:-1:flags=lanczos,zoompan=z='1+0.0035*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1500x1500:fps=30[b];[a][b]overlay=(W-w)/2:(H-h)/2+80,setsar=1",'-frames:v',str(n)]+E+[o])
    elif c=='red':
        run(ff+['-f','lavfi','-i',f'gradients=s=1080x1920:c0=0xd8202a:c1=0x7c0911:x0=540:y0=200:x1=540:y1=1900:d={d+.2}:speed=0.00001:r=30','-frames:v',str(n)]+E+[o])
    elif m=='wawi':
        run(ff+['-ss',str(i),'-i',f'../src/{c}.mp4','-vf',fx(k,i)+f"scale=1080:1920:flags=lanczos,setsar=1,fps=30",'-frames:v',str(n)]+E+[o])
    elif m=='split':
        parts={22.8:[('stomach',1.2,3),('villi',0,3),('vessel',0,3)],36.72:[('body',2,4),('vessel',2,4)],47.62:[('cell',5,4)]}
        ps=parts[i];ins=[];fc='';
        for j,(q,a,l) in enumerate(ps):ins+=['-ss',str(a),'-t',str(l),'-i',f'c/{q}.mp4'];fc+=f'[{j+1}:v]crop=720:640:0:{ {"stomach":330,"cell":560,"body":330}.get(q,320)},scale=1080:960:flags=lanczos,setsar=1,fps=30[b{j}];'
        fc+=''.join(f'[b{j}]' for j in range(len(ps)))+f'concat=n={len(ps)}:v=1,tpad=stop_mode=clone:stop_duration=2[bt];[0:v]crop=976:868:0:378,scale=1080:960:flags=lanczos,setsar=1,fps=30[tp];[tp][bt]vstack,drawbox=0:956:1080:8:0xc20d18:fill[v]'
        sk=0.255 if i==22.8 else 0  # langkau kad lama di awal klip Razin
        fc=fc.replace('[0:v]crop=976',f'[0:v]trim=start={sk},setpts=PTS-STARTPTS,tpad=start_duration={sk}:start_mode=clone,crop=976') if sk else fc
        run(ff+['-ss',str(i),'-i','../src/s02.mp4']+ins+['-filter_complex',fc,'-map','[v]','-frames:v',str(n)]+E+[o])
    else:
        z="crop=w=iw*.84:h=ih*.84:x=(iw-ow)*.5:y=(ih-oh)*.55," if m=='zoom' else 'eq=saturation=.35:brightness=-.06,' if m=='dim' else ''
        run(ff+['-ss',str(i),'-i',f'c/{c}.mp4','-vf',z+F,'-frames:v',str(n)]+E+[o])
if not os.path.exists('c/cell.mp4'):
    open('c/l.txt','w').write("file cellA.mp4\nfile cellB.mp4\n");run('ffmpeg -v error -y -f concat -i c/l.txt -c copy c/cell.mp4'.split())
if '--fast' not in sys.argv:
    with ThreadPoolExecutor(3) as ex:list(ex.map(seg,[int(x) for x in os.environ['SEGS'].split()] if '--part' in sys.argv else range(len(V))))
open('seg/l.txt','w').write(''.join(f'file {k:02d}.mp4\n' for k in range(len(V))))
run('ffmpeg -v error -y -f concat -i seg/l.txt -c copy base.mp4'.split())
ins=[];fc='';T=P['total']
for j,(f,a,b,k,s) in enumerate(A):
    ins+=['-ss',str(a),'-t',str(b-a),'-i','../src/'+f];d=(b-a)/k
    fc+=f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={k},loudnorm=I=-14:TP=-2,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={d-.05:.3f}:d=0.05,adelay={int(s*1000)}:all=1[a{j}];"
n=len(A);fc+=''.join(f'[a{j}]' for j in range(n))+f'amix={n}:normalize=0,apad=whole_dur={T},asplit[v][k];[{n}:a]volume=.55[m];[m][k]sidechaincompress=threshold=.03:ratio=5:attack=20:release=350[md];[v][md][{n+1}:a]amix=3:normalize=0,alimiter=limit=.84:level=0,volume=0dB[o]'
run(['ffmpeg','-v','error','-y']+ins+['-i','music.wav','-i','sfx.wav','-filter_complex',fc,'-map','[o]','-t',str(T),'mix.wav'])
run(['ffmpeg','-v','error','-y','-i','base.mp4','-framerate','30','-i','ov/%05d.png','-i','mix.wav','-filter_complex','[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]','-map','[v]','-map','2:a','-c:v','libx264','-preset','fast','-crf','22','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','out.mp4'])
