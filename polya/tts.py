"""Turn a lesson's narration into one audio file plus the time each segment starts and ends.

Two voices:
  obama  the Hugging Face space AI-Voice-Generator/Obama-AI-Voice. It allows only a few
         requests per IP address, so the script is sent in as few parts as possible
         (about 40 seconds each) and every part is cached. Where each beat starts inside
         a part is found afterwards, from a Whisper transcript or from the pauses.
  say    the voice built into macOS. Free, offline, unlimited. Each segment is spoken
         separately, so its timings are exact.
"""
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import wave
from pathlib import Path

RATE = 48000          # everything is converted to 48 kHz mono 16-bit so clips can be joined
LEAD = 0.5            # silence before the first word
TAIL = 1.2            # silence after the last word
GAP = 0.35            # pause between segments (say voice only)
OBAMA_SPACE = "AI-Voice-Generator/Obama-AI-Voice"
OBAMA_MAX_CHARS = 1700  # the space rejects 1800+
# The space drops words about 50 seconds into a long request (seen twice, Dec 2026), so the
# script is sent in parts short enough to stay well under that: about 40 seconds each.
OBAMA_PART_CHARS = 680
ROOT = Path.cwd()       # repo root; set by synthesize()


class VoiceUnavailable(Exception):
    """The remote voice refused (quota, outage). The caller may fall back to `say`."""


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def _to_wav(src: Path, dst: Path) -> None:
    _run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", str(RATE), "-ac", "1",
          "-c:a", "pcm_s16le", str(dst)])


def _frames(path: Path) -> bytes:
    with wave.open(str(path), "rb") as w:
        return w.readframes(w.getnframes())


def _silence(seconds: float) -> bytes:
    return b"\x00\x00" * round(seconds * RATE)


def _write(path: Path, chunks: list[bytes]) -> float:
    """Join raw audio chunks into one wav. Returns its length in seconds."""
    data = b"".join(chunks)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)
    return len(data) / 2 / RATE


def _seconds(chunk: bytes) -> float:
    return len(chunk) / 2 / RATE


# ---------------------------------------------------------------- say (macOS)

def _say(segments: list[dict], work: Path) -> tuple[list[bytes], list[float]]:
    if not shutil.which("say"):
        raise SystemExit("The `say` voice needs macOS.")
    chunks, lengths = [], []
    for i, seg in enumerate(segments):
        raw = work / f"say-{i}.aiff"
        wav = work / f"say-{i}.wav"
        _run(["say", "-o", str(raw), seg["say"]])
        _to_wav(raw, wav)
        chunk = _frames(wav)
        if i < len(segments) - 1:
            chunk += _silence(GAP)
        chunks.append(chunk)
        lengths.append(_seconds(chunk))
    return chunks, lengths


# ---------------------------------------------------------------- obama (Hugging Face space)

def _find_audio(result) -> str | None:
    """The space returns (status, audio, ...). Pull out whichever item is the audio file."""
    items = result if isinstance(result, (list, tuple)) else [result]
    for item in items:
        if isinstance(item, dict):
            item = item.get("path") or item.get("url")
        if isinstance(item, str) and re.search(r"\.(mp3|wav|m4a|ogg|flac)(\?|$)", item, re.I):
            return item
    return None


def _obama_request(text: str, dst: Path) -> None:
    from gradio_client import Client  # imported here so `say` works without it

    if len(text) > OBAMA_MAX_CHARS:
        raise VoiceUnavailable(f"script is {len(text)} characters; the space allows {OBAMA_MAX_CHARS}")
    try:
        client = Client(OBAMA_SPACE, verbose=False)
        result = client.predict(text, "🇺🇸 English",
                                api_name="/generate_obama_voice_with_realtime_updates")
    except Exception as err:  # network errors, space asleep, queue errors
        raise VoiceUnavailable(f"space call failed: {err}") from err
    audio = _find_audio(result)
    if not audio:
        status = result[0] if isinstance(result, (list, tuple)) else result
        raise VoiceUnavailable(f"no audio came back (status: {str(status)[:120]})")
    if audio.startswith("http"):
        raw = dst.with_suffix(".download")
        _run(["curl", "-sSL", "-m", "120", "-o", str(raw), audio])
    else:
        raw = Path(audio)
    _to_wav(raw, dst)


