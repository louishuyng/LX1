"""Export already captured Rail takes. Arguments: raw directory, B WAV folder, output root, requested take names."""
from pathlib import Path
import sys,json,subprocess as sp,wave,array,hashlib,re
raw,sounds,out=map(Path,sys.argv[1:4])
SIZES={5177344:'1264x1024',3866624:'1024x944',11291456:'1892x1492',6998400:'1200x1458',3379200:'960x880',4608000:'1200x960',1138464:'1062x268',1372800:'660x520',10897920:'1892x1440',6336000:'1200x1320'}
# The `background` of a picture in site.css. The launcher is as dark as the page, and the Mask reaches out of it.
BACK='0x2a2831'
def run(*cmd,**kw):
    return sp.run([str(x) for x in cmd],check=True,stdout=sp.PIPE,**kw).stdout
def loadcue(name):
    with wave.open(str(sounds/(name+'.wav'))) as f:
        assert f.getparams()[:3]==(1,2,44100)
        return f.readframes(f.getnframes())
def picture(frame,size,dest,crop=''):
    png=run('ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgra','-s',size,'-i',frame,'-frames:v','1','-vf','unpremultiply=inplace=1'+crop,'-pix_fmt','rgba','-c:v','png','-f','image2pipe','-')
    path=raw/(dest.stem+'.png')
    path.write_bytes(png)
    run('cwebp','-quiet','-lossless','-m','3','-exact',path,'-o',dest)
def padded(frame,size):
    # The launcher stands in the middle where the larger settings window was in the same film.
    data=frame.read_bytes()
    w,h=map(int,size.split('x'))
    if len(data)==w*h*4:return data
    fw,fh=map(int,SIZES[len(data)].split('x'))
    left,top=(w-fw)//2,(h-fh)//2
    out=bytearray(w*h*4)
    for y in range(fh):
        at=((top+y)*w+left)*4
        out[at:at+fw*4]=data[y*fw*4:(y+1)*fw*4]
    return bytes(out)
def cues(clip,ids):
    fixed={'monitor':[(90,'move1')],'notes':[(i,'held') for i in (60,76,90,112,142,158,172)],'notes-vim':[(144,'delete'),(234,'turn'),(324,'held'),(432,'turn')],'open':[(i,'held') for i in (90,144,198)],'snippets':[(54,'turn'),(114,'open'),(138,'held'),(162,'held'),(198,'done')],'look-and-sound':[(54,'turn'),(120,'move1'),(162,'open'),(222,'done')],'updates':[(120,'move1')],'install':[(144,'turn')],'improve':[(96,'done')],'ask':[(i,'held') for i in range(24,99,5)]+[(120,'turn')]}
    if clip == 'translate':
        return [(24,'open'), (48,'held'), (57,'held'), (66,'held'), (90,'turn'),
                (108,'held'), (117,'held'), (126,'held'), (135,'held'), (144,'held'),
                (168,'turn'), (234,'done')]
    if clip in fixed:return fixed[clip]
    edges=[i for i in range(1,len(ids)) if ids[i]!=ids[i-1]]
    starts=[n for n,i in enumerate(edges) if i>=12 and (n==0 or i-edges[n-1]>=5)]
    return [(edges[n],'held' if clip in ('calculator','search','google','emoji','reference-form') or n+1<len(edges) and edges[n+1]-edges[n]<=8 else 'move'+str(j%3+1)) for j,n in enumerate(starts)]
