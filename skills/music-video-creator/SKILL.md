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
