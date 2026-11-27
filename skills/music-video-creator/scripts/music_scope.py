"""Prepare an audio-reactive editorial music visual from an instrumental or archival track."""
import argparse
import hashlib
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont

def render(audio, folder, title, artist, ffmpeg='ffmpeg'):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    plate=folder/'音乐可视化底板.png'
    themes=[('#142d37','#f5e3b4','#0a1b25','0xd0af83','0x6b9ca9'),('#2b1b37','#f1dacc','#170f22','0xd2a6ac','0x9a79b2'),('#143631','#e5ebcb','#0b201d','0xbfcf93','0x74a59b')]
    bg,fg,panel,line,bars=themes[int.from_bytes(hashlib.sha256(title.encode()).digest()[:2],'big')%len(themes)]
    im=Image.new('RGB',(1920,1080),bg);d=ImageDraw.Draw(im)
    font='/System/Library/Fonts/Supplemental/Songti.ttc';face=ImageFont.truetype(font,128)
    while d.textlength(title,font=face)>1580:face=ImageFont.truetype(font,face.size-2)
    d.text((132,160),title,font=face,anchor='lt',fill=fg)
    d.text((138,345),artist,font=ImageFont.truetype(font,52),anchor='lt',fill=fg)
    d.rounded_rectangle((104,480,1816,1002),radius=18,fill=panel);im.save(plate)
    # Log frequency bars show the distribution of energy, the second strip traces the stereo waveform.
    graph=(f'[1:a]asplit=2[f][w];[f]showfreqs=s=1520x280:rate=24:mode=bar:ascale=log:fscale=log:colors={bars},format=rgba,colorkey=black:0.05:0.05[fv];'
           f'[w]aformat=channel_layouts=stereo,showwaves=s=1520x108:r=24:mode=cline:colors={line}|{bars},format=rgba,colorkey=black:0.05:0.05[wv];'
           '[0:v][fv]overlay=200:560:shortest=1[m];[m][wv]overlay=200:850:shortest=1,format=yuv420p[v]')
    temp=folder/'可视化.partial.mp4'
    subprocess.run([ffmpeg,'-v','error','-y','-loop','1','-framerate','24','-i',str(plate),'-i',str(audio),'-filter_complex',graph,'-map','[v]','-an','-c:v','h264_videotoolbox','-b:v','4M',str(temp)],check=True)
    temp.replace(folder/'画面.mp4')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('audio','folder','title','artist'):parser.add_argument(name)
    render(**vars(parser.parse_args()))
