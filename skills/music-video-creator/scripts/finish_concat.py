"""Assemble a JIZURA visual and its source recording on a Concat timeline."""
import argparse
import json
from pathlib import Path
import re
import subprocess

from concat_rpc import MCP


def read_lrc(path):
    text = path.read_text(encoding='utf-8-sig')
    stamp = re.compile(r'\[(\d+):([0-5]\d)(?:[.:](\d{1,3}))?\]')
    offset = re.search(r'^\[offset:\s*([+-]?\d+)\s*\]', text, re.I | re.M)
    shift = int(offset[1]) if offset else 0
    cues = {}
    for line in text.splitlines():
        line = line.strip()
        positions = []
        while match := stamp.match(line):
            minutes, seconds, fraction = match.groups()
            ms = (int(minutes) * 60 + int(seconds)) * 1000 + int((fraction or '').ljust(3, '0'))
            positions.append(max(0, ms - shift))
            line = line[match.end():].lstrip()
        for ms in positions:
            if ms in cues and cues[ms] != line:
                raise ValueError(f'{path.name}: conflicting lyrics at {ms / 1000:.3f}s')
            cues[ms] = line
    return cues


def chinese_captions(original, translation, duration):
    source = read_lrc(original)
    chinese = read_lrc(translation)
    sung = {ms for ms, line in source.items() if line}
    translated = {ms for ms, line in chinese.items() if line}
    if not sung:
        raise ValueError('The original lyric file has no timed lyrics')
    if sung != translated:
        errors = sorted(sung ^ translated)
        raise ValueError(f'Check Chinese lyrics at {", ".join(f"{ms / 1000:.3f}s" for ms in errors[:8])}')
    times = sorted(source)
    captions = []
    for ms, stop in zip(times, times[1:] + [round(duration * 1000)]):
        if source[ms]:
            start, end = ms / 1000, min(stop / 1000, duration)
            if end <= start:
                raise ValueError(f'Lyric outside recording at {start:.3f}s')
            captions.append((start, end - start, chinese[ms]))
    return captions


def finish(folder, audio, title, foreign_lyrics=None):
    visual = folder / '画面.mp4'
    if not visual.is_file():
        raise FileNotFoundError(visual)
    project = folder / 'Concat'
    if project.exists():
        raise FileExistsError(f'Choose a fresh project folder: {project}')
    duration = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                     'format=duration', '-of', 'csv=p=0', str(audio)]))
    translation = folder / '中文.lrc'
    conventional_source = folder / '原文.lrc'
    plan_file = folder / '编排.json'
    plan = json.loads(plan_file.read_text()) if plan_file.exists() else {}
    languages = plan.get('vocal_languages', [])
    if not languages and '同步' in plan.get('lyrics_status', ''):
        languages = [plan.get('project', {}).get('lang', 'auto')]
    foreign_vocals = any(code.lower().split('-')[0] not in
                         {'zh', 'cmn', 'yue', 'wuu', 'nan', 'hak', 'auto', 'und', 'zxx'}
                         for code in languages)
    subtitles = []
    if foreign_lyrics is not None or foreign_vocals or conventional_source.exists() or translation.exists():
        if not translation.is_file():
            raise ValueError('待补中文字幕：请在输出目录加入与原文时间戳匹配的 中文.lrc')
        subtitles = chinese_captions(foreign_lyrics or conventional_source, translation, duration)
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
        if subtitles:
            lane = edit('track_add')['createdId']
            for start, length, words in subtitles:
                style = dict(content=words, fontFamily='PingFang SC', fontWeight=600,
                             fontSize=.058, maxWidth=.84, color='#242332',
                             strokeColor='#fff9ef', strokeWidth=.003)
                edit('title_add', trackId=lane, start=start, duration=length, offsetY=.42, style=style)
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
    parser.add_argument('--foreign-lyrics', type=Path,
                        help='Original timed foreign lyrics, paired with 中文.lrc in the export folder')
    args=parser.parse_args()
    finish(args.folder.resolve(),args.audio.resolve(),args.title,args.foreign_lyrics)
