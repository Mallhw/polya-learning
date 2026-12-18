"""Structural checks for every lesson. Run with:  .venv/bin/python tests/test_lessons.py

These catch the mistakes that break a build or the weak-spot report: a problem tagged
with a skill that does not exist, a narration beat with no matching block in scene.py,
a script too long for the voice service. They do not check that answers are correct.
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PART_LIMIT = 680     # characters per Obama-voice request (polya/tts.py OBAMA_PART_CHARS)
BEAT_LIMIT = 300


def check(slug: str) -> list[str]:
    folder = ROOT / "lessons" / slug
    problems_found = []

    def bad(message):
        problems_found.append(f"{slug}: {message}")

    data = yaml.safe_load((folder / "lesson.yaml").read_text())
    for key in ("title", "skills", "narration", "problems"):
        if not data.get(key):
            bad(f"lesson.yaml is missing '{key}'")
            return problems_found
    skills = data["skills"]

    # narration
    ids = [beat.get("id") for beat in data["narration"]]
    if len(ids) != len(set(ids)):
        bad("two narration beats share an id")
    for beat in data["narration"]:
        if beat.get("skill") and beat["skill"] not in skills:
            bad(f"beat '{beat['id']}' names unknown skill '{beat['skill']}'")
        if len(beat["say"]) > BEAT_LIMIT:
            bad(f"beat '{beat['id']}' is {len(beat['say'])} characters (limit {BEAT_LIMIT})")
        if re.search(r"[$\\^_{}]", beat["say"]):
            bad(f"beat '{beat['id']}' contains LaTeX symbols; `say` is read aloud")
    if not data["narration"][-1]["say"].rstrip().endswith("problems."):
        bad("the last beat should end by sending the viewer to the problems")

    # problems
    for number, problem in enumerate(data["problems"], 1):
        for key in ("skill", "text", "answer", "solution"):
            if not str(problem.get(key, "")).strip():
                bad(f"problem {number} is missing '{key}'")
        if problem.get("skill") not in skills:
            bad(f"problem {number} names unknown skill '{problem.get('skill')}'")
        text = " ".join(str(problem.get(k, "")) for k in ("text", "answer", "solution"))
        text += " ".join(problem.get("parts", []))
        if text.replace("\\$", "").count("$") % 2:
            bad(f"problem {number} has an unclosed $ (odd number of math delimiters)")
    untested = [s for s in skills if not any(p.get("skill") == s for p in data["problems"])]
    if untested:
        bad(f"no problem tests skill(s): {', '.join(untested)}")

    # scene.py must have exactly one block per narration beat, in the same order
    scene = folder / "scene.py"
    if not scene.exists():
        bad("scene.py is missing")
    else:
        source = scene.read_text()
        blocks = re.findall(r"self\.beat\(\s*[\"']([\w-]+)[\"']", source)
        if blocks != ids:
            bad(f"scene.py beats {blocks} do not match narration beats {ids}")
        if "class Lesson(PolyaScene)" not in source:
            bad("scene.py must define `class Lesson(PolyaScene)`")
    return problems_found


def main() -> int:
    slugs = sorted(p.parent.name for p in (ROOT / "lessons").glob("*/lesson.yaml"))
    failures = []
    for slug in slugs:
        found = check(slug)
        failures += found
        print(f"{'FAIL' if found else 'ok  '} {slug}")
    for line in failures:
        print("  " + line)
    print(f"\n{len(slugs) - len({f.split(':')[0] for f in failures})}/{len(slugs)} lessons pass")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