def _pauses(wav: Path) -> list[tuple[float, float]]:
    """Every quiet stretch in the audio, as (start, end) seconds."""
    out = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(wav), "-af", "silencedetect=noise=-32dB:d=0.2",
         "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(starts, ends))


def _voiced(t: float, pauses: list[tuple[float, float]]) -> float:
    """Seconds of actual speech before time t (pauses removed)."""
    return t - sum(min(b, t) - a for a, b in pauses if a < t)


def _guess_cuts(total: float, pauses: list, segments: list[dict]) -> list[float]:
    """Fallback when Whisper is not installed: assume SPEAKING time (not clock time)
    is proportional to character count, then cut at the pause closest to each guess."""
    speech = _voiced(total, pauses)
    weights = [len(s["say"]) for s in segments]
    cuts, running = [], 0
    for weight in weights[:-1]:
        running += weight
        want = speech * running / sum(weights)
        options = [p for p in pauses if not cuts or p[0] > cuts[-1] + 0.5]
        if not options:
            cuts.append(min(total, (cuts[-1] if cuts else 0) + 1.0))
            continue
        a, b = min(options, key=lambda p: abs(_voiced(p[0], pauses) - want))
        cuts.append((a + b) / 2)
    return cuts


def _whisper_model() -> Path | None:
    """Whisper is optional. Point POLYA_WHISPER_MODEL at a ggml model, or put one in models/."""
    if not shutil.which("whisper-cli"):
        return None
    candidates = [os.environ.get("POLYA_WHISPER_MODEL"), *sorted((ROOT / "models").glob("ggml-*.bin"))]
    for c in candidates:
        if c and Path(c).expanduser().exists():
            return Path(c).expanduser()
    return None


def _norm(word: str) -> str:
    return re.sub(r"[^a-z0-9]", "", word.lower())


def _whisper_cuts(wav: Path, pauses: list, segments: list[dict], model: Path) -> list[float]:
    """Transcribe the audio with word timestamps and match it against the script.

    This finds where each segment really starts, and also catches a failure the remote
    voice sometimes has: silently skipping words.
    """
    small = wav.with_name("whisper-16k.wav")
    _run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-ar", "16000", "-ac", "1", str(small)])
    prefix = wav.with_name("whisper")
    _run(["whisper-cli", "-m", str(model), "-f", str(small), "-ml", "1", "-sow", "-oj",
          "-of", str(prefix)])
    heard = [(_norm(w["text"]), w["offsets"]["from"] / 1000)
             for w in json.loads(prefix.with_suffix(".json").read_text())["transcription"]]
    heard = [(w, t) for w, t in heard if w]
    script = [(_norm(w), i) for i, s in enumerate(segments) for w in s["say"].split() if _norm(w)]

    # longest matching runs of words between what was written and what was heard
    blocks = difflib.SequenceMatcher(None, [w for w, _ in script], [w for w, _ in heard],
                                     autojunk=False).get_matching_blocks()
    first_heard, got = {}, set()
    for block in blocks:
        for k in range(block.size):
            got.add(block.a + k)
            first_heard.setdefault(script[block.a + k][1], heard[block.b + k][1])
    # four or more script words in a row that were never heard = probably skipped
    words = [w for s in segments for w in s["say"].split() if _norm(w)]
    run = []
    for i in range(len(script) + 1):
        if i < len(script) and i not in got:
            run.append(i)
            continue
        if len(run) >= 4:
            beat = segments[script[run[0]][1]]["id"]
            print(f"  warning: the voice may have skipped \"{' '.join(words[j] for j in run)}\" "
                  f"in beat '{beat}'. Listen to that part.")
        run = []

    cuts = []
    for i in range(1, len(segments)):
        t = first_heard.get(i)
        if t is None:
            return _guess_cuts(_total(wav), pauses, segments)
        # cut in the middle of the pause just before the segment's first word
        before = [p for p in pauses if p[0] < t + 0.3]
        near = min(before, key=lambda p: abs(p[1] - t)) if before else None
        cuts.append(sum(near) / 2 if near and abs(near[1] - t) < 1.0 else max(0.0, t - 0.15))
    return cuts


