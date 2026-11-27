---
name: music-video-creator
description: Build editable Concat kinetic typography videos and illustrated lyric videos from local recordings and synchronized LRC files. Plan song-specific scenes, render an auditable timeline and verify exports before publishing.
---
# Music Video Creator

For lyric-led editing, set CONCAT_BIN to the installed Concat executable (tested with 0.2.12). Run `python scripts/type_video.py AUDIO NEW_DIRECTORY TITLE ARTIST --start SECONDS --length SECONDS` with a matching UTF-8 LRC. Choose a sample that includes vocals. Omit both time options for the full song. Concat creates editable text clips, position and opacity keys, and exports an H.264/AAC video. Phrase entries within a line are editorial estimates. For accurate syllable timing, refine keys against the vocal. For songs with long intros or interludes, design a title sequence and check these passages before publishing. Reusing an existing project directory is unsupported.

Use Python 3.10+, Pillow, ffprobe and an FFmpeg build with libass. Set FFMPEG to that executable. Choose FONT and FONT_NAME for the language used. Run `python scripts/create.py AUDIO OUTPUT_DIRECTORY --title TITLE --artist ARTIST --style mountain`. Other visual settings are city and stage. Supply an optional --art image for a researched scene. Record its source and reuse terms in the project. Start with a short --preview 20 in a separate directory; check the cover, transitions, subtitle spacing, and vocal sync before full export.

Read the lyrics and listen to representative passages to select motifs. Look up unfamiliar references using primary sources; distinguish interpretation from documented background. For commissioned visuals, licensed archive footage or a character-driven narrative, develop and review a shot list before rendering. The bundled renderer supports original procedural illustrations and supplied stills. Its measured loudness curve informs changes between shots. It retains timeline, editable subtitle track, cover, output and validation report together. An absent LRC produces an instrumental-style visual treatment; never guess sung text. Match the recording before reusing an LRC.

For a batch, keep each recording and version in a unique output directory. Check duration, audio presence, subtitles and frames from different sections. Track failures per recording and retry only incomplete outputs. For public release, match the distribution terms to the exact recording, words, composition and visual sources.

Run `python scripts/batch.py manifest.csv exports` for a collection. The UTF-8 CSV headers are audio,title,artist,style. Relative audio paths resolve beside the manifest. Set a fresh destination when comparing renderer revisions.

### JIZURA lyric films

Use the verified recording's timed lyrics, preferring syllable data when available. Group syllables into sung phrases at their actual onset. Preserve instrumental passages and the final held syllable. For LRC input, run `python scripts/lyric_plan.py song.lrc export --title TITLE --artist ARTIST --duration SECONDS`. Inspect the resulting 编排.json. Its font, layouts, entrances, exits, phrase boundaries and repeated-line accents are editable. Review keyword-based choices against the meaning of the verse.

Build the official JIZURA 0.13.0 engine with `python dev/build_test.py sample --all-packs` inside its checkout. Set JIZURA_ROOT, CHROMIUM_BIN and PLAYWRIGHT_CORE to the checkout, a Chromium executable and the playwright-core package path. Run `node scripts/jizura.cjs export` on a Mac with FFmpeg and VideoToolbox. It writes a full-length silent visual, the editable JIZURA project, and frame progress. Import that visual and the exact source recording into Concat on separate tracks starting at zero. Export H.264/AAC, compare both stream durations against the recording, then inspect opening, verse, chorus and outro. Keep render validation separate from submission receipts.

With CONCAT_BIN set to the native Concat executable, `python scripts/finish_concat.py export song.flac` creates the two-track editable timeline and verifies the exported stream lengths. Keep the export directory and its linked media together.

The batch profile uses JIZURA's animation-on-twos timing, renders 12 distinct drawings per second and encodes a 24 fps video. This saves rendering time while preserving the underlying 12 Hz lyric animation. For a design using one drawing per output frame, change the render cadence and encoder input rate together.

For text-only covers, run `python scripts/type_cover.py TITLE ARTIST cover.jpg`. The 1600 × 1000 card keeps the song name, the supplied version, and credited singers within the central crop. Check both long titles and collaborations at 320 pixels wide. For a recording without a reliable matched lyric file, use `python scripts/music_scope.py AUDIO export TITLE ARTIST` when an instrumental visualizer is wanted. It creates a frequency display and stereo waveform from that recording for the same Concat finishing step.

Before publishing, run `python scripts/audio_check.py SOURCE FINISHED_VIDEO DURATION_SECONDS` with NumPy available. It compares three decoded excerpts and reports waveform similarity and relative lag. Review a failed or silent result against the recording before releasing that export.