def movie(clip,ids,frames,size,dest):
    wav=raw/(dest.stem+'.wav')
    seq=[(0,'intro' if clip=='install' else 'show')]+cues(clip,ids)
    mix=bytearray(len(ids)*1470)
    for i,c in seq:
        pos=i*1470
        audio=loadcue(c)
        if c=='intro':assert len(audio)==144*1470 and seq[1][0]==144
        assert pos+len(audio)<=len(mix),(clip,i)
        mix[pos:pos+len(audio)]=audio
    with wave.open(str(wav),'wb') as f:
        f.setparams((1,2,44100,0,'NONE','not compressed'))
        f.writeframes(mix)
    args=['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgra','-s',size,'-r','60','-i','-','-i',str(wav),'-filter_complex','color='+BACK+':s='+size+':r=60[b];[b][0:v]overlay=alpha=premultiplied:format=rgb:shortest=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]','-map','[v]','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-tune','animation','-crf','15','-c:a','aac','-b:a','128k','-movflags','+faststart',str(dest)]
    with sp.Popen(args,stdin=sp.PIPE) as p:
        last=None
        for frame in frames:
            if frame!=last:data=padded(frame,size);last=frame
            p.stdin.write(data)
        p.stdin.close()
        assert p.wait()==0
    v,a=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',dest))['streams']
    assert v['r_frame_rate']=='60/1' and int(v['nb_frames'])==len(ids) and a['codec_name']=='aac'
    assert abs(float(a['duration'])-len(ids)/60)<.025
    samples=array.array('f',run('ffmpeg','-v','error','-i',dest,'-map','0:a','-f','f32le','-'))
    peak=max(map(abs,samples))
    assert .001<peak<1
    print(dest.name,size,len(ids),round(peak,3),seq,flush=True)
def readme(suffix):
    from itertools import groupby
    name='open-demo'+suffix
    ids=(raw/(name+'.txt')).read_text().split()
    size='1024x944' if suffix else '1264x1024'
    base=out/'docs/media'/('readme-app'+suffix)
    args=['webpmux']
    durations=[]
    for key,hold in groupby(ids):
        filename=raw/(name+'-'+key+'.webp')
        picture(filename.with_suffix('.bgra'),size,filename)
        ms=round(1000*len(list(hold))/60)
        durations.append(ms)
        args.extend(['-frame',filename,'+'+str(ms)+'+0+0+0-b'])
    assert durations==[1500,900,900,1500]
    run(*args,'-loop','0','-o',base.with_suffix('.webp'))
    base.with_name(base.name+'-still.webp').write_bytes(filename.read_bytes())

def export(take,suffix):
    if take=='readme-app':
        return readme(suffix)
    step=take+suffix
    source={'intro-window':'install-demo','improve-review':'improve-demo','notes-vim':'vim-demo','version-now':'updates-demo','updates-check':'updates-demo','launcher':'open-demo'}.get(take,take)
    key=source+suffix
    ids=(raw/(key+'.txt')).read_text().split()
    frames=[raw/(key+'-'+i+'.bgra') for i in ids]
    if source=='install-demo':
        welcome=raw/(key+'-1.bgra')
        assert ids[144:]==['2']*144 and welcome.stat().st_size==frames[0].stat().st_size
    size=SIZES[max(f.stat().st_size for f in set(frames))]
    if take.endswith('-demo'):
        clip='notes-vim' if take=='vim-demo' else take[:-5]
        dest=out/'site/clips'/(clip+suffix+'.mp4')
        dest.parent.mkdir(exist_ok=True,parents=True)
        assert len(set(ids))>=2,step
        if not dest.exists():movie(clip,ids,frames,size,dest)
        poster=welcome if clip=='install' else frames[-1]
        if poster.stat().st_size!=frames[0].stat().st_size:
            data=padded(poster,size);poster=raw/(key+'-poster.bgra');poster.write_bytes(data)
        picture(poster,size,dest.with_suffix('.webp'))
    else:
        dest=out/'docs/media/steps'/(step+'.webp')
        dest.parent.mkdir(exist_ok=True,parents=True)
        i={'intro-window':0,'notes-vim':280,'version-now':0,'updates-check':0,'launcher':0}.get(take,-1)
        picture(welcome if take=='intro-window' else frames[i],size,dest)
        print(step,size,flush=True)
for take in sys.argv[4:]:
    for suffix in ('','-s'):export(take,suffix)
