"""Assemble a JIZURA visual and its source recording on a Concat timeline."""
import argparse
import json
from pathlib import Path
import subprocess

from concat_rpc import MCP


def finish(folder, audio, title):
    visual = folder / '画面.mp4'
    if not visual.is_file():
        raise FileNotFoundError(visual)
    project = folder / 'Concat'
    if project.exists():
        raise FileExistsError(f'Choose a fresh project folder: {project}')
    track = folder / '原音.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-i', str(audio), '-map', '0:a:0',
                    '-c:a', 'pcm_s16le', str(track)], check=True)
    client = MCP(folder)
    def edit(name, **kwargs):
        return client.call(name, dict(path=str(project), **kwargs))
    try:
        client.call('project_create', dict(location=str(folder), name=project.name,
                    video=dict(width=1920, height=1080, rateNum=24, rateDen=1)))
        for lane, material in [('T1', track), ('T2', visual)]:
            media = edit('media_import', file=str(material))['createdId']
            edit('clip_add', mediaId=media, trackId=lane, start=0)
        edit('project_save')
        temp = folder / 'render.partial.mp4'
        job = edit('export_start', output=str(temp), codec='h264', crf=19, preset='fast')['job']
        while True:
            status = client.call('export_wait', dict(job=job, timeoutSeconds=5))
            state = status.get('state', status.get('status'))
            if state != 'running':
                break
        if state == 'failed':
            raise RuntimeError(status)
        def probe(path):
            raw = subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)])
            return json.loads(raw)
        duration = float(probe(audio)['format']['duration'])
        streams = probe(temp)['streams']
        for kind in ('audio','video'):
            if not any(s['codec_type']==kind and abs(float(s['duration'])-duration)<.35 for s in streams):
                raise ValueError(f'{kind} duration mismatch')
        temp.rename(folder / (title + '.mp4'))
    finally:
        client.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('audio', type=Path)
    parser.add_argument('--title', default='成片')
    args=parser.parse_args()
    finish(args.folder.resolve(),args.audio.resolve(),args.title)
