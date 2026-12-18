---
name: polya-lesson
description: Write a new polya-learning lesson (narrated Manim video plus printable problem workbook) for a topic. Use when asked to "make a lesson on X", "add a polya lesson", or "teach me X with a video and problems" inside this repo.
---

# Writing a polya lesson

A lesson is `lessons/<slug>/lesson.yaml` plus `lessons/<slug>/scene.py`. Start from
`lessons/big-o`, which is the reference for both files.

## lesson.yaml

- **skills**: 3 to 5 ideas, each a short plain sentence. Every problem and most
  narration beats name one. `polya check` reports weak spots per skill.
- **narration**: 4 to 7 beats. A single idea fits in 60 to 75 seconds (about 1,000 to
  1,100 characters); a whole course unit can run to 95 seconds (up to 1,350 characters). Each beat has an `id`, an optional `skill`, and `say`.
  - Open with a concrete question and ask the viewer to guess before the answer. A
    clean explanation alone raises confidence without raising scores.
  - One picture per beat. End with "Now, try the problems."
  - `say` is read by a text-to-speech voice. Spell symbols as speech ("O of n
    squared"), and use full sentences. One-word fragments get dropped by the voice.
  - Keep each beat under 300 characters so parts pack into requests of 680 or fewer.
- **problems**: 6 to 10, in LaTeX, each tagged with a skill. Order them as a ladder:
  recognise the idea, compute with it, then use it in a new setting. Include at least
  one problem that targets a common misconception. Every problem needs `answer` (short)
  and `solution` (the reasoning, 2 to 4 sentences). `space` is the dotted work area in
  cm; tune it so each page holds two or three problems without a large gap.
- **art** (optional): a small TikZ drawing for the workbook title.

Compute every answer in Python (exact fractions, enumeration, scipy or simulation)
before writing it, and state any table value the reader needs (such as $\Phi(1.5)$) in
the problem. A wrong answer key is worse than no lesson. Afterwards run
`.venv/bin/python tests/test_lessons.py`.

## scene.py

- Subclass `PolyaScene` from `polya.scene`, name the class `Lesson`.
- One `with self.beat("<id>", words=N) as b:` block per narration beat, in order.
  Give every animation `run_time=b.t(fraction)`. Fractions in a beat must total under
  1.0; the beat waits out the rest. Never use fixed seconds.
- 3Blue1Brown look: `Tex`/`MathTex`, the built-in BLUE, YELLOW, GREEN, RED, a dark
  background, objects that transform instead of cutting, little text on screen.
- Fade everything out at the end of a beat unless the next beat builds on it.

## Build and check

```sh
.venv/bin/polya build <slug> --voice say --quality low   # draft: free and fast
```

1. Read the output for `[polya] beat ... overran` lines and shrink those fractions.
2. Pull frames with ffmpeg and look at them: nothing overlapping, nothing off screen.
3. Open both PDFs and check page breaks.
4. Only then run `.venv/bin/polya build <slug>` for the Obama voice. It allows about
   5 requests per IP address and a lesson uses 2, so do not spend them on drafts.
   If the build prints a "may have skipped" warning, reword that sentence and rebuild.
5. To land an animation on a specific word, read the word times in
   `build/<slug>/tts/whisper.json` and adjust the fractions.