def _total(wav: Path) -> float:
    with wave.open(str(wav), "rb") as w:
        return w.getnframes() / RATE


def _split(wav: Path, segments: list[dict]) -> list[float]:
    """Length of each segment inside one continuous recording."""
    total = _total(wav)
    pauses = [(a, b) for a, b in _pauses(wav) if a > 0.3 and b < total - 0.3]
    model = _whisper_model()
    if model:
        cuts = _whisper_cuts(wav, pauses, segments, model)
    else:
        print("  note: Whisper not found, so beat timings are estimated from pauses.")
        cuts = _guess_cuts(total, pauses, segments)
    edges = [0.0, *cuts, total]
    return [b - a for a, b in zip(edges, edges[1:])]


def _groups(segments: list[dict]) -> list[list[dict]]:
    """Pack consecutive segments into requests of at most OBAMA_PART_CHARS characters."""
    groups, size = [[]], 0
    for seg in segments:
        if groups[-1] and size + len(seg["say"]) > OBAMA_PART_CHARS:
            groups.append([])
            size = 0
        groups[-1].append(seg)
        size += len(seg["say"])
    return groups


def _obama(segments: list[dict], work: Path) -> tuple[list[bytes], list[float]]:
    chunks, lengths = [], []
    groups = _groups(segments)
    for i, group in enumerate(groups):
        text = "\n\n".join(s["say"] for s in group)
        # each part is cached by its own text, so editing one beat only re-requests its part
        wav = work / f"obama-{hashlib.sha1(text.encode()).hexdigest()[:10]}.wav"
        if not wav.exists():
            print(f"  requesting Obama voice, part {i + 1} of {len(groups)} ({len(text)} characters)...")
            _obama_request(text, wav)
        chunk, part = _frames(wav), _split(wav, group)
        if i < len(groups) - 1:
            chunk += _silence(GAP)
            part[-1] += GAP
        chunks.append(chunk)
        lengths += part
    return chunks, lengths


# ---------------------------------------------------------------- public entry point

def synthesize(lesson, voice: str = "obama", fallback: bool = True) -> tuple[Path, list[dict], str]:
    """Return (wav path, timings, voice actually used). Cached per voice + script."""
    global ROOT
    ROOT = lesson.root
    segments = lesson.narration
    script = "\n\n".join(s["say"] for s in segments)

    def cached(name: str):
        key = hashlib.sha1(f"{name}\n{script}".encode()).hexdigest()[:10]
        return lesson.build / f"voice-{name}-{key}.wav", lesson.build / f"voice-{name}-{key}.json"

    wav, meta = cached(voice)
    if not (wav.exists() and meta.exists()):
        work = lesson.build / "tts"
        work.mkdir(exist_ok=True)
        try:
            chunks, lengths = (_obama if voice == "obama" else _say)(segments, work)
        except VoiceUnavailable as err:
            if not fallback:
                raise SystemExit(f"Obama voice unavailable: {err}")
            print(f"  Obama voice unavailable ({err}). Falling back to the macOS voice.")
            return synthesize(lesson, "say", fallback=False)
        _write(wav, [_silence(LEAD), *chunks, _silence(TAIL)])
        # the lead-in belongs to the first segment and the tail to the last
        lengths[0] += LEAD
        lengths[-1] += TAIL
        timings, t = [], 0.0
        for seg, length in zip(segments, lengths):
            timings.append({"id": seg["id"], "skill": seg.get("skill"),
                            "start": round(t, 3), "end": round(t + length, 3)})
            t += length
        meta.write_text(json.dumps(timings, indent=1))
    timings = json.loads(meta.read_text())
    lesson.timings_path.write_text(json.dumps(timings, indent=1))
    return wav, timings, voice
