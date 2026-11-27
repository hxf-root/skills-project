"""Compare three decoded excerpts with the source and report alignment and similarity."""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np

RATE=4000
def excerpt(path, start):
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(start),'-i',str(path),'-t','5','-map','0:a:0','-vn','-ac','1','-ar',str(RATE),'-f','f32le','-'])
    return np.frombuffer(raw,dtype='<f4').astype('float64')

def verify(source, result, duration):
    checks=[]
    for fraction in (.21,.53,.83):
        position=round(duration*fraction,3)
        a,b=excerpt(source,position),excerpt(result,position)
        n=min(len(a),len(b));a,b=a[:n],b[:n]
        if n<RATE:continue
        a=a-a.mean();b=b-b.mean()
        if np.mean(a*a)<1e-7:continue
        width=1<<(2*n-1).bit_length()
        corr=np.fft.irfft(np.fft.rfft(b,width)*np.conj(np.fft.rfft(a,width)),width)
        radius=min(n//8,RATE//4);cross=np.concatenate((corr[-radius:],corr[:radius+1]))
        lag=int(np.argmax(cross))-radius
        aa,bb=(a[:n-lag],b[lag:]) if lag>=0 else (a[-lag:],b[:n+lag])
        similarity=float(np.dot(aa,bb)/max(1e-12,np.linalg.norm(aa)*np.linalg.norm(bb)))
        checks.append(dict(at=position,lag_seconds=round(lag/RATE,4),similarity=round(similarity,4)))
    return dict(passed=bool(checks) and all(abs(x['lag_seconds'])<=.12 and x['similarity']>=.8 for x in checks),excerpts=checks)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('result',type=Path);p.add_argument('duration',type=float)
    args=p.parse_args();report=verify(args.source,args.result,args.duration)
    print(json.dumps(report));raise SystemExit(0 if report['passed'] else 1)
