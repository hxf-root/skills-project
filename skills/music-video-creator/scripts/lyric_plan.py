"""Build a timed project spec for the JIZURA renderer from a UTF-8 LRC."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

def build(folder, title, artist, duration, marks, seed, vocal_languages=None):
 def save(p, data):
  p.write_text(json.dumps(data, ensure_ascii=False, indent=2))
 corpus=' '.join(w for _,w in marks)
 motifs=[('paper','月江山墨檐桥花雪舟柳', 'mincho'),('noir','夜影灯雨暗孤冷星梦','mincho_light'),('transit','街车城市路站电话','gothic_bold'),('mint','笑晴风甜夏阳光','round')]
 style,_,font=max(motifs,key=lambda v:sum(corpus.count(c)+4*title.count(c) for c in v[1]))
 events=[]
 def add(t,txt):events.append((t,txt))
 if marks:
  if marks[0][0]>1:add(0,f'[间奏 {marks[0][0]:.2f}]')
  for i,(t,w) in enumerate(marks):
   if not w or t>=duration:continue
   add(t,w.replace('[','（').replace(']','）'))
   end=marks[i+1][0] if i+1<len(marks) else duration
   if end-t>9:add(t+5.6,f'[间奏 {end-t-5.6:.2f}]')
 else:
  add(0,f'[间奏 {duration:.2f}]')
 times={};lines=[];ov={};seen=Counter()
 for t,w in sorted(events):
  i=len(lines);times[i]=round(t,3);lines.append(w);seen[w]+=1
  if w.startswith('[间奏'):continue
  isquiet=bool(re.search('雨|轻|静|梦|远|忆|慢|风|泪',w))
  motion=bool(re.search('奔|冲|跑|烧|碎|飞|跳|烈',w))
  lay='vcols' if style=='paper' and len(w)<8 and i%3==0 else ('center' if len(w)<=4 or seen[w]>1 else 'condensed')
  ov[i]=dict(single=len(w)<=10,layout=lay,enter='type' if isquiet else ('assemble' if motion else 'wipe'),exit='drift' if isquiet else 'wipe')
 spec=dict(duration=duration,times=times,lyrics_status='同步歌词' if marks else ('伴奏' if '伴奏' in title else '无可靠歌词，音乐可视化'),project=dict(title=title,artist=artist,lyrics='\n'.join(lines),style=style,fonts={'display':font},seed=seed,lang='zh-Hans',fps=24,res=1080,extra=True,overrides=ov))
 if vocal_languages:
  spec['vocal_languages'] = vocal_languages
  spec['project']['lang'] = vocal_languages[0]
 save(folder/'编排.json',spec)
 return spec

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('lrc',type=Path)
 parser.add_argument('folder',type=Path)
 parser.add_argument('--title',required=True)
 parser.add_argument('--artist',required=True)
 parser.add_argument('--duration',type=float,required=True)
 parser.add_argument('--seed',type=int,default=1128)
 parser.add_argument('--vocal-language', action='append',
                     help='Sung language code, e.g. ja. Repeat for multilingual vocals.')
 args=parser.parse_args()
 marks=[]
 for minute,second,words in re.findall(r'^\[(\d+):(\d+(?:\.\d+)?)\](.+)$',args.lrc.read_text(encoding='utf-8-sig'),re.M):
  marks.append((int(minute)*60+float(second),words.strip()))
 if not marks:raise SystemExit('Expected synchronized lyrics')
 args.folder.mkdir(parents=True,exist_ok=True)
 build(args.folder,args.title,args.artist,args.duration,marks,args.seed,args.vocal_language)
