"""Render a lesson's Manim scene against the narration timings, then add the audio."""
import os
import subprocess
import sys
from pathlib import Path

QUALITY = {"low": "l", "medium": "m", "high": "h"}  # 480p15, 720p30, 1080p60


def render(lesson, quality: str = "high") -> Path:
    scene = lesson.dir / "scene.py"
    if not scene.exists():
        raise SystemExit(f"{scene} is missing.")
    media = lesson.build / "manim"
    env = dict(os.environ, POLYA_TIMINGS=str(lesson.timings_path))
    # sys.executable keeps us inside the same virtual environment that runs polya
    cmd = [sys.executable, "-m", "manim", "render", f"-q{QUALITY[quality]}",
           "--media_dir", str(media), "-o", "silent", "--disable_caching",
           str(scene), "Lesson"]
    result = subprocess.run(cmd, env=env, cwd=lesson.root, capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit("Manim failed:\n" + (result.stderr or result.stdout)[-3000:])
    for line in result.stdout.splitlines():
        if line.startswith("[polya]"):
            print("  " + line)
    found = sorted(media.glob("videos/**/silent.mp4"), key=lambda p: p.stat().st_mtime)
    if not found:
        raise SystemExit("Manim finished but wrote no video.")
    return found[-1]


def mux(lesson, silent: Path, audio: Path) -> Path:
    """Combine picture and voice. The voice is levelled to a normal listening volume."""
    final = lesson.out / f"{lesson.slug}.mp4"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(audio),
         "-filter:a", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(final)],
        check=True)
    return final
