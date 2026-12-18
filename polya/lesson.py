"""Find and load lessons. A lesson is a folder: lessons/<slug>/lesson.yaml + scene.py."""
from pathlib import Path

import yaml


def repo_root() -> Path:
    """Walk up from the current folder until we find the one that holds lessons/."""
    here = Path.cwd().resolve()
    for folder in [here, *here.parents]:
        if (folder / "lessons").is_dir():
            return folder
    raise SystemExit("Run polya from inside the polya-learning repo (no lessons/ folder found).")


class Lesson:
    def __init__(self, slug: str):
        self.root = repo_root()
        self.slug = slug
        self.dir = self.root / "lessons" / slug
        path = self.dir / "lesson.yaml"
        if not path.exists():
            raise SystemExit(f"No lesson at {path}. Try: polya list")
        self.data = yaml.safe_load(path.read_text())
        self.title = self.data["title"]
        self.skills = self.data["skills"]          # skill id -> one-line description
        self.narration = self.data["narration"]    # list of {id, skill?, say}
        self.problems = self.data["problems"]      # list of {skill, text, ...}
        # build/ holds caches and intermediates, out/ holds what you actually open
        self.build = self.root / "build" / slug
        self.out = self.root / "out" / slug
        self.build.mkdir(parents=True, exist_ok=True)
        self.out.mkdir(parents=True, exist_ok=True)

    @property
    def timings_path(self) -> Path:
        return self.build / "timings.json"


def all_slugs() -> list[str]:
    return sorted(p.parent.name for p in (repo_root() / "lessons").glob("*/lesson.yaml"))
