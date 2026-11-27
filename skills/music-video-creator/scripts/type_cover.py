"""Typeset the song title and credited singers for a 16:10 music cover."""
import argparse
import hashlib
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PALETTES = [
    ('#ede8dd', '#253636', '#415854'),
    ('#193c3b', '#fff3d7', '#dfdfc6'),
    ('#472c38', '#fff0db', '#f3d2c2'),
    ('#e7eaf0', '#25384b', '#41546d'),
    ('#242e40', '#fff0d8', '#dacdc1'),
]
SERIF = '/System/Library/Fonts/Supplemental/Songti.ttc'
SANS = '/System/Library/Fonts/STHeiti Medium.ttc'

def text_cover(title, artist, destination, serif=SERIF, sans=SANS):
    match = re.fullmatch(r'(.+?)\s*[(（]([^()（）]+)[)）]', title)
    main, version = (match.group(1).strip(), match.group(2).strip()) if match else (title, '')
    seed = int.from_bytes(hashlib.sha256(main.encode()).digest()[:4], 'big')
    bg, ink, sub = PALETTES[0 if main=='清明雨上' else seed % len(PALETTES)]
    im = Image.new('RGB', (1600, 1000), bg)
    draw = ImageDraw.Draw(im)
    def font(size): return ImageFont.truetype(serif, size, index=0)
    def fit(text, fontfile, size, maxwidth):
        face = ImageFont.truetype(fontfile, size)
        while face.getlength(text)>maxwidth:
            size -= 1
            face = ImageFont.truetype(fontfile, size)
        return face
    face = font(236)
    lines = [main]
    if face.getlength(main)>1210 and len(main)>8:
        points = [i for i in range(1,len(main)) if main[i-1].isspace() or main[i].isspace()]
        if not points: points = list(range(1,len(main)))
        # Prefer a balanced split, avoiding single-character lines.
        split = min(points, key=lambda i: abs(face.getlength(main[:i])-face.getlength(main[i:])))
        lines = [main[:split].strip(),main[split:].strip()]
    limit = 191 if len(lines)>1 else 236
    size = min(limit,int(1190*236/max(face.getlength(l) for l in lines)))
    face = font(size)
    row_height = size*1.12
    title_mid = 420 if version else 435
    for i,line in enumerate(lines):
        y=title_mid+(i-(len(lines)-1)/2)*row_height
        draw.text((800,int(y)),line,font=face,anchor='mm',fill=ink)
    bottom=title_mid+len(lines)*row_height/2
    if version:
        version=version.replace('|',' · ')
        draw.text((800,int(bottom+42)),version,font=fit(version,sans,50,1100),anchor='mm',fill=sub)
        bottom+=64
    credited=artist.replace('、','  /  ')
    draw.text((800,int(bottom+102)),credited,font=fit(credited,sans,77,1190),anchor='mm',fill=sub)
    destination=Path(destination)
    temp=destination.with_name('.'+destination.name+'.partial')
    im.save(temp,format='JPEG',quality=94,subsampling=0)
    temp.replace(destination)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('title','artist','destination'):p.add_argument(name)
    text_cover(**vars(p.parse_args()))
