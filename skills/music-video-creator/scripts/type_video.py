"""Render kinetic Chinese typography on editable Concat title tracks."""
import argparse, json, re, subprocess
from pathlib import Path
from concat_rpc import MCP

def main(audio, out, title, artist, start, length):
    out=out.resolve();out.mkdir(parents=True,exist_ok=True)
    samples=[]
    for line in audio.with_suffix(".lrc").read_text(encoding="utf-8-sig").splitlines():
        match=re.match(r"\[(\d+):(\d+(?:\.\d+)?)\](.+)",line)
        if match:samples.append((int(match[1])*60+float(match[2]),match[3].strip()))
    source=out/"sound.m4a"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(start),"-i",str(audio),"-t",str(length),"-vn","-c:a","aac","-b:a","256k",str(source)],check=True)
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(source)]))
    project=out/"歌词排版"
    with_engine=MCP(out)
    def cmd(name,**args):return with_engine.call(name,dict(path=str(project),**args))
    try:
        with_engine.call("project_create",dict(location=str(out),name=project.name,video=dict(width=1280,height=720,rateNum=24,rateDen=1,canvas="#192325")))
        media=cmd("media_import",file=str(source))["createdId"]
        cmd("clip_add",mediaId=media,trackId="T1",start=0)
        tracks=[cmd("track_add")["createdId"] for _ in range(4)]
        def words(t,lane,a,b,x,y,size,color,move):
            if b-a<.12:return
            style=dict(content=t,fontFamily="Songti SC" if lane!=3 else "PingFang SC",fontWeight=700,fontSize=size,color=color,tracking=.002)
            clip=cmd("title_add",trackId=tracks[lane],start=a,duration=b-a,offsetY=y,style=style)["createdId"]
            cmd("clip_transform",clipId=clip,offsetX=x)
            if move:
                for prop,values in [("offsetY",(y+.052,y)),("opacity",(0,1))]:
                    for at,v in zip((0,min(.36,.27/(b-a))),values):
                        cmd("keyframe_set",clipId=clip,property=prop,at=at,value=v,ease=[.15,.65,.24,1])
        words(title+"   /   "+artist,3,0,duration,-.31,-.39,.033,"#b3b8a8",False)
        for index,(stamp,line) in enumerate(samples):
            a=max(0,stamp-start);b=min(duration,(samples[index+1][0] if index+1<len(samples) else stamp+7)-start)
            if b<=a:continue
            pieces=line.split()
            if len(pieces)==1 and len(line)>6:pieces=[line[:-3],line[-3:]]
            pieces=pieces[:2]+([" ".join(pieces[2:])] if len(pieces)>2 else [])
            for n,piece in enumerate(pieces):
                lead=n*(b-a)*.21
                x=[-.15,.04,.19][n]*(-1 if index%2 else 1)
                y= -.17+.18*n if len(pieces)>1 else .02
                size=min(.148 if n==len(pieces)-1 else .088,1.36/max(1,len(piece)))
                words(piece,n,a+lead,b,x,y,size,"#e3a16e" if n==len(pieces)-1 else "#f2ecdb",True)
        cmd("project_save")
        job=cmd("export_start",output=str(out/"歌词排版.mp4"),codec="h264",crf=17,preset="fast")["job"]
        while True:
            state=with_engine.call("export_wait",dict(job=job,timeoutSeconds=5))
            if state.get("state",state.get("status"))!="running":break
        if not (out/"歌词排版.mp4").is_file() or state.get("state",state.get("status"))=="failed":raise RuntimeError(state)
    finally:with_engine.close()
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("audio",type=Path);p.add_argument("out",type=Path);p.add_argument("title");p.add_argument("artist")
    p.add_argument("--start",type=float,default=0);p.add_argument("--length",type=float,default=86400)
    main(**vars(p.parse_args()))
