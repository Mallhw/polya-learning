# polya-learning

Learn through problems. Each lesson is two things:

1. **A short narrated animation** (about a minute, 3Blue1Brown style) that gives you the picture.
2. **A printable workbook** of problems that climb from recognising the idea to using it somewhere new.

You watch once, close the video, and work the problems on paper. Then you mark your
work, tell `polya` what you missed and how sure you felt, and it tells you which idea
is weak and which part of the video covers it.

Named after George Pólya (*How to Solve It*, 1945), who argued that problem solving is
learned the way swimming is: by imitation and practice.

## Setup (macOS)

```sh
brew install uv ffmpeg texlive dvisvgm     # texlive is large (about 4.6 GB)
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e .
```

Manim uses LaTeX and `dvisvgm` to draw formulas, and the workbook is typeset with LaTeX.

## Use

```sh
.venv/bin/polya list                 # lessons you have
.venv/bin/polya build big-o          # voice + video + PDFs, into out/big-o/
.venv/bin/polya build big-o --voice say --quality low    # fast draft, no network
.venv/bin/polya pdf big-o            # just the workbook and answer key
```

After you finish and mark a workbook:

```sh
.venv/bin/polya check big-o --missed 4 7 --unsure 3 6 --stuck 7
```

`--missed` is what you got wrong. `--unsure` and `--stuck` are the circles you filled in
under each problem. The report separates three cases:

| You felt | You were | What it means |
|---|---|---|
| sure | wrong | A misconception. Write it in the mistake log. |
| unsure | right | The idea is there but shaky. Do one more like it. |
| stuck | either | Rewatch that part of the video before retrying. |

Results are kept in `progress/` (not committed), and each run gives a date to redo the
missed problems: 2 days later, then 7, then 21.

## How a lesson is made

```
lessons/big-o/
  lesson.yaml   skills, narration (one entry per beat), problems with answers
  scene.py      the Manim animation, one `with self.beat("id")` block per narration entry
```

- `polya/tts.py` turns the narration into audio and records when each beat starts and ends.
- `polya/scene.py` is the base class: each beat waits until its narration finishes, so
  picture and voice stay in step whichever voice is used.
- `polya/pdf.py` writes LaTeX using `polya/tex/polya.sty` and compiles two PDFs.
- `polya/check.py` scores a finished workbook.

To add a lesson, copy `lessons/big-o` and rewrite both files. In Claude Code, the
`polya-lesson` skill in `.claude/skills/` describes the rules a lesson should follow.

## Voices

- `--voice obama` (default) uses the public Hugging Face space
  [AI-Voice-Generator/Obama-AI-Voice](https://huggingface.co/spaces/AI-Voice-Generator/Obama-AI-Voice).
  It allows about 5 requests per IP address, and it drops words about 50 seconds into a
  long request. So the script is sent in parts of about 40 seconds, and each part is
  cached in `build/`. A one-minute lesson costs 2 requests the first time and none after.
- `--voice say` uses the voice built into macOS. No limits, no network. If the Obama
  voice is unavailable, the build falls back to this and says so.
- If [whisper.cpp](https://github.com/ggerganov/whisper.cpp) is installed
  (`brew install whisper-cpp`) and a model is at `models/ggml-*.bin` or in
  `POLYA_WHISPER_MODEL`, the audio is transcribed to place beats exactly and to warn when
  the voice skipped words. Without it, beat timings are estimated from pauses.

The Obama voice is a synthetic imitation of a real person. Generated audio and video
stay in `out/` and `build/`, which are not committed. Keep them for personal study.
