---
name: music-video-creator
description: Build editable Concat kinetic typography videos and illustrated lyric videos from local recordings and synchronized LRC files. Plan song-specific scenes, render an auditable timeline and verify exports before publishing.
---
# Music Video Creator

### B 站歌曲视频的投稿类型

本账号用此流程制作的歌曲视频，投稿类型统一选「自制」。单曲、批量投稿和限频后的续投都沿用这个设置。网页投稿核对「自制」选项，接口投稿核对实际发送的 `copyright=1`。简介按实际分工署名词曲、演唱、录音及本账号完成的译配、画面或剪辑；「自制」指本次视频制作。

### B 站投稿页的歌曲简介

每首歌单独撰写投稿页「简介」字段，使用观众能读懂的中文。先查创作者访谈、唱片内页或发行方资料，选一条能解释这首录音来历的事实，例如创作契机、合作缘起或它在专辑中的位置。有作者自述时注明出处；只有专辑背景时，就写到专辑层面。将核对过的链接随投稿资料保存。

再从这个版本中选一个听众能找到的细节，例如叙述人称的变化、一句反复出现的意象，或某个人声、乐器第一次进入的时刻。结合前后文写出对这首歌的理解，让观众带着这个发现再听一次。把听者的解读写成解读，作者的经历与动机须有依据。结尾按实际分工署名音乐人、演唱者和本视频的译配或视觉制作。提交前核对实际发送的简介与审定文案一致，尤其注意批量投稿时旧模板覆盖单曲文案。

### 外语歌曲的中文字幕

每首含外语演唱的歌曲都必须在画面中同步显示简体中文歌词。按实际演唱语言判断，中文歌曲里的外语段落、合唱和现场版同样适用。保留原文动效，另用稳定、清楚的字幕显示中文。按这一个录音版本逐句对译，保留人称、语气与重复段落；无语义的哼唱可写成「哦」或「呜」，纯器乐段留白。

为样片、整曲和批量任务执行同一项验收。先核对每句外语都有对应中文，再从导出视频抽看主歌、副歌和尾段，检查同步、手机可读性以及中外文是否相互遮挡。缺词、漏译或尚未校准的外语录音标为「待补中文字幕」。只有通过这项验收，才可将其作为完成的样片或成片交付、投稿。

用 lyric_plan.py 编排时，以 `--vocal-language ja` 等语言代码记录演唱语言，混唱可重复传入。每条外语录音的译词与原文随工程保存。用 Concat 合成时，将时间戳与原文对应的译文存为输出目录内的 `中文.lrc`，运行 `python scripts/finish_concat.py EXPORT AUDIO --foreign-lyrics ORIGINAL.lrc`。混唱可使用单列外语部分的原文时间轴，在转回中文或进入间奏时用空时间标记结束上一句。命令会核对全部译句后建立可编辑的中文字幕轨。使用其他渲染方式时也要将对应字幕合成到画面，并按上述办法检查导出文件。

For lyric-led editing, set CONCAT_BIN to the installed Concat executable (tested with 0.2.12). Run `python scripts/type_video.py AUDIO NEW_DIRECTORY TITLE ARTIST --start SECONDS --length SECONDS` with a matching UTF-8 LRC. Choose a sample that includes vocals. Omit both time options for the full song. Concat creates editable text clips, position and opacity keys, and exports an H.264/AAC video. Phrase entries within a line are editorial estimates. For accurate syllable timing, refine keys against the vocal. For songs with long intros or interludes, design a title sequence and check these passages before publishing. Reusing an existing project directory is unsupported.

Use Python 3.10+, Pillow, ffprobe and an FFmpeg build with libass. Set FFMPEG to that executable. Choose FONT and FONT_NAME for the language used. Run `python scripts/create.py AUDIO OUTPUT_DIRECTORY --title TITLE --artist ARTIST --style mountain`. Other visual settings are city and stage. Supply an optional --art image for a researched scene. Record its source and reuse terms in the project. Start with a short --preview 20 in a separate directory; check the cover, transitions, subtitle spacing, and vocal sync before full export.

Read the lyrics and listen to representative passages to select motifs. Look up unfamiliar references using primary sources; distinguish interpretation from documented background. For commissioned visuals, licensed archive footage or a character-driven narrative, develop and review a shot list before rendering. The bundled renderer supports original procedural illustrations and supplied stills. Its measured loudness curve informs changes between shots. It retains timeline, editable subtitle track, cover, output and validation report together. An absent LRC can produce instrumental-style working visuals. Apply the foreign-language subtitle check before delivery. Never guess sung text. Match the recording before reusing an LRC.

For a batch, keep each recording and version in a unique output directory. Check duration, audio presence, subtitles and frames from different sections. Track failures per recording and retry only incomplete outputs. For public release, match the distribution terms to the exact recording, words, composition and visual sources.

Run `python scripts/batch.py manifest.csv exports` for a collection. The UTF-8 CSV headers are audio,title,artist,style. Relative audio paths resolve beside the manifest. Set a fresh destination when comparing renderer revisions.

### JIZURA lyric films

Use the verified recording's timed lyrics, preferring syllable data when available. Group syllables into sung phrases at their actual onset. Preserve instrumental passages and the final held syllable. For LRC input, run `python scripts/lyric_plan.py song.lrc export --title TITLE --artist ARTIST --duration SECONDS`. Inspect the resulting 编排.json. Its font, layouts, entrances, exits, phrase boundaries and repeated-line accents are editable. Review keyword-based choices against the meaning of the verse.

Build the official JIZURA 0.13.0 engine with `python dev/build_test.py sample --all-packs` inside its checkout. Set JIZURA_ROOT, CHROMIUM_BIN and PLAYWRIGHT_CORE to the checkout, a Chromium executable and the playwright-core package path. Run `node scripts/jizura.cjs export` on a Mac with FFmpeg and VideoToolbox. It writes a full-length silent visual, the editable JIZURA project, and frame progress. Import that visual and the exact source recording into Concat on separate tracks starting at zero. Export H.264/AAC, compare both stream durations against the recording, then inspect opening, verse, chorus and outro. Keep render validation separate from submission receipts.

With CONCAT_BIN set to the native Concat executable, `python scripts/finish_concat.py export song.flac` creates the two-track editable timeline and verifies the exported stream lengths. Keep the export directory and its linked media together.

The batch profile uses JIZURA's animation-on-twos timing, renders 12 distinct drawings per second and encodes a 24 fps video. This saves rendering time while preserving the underlying 12 Hz lyric animation. For a design using one drawing per output frame, change the render cadence and encoder input rate together.

For text-only covers, run `python scripts/type_cover.py TITLE ARTIST cover.jpg`. The 1600 × 1000 card keeps the song name, the supplied version, and credited singers within the central crop. Check both long titles and collaborations at 320 pixels wide. Use `python scripts/music_scope.py AUDIO export TITLE ARTIST` for instrumental visualizations or an explicitly requested visualizer. It creates a frequency display and stereo waveform from that recording for the same Concat finishing step. Apply the Chinese lyric requirement above whenever the recording contains foreign-language vocals.

Before publishing, run `python scripts/audio_check.py SOURCE FINISHED_VIDEO DURATION_SECONDS` with NumPy available. It compares three decoded excerpts and reports waveform similarity and relative lag. Review a failed or silent result against the recording before releasing that export.
