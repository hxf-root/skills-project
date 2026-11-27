import argparse, hashlib, json, math, os, random, re, subprocess
from array import array
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

FF=os.environ.get("FFMPEG","ffmpeg")
W,H=1280,720
def probe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)]))
def save(p,obj):
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2))
def paint(style,seed,phase):
    rng=random.Random(seed)
    palettes={"mountain":((117,161,161),(244,209,154)), "city":((80,99,158),(244,163,133)), "stage":((58,44,97),(223,137,141))}
    top,base=palettes[style]
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        d.line((0,y,W,y),fill=tuple(int(a+(b-a)*y/H) for a,b in zip(top,base)))
    x=int(850+rng.uniform(-180,180)+55*math.sin(phase))
    d.ellipse((x-56,123,x+56,235),fill=(252,227,180))
    for j in range(5):
        c=tuple(int(z*(.78-.11*j)) for z in top)
        level=318+58*j
        if style=="mountain":
            pts=[(i,level+int(46*math.sin(i/136+j+phase/4)+24*math.sin(i/57+j)+rng.uniform(-6,6))) for i in range(0,W+9,8)]
            d.polygon(pts+[(W,H),(0,H)],fill=c)
        elif style=="city":
            for i in range(-25,W,45):
                y=level-rng.randrange(20,95); d.rectangle((i,y,i+43,H),fill=c)
                for k in range(2):
                    if rng.random()<.5:d.rectangle((i+9+14*k,y+12,i+12+14*k,y+16),fill=base)
        else:
            pts=[(i,level+int(50*math.sin(i/160+phase+j))) for i in range(0,W+9,8)]
            d.polygon(pts+[(W,H),(0,H)],fill=c)
    return im
def run(audio,out,title,artist,style,preview=0,art=None):
    out.mkdir(parents=True,exist_ok=True)
    audio=audio.resolve(); duration=float(probe(audio)["format"]["duration"])
    if preview:duration=min(duration,preview)
    pcm=array("h");pcm.frombytes(subprocess.check_output([FF,"-v","error","-i",str(audio),"-t",str(duration),"-ac","1","-ar","1000","-f","s16le","-"]))
    energy=[round(math.sqrt(sum(v*v for v in pcm[i:i+1000])/len(pcm[i:i+1000]))) for i in range(0,len(pcm),1000)]
    cuts=[0]
    while duration-cuts[-1]>34:
        lo=cuts[-1]+16; hi=min(len(energy),lo+15)
        if hi<=lo:break
        cuts.append(max(range(lo,hi),key=lambda k:abs(energy[k]-energy[k-1])))
    cuts.append(duration)
    seed=int.from_bytes(hashlib.sha256((title+artist).encode()).digest()[:4],"big")
    fontpath=os.environ.get("FONT","/System/Library/Fonts/STHeiti Light.ttc")
    font=ImageFont.truetype(fontpath,52)
    shots=[]; playlist=[]
    for i,(start,end) in enumerate(zip(cuts,cuts[1:])):
        im=ImageOps.fit(Image.open(art).convert("RGB"),(W,H)) if art else paint(style,seed+i,i*.7)
        name=f"scene-{i:03}.jpg"; im.save(out/name,quality=90)
        if i==0:
            d=ImageDraw.Draw(im); size=min(72,int(1140/max(1,font.getlength(title))*52))
            d.text((65,468),title,font=ImageFont.truetype(fontpath,max(12,size)),fill="white",stroke_width=1,stroke_fill="#37404a")
            d.text((67,565),artist,font=ImageFont.truetype(fontpath,32),fill="white"); im.save(out/"cover.jpg",quality=92)
        playlist.extend([f"file '{name}'",f"duration {end-start:.4f}"]); shots.append(dict(start=start,end=end,image=name))
    playlist.append(playlist[-2]); (out/"scenes.txt").write_text("\n".join(playlist)+"\n")
    lrc=audio.with_suffix(".lrc"); lines=[]
    if lrc.exists():
        raw=lrc.read_text(encoding="utf-8-sig"); off=re.search(r'\[offset:([+-]?\d+)\]',raw,re.I)
        for line in raw.splitlines():
            pattern=r'\[(\d+):(\d+(?:\.\d+)?)\]'
            content=re.sub(pattern,'',line).strip()
            for m,s in re.findall(pattern,line):
                t=max(0,int(m)*60+float(s)-(int(off[1])/1000 if off else 0))
                if content and t<duration:lines.append((t,content))
    lines.sort()
    def tm(t):
        n=round(t*100);return f"{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}"
    head=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Text,{os.environ.get('FONT_NAME','Heiti SC')},48,&H00FFFFFF,&H00FFFFFF,&H60352621,&H80202020,0,0,0,0,100,100,1,0,1,2,1,2,85,85,94,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    def event(a,b,msg,tag):
        msg=msg.replace('\\','＼').replace('{','｛').replace('}','｝')
        return f"Dialogue: 0,{tm(a)},{tm(b)},Text,,0,0,0,,{{{tag}}}{msg}\n"
    head+=event(0,duration,title+'  ·  '+artist,r'\an7\pos(52,43)\fs27')
    rng=random.Random(seed)
    for shot in shots:
        for tick in range(int(shot["start"]),math.ceil(shot["end"]),2):
            a=max(tick,shot["start"]); b=min(a+3.4,shot["end"])
            if b-a<.3:continue
            x=rng.randrange(45,1235);y=rng.randrange(115,450)
            if style=="mountain":
                dx,dy,shape= -28,65,"m 0 0 l 1 0 4 -10 3 -10"
            elif style=="city":
                dx,dy,shape= 46,-7,"m 0 0 l 7 0 8 2 0 2"
            else:
                dx,dy,shape= 16,-39,"m 0 -3 l 2 0 0 3 -2 0"
            motion=rf'\an7\move({x},{y},{x+dx},{y+dy})\p1\bord0\shad0\alpha&H70&\fad(380,650)'
            head+=event(a,b,shape,motion)
    for j,(a,msg) in enumerate(lines):
        b=min(duration,lines[j+1][0] if j+1<len(lines) else duration,a+10)
        if b>a:head+=event(a,b,msg,r'\fad(150,180)')
    (out/"lyrics.ass").write_text(head)
    save(out/"timeline.json",dict(title=title,artist=artist,style=style,duration=duration,shots=shots,lyrics=lines,energy_per_second=energy,art=str(art) if art else "procedural"))
    tmp=out/"render.partial.mp4"
    subprocess.run([FF,"-v","error","-y","-f","concat","-safe","1","-i","scenes.txt","-i",str(audio),"-map","0:v","-map","1:a:0","-vf","fps=12,ass=lyrics.ass","-t",str(duration),"-c:v","libx264","-threads","2","-preset","ultrafast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",tmp.name],cwd=out,check=True)
    info=probe(tmp); streams=info["streams"]
    assert all(any(s['codec_type']==kind and abs(float(s['duration'])-duration)<.4 for s in streams) for kind in ('video','audio'))
    tmp.replace(out/"final.mp4");save(out/"quality.json",dict(renderer_revision=2,duration=duration,scene_count=len(shots),lyric_lines=len(lines),streams=[s["codec_name"] for s in streams]))
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("audio",type=Path);p.add_argument("out",type=Path)
    for key in ("title","artist"):p.add_argument("--"+key,required=True)
    p.add_argument("--style",choices=["mountain","city","stage"],default="mountain");p.add_argument("--preview",type=float,default=0);p.add_argument("--art",type=Path)
    run(**vars(p.parse_args()))
