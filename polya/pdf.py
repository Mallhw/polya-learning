"""Typeset a lesson's problems (and a separate answer key) with LaTeX."""
import json
import shutil
import subprocess
from pathlib import Path

STY = Path(__file__).parent / "tex" / "polya.sty"


def _clock(seconds: float) -> str:
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def _problem(number: int, p: dict) -> str:
    lines = [rf"\begin{{problem}}{{{number}}}{{{p.get('space', 4)}}}", p["text"].strip()]
    if p.get("code"):
        lines += [r"\begin{lstlisting}", p["code"].rstrip("\n"), r"\end{lstlisting}"]
    if p.get("parts"):
        lines.append(r"\begin{parts}")
        lines += [rf"\item {part.strip()}" for part in p["parts"]]
        lines.append(r"\end{parts}")
    lines.append(r"\end{problem}")
    return "\n".join(lines)


def _document(body: str) -> str:
    return "\\documentclass[11pt]{article}\n\\usepackage{polya}\n\\begin{document}\n" + body + "\n\\end{document}\n"


def problems_tex(lesson) -> str:
    art = lesson.data.get("art", "").strip()
    body = [rf"\lessonhead{{{lesson.data.get('subject', 'Problems')}}}{{{lesson.title}}}{{{art}}}"]
    body += [_problem(i, p) for i, p in enumerate(lesson.problems, 1)]
    body += [r"\clearpage", r"\mistakelog{9}"]
    return _document("\n\n".join(body))


def answers_tex(lesson) -> str:
    body = [rf"\lessonhead{{Answers}}{{{lesson.title}}}{{}}"]
    for i, p in enumerate(lesson.problems, 1):
        skill = lesson.skills[p["skill"]]
        body.append(rf"\answer{{{i}}}{{{skill}}}{{{p['answer'].strip()}}}{{{p['solution'].strip()}}}")
    # "Where to look": each skill, the problems that test it, and where the video covers it
    spans = {}
    if lesson.timings_path.exists():
        for t in json.loads(lesson.timings_path.read_text()):
            if t.get("skill"):
                spans.setdefault(t["skill"], []).append(f"{_clock(t['start'])}--{_clock(t['end'])}")
    rows = []
    for skill, text in lesson.skills.items():
        nums = ", ".join(str(i) for i, p in enumerate(lesson.problems, 1) if p["skill"] == skill)
        rows.append(rf"{text} & {nums} & {', '.join(spans.get(skill, [])) or '---'} \\")
    body.append(
        # a minipage cannot split across pages, so the heading stays with its table
        r"\par\vspace{1em}\noindent\begin{minipage}{\textwidth}"
        r"{\fontsize{19}{22}\selectfont\bfseries Where to look}\par\vspace{0.8em}" "\n"
        r"{\small\renewcommand{\arraystretch}{1.5}"
        r"\begin{tabular}{@{}p{0.56\textwidth}p{0.16\textwidth}p{0.2\textwidth}@{}}" "\n"
        r"{\sffamily\bfseries\footnotesize If you missed this idea} & "
        r"{\sffamily\bfseries\footnotesize Problems} & {\sffamily\bfseries\footnotesize Video} \\ \hline" "\n"
        + "\n".join(rows) + "\n" r"\end{tabular}}\end{minipage}")
    return _document("\n\n".join(body))


def _compile(tex: str, name: str, work: Path, out: Path) -> Path:
    work.mkdir(parents=True, exist_ok=True)
    shutil.copy(STY, work / "polya.sty")
    (work / f"{name}.tex").write_text(tex)
    if shutil.which("latexmk"):
        cmd = ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"]
    elif shutil.which("pdflatex"):
        cmd = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"]
    else:
        raise SystemExit("No LaTeX found. Install it with: brew install texlive")
    result = subprocess.run(cmd, cwd=work, capture_output=True, text=True)
    if result.returncode != 0:
        tail = "\n".join(result.stdout.splitlines()[-25:])
        raise SystemExit(f"LaTeX failed on {name}.tex:\n{tail}")
    out.mkdir(parents=True, exist_ok=True)
    final = out / f"{name}.pdf"
    shutil.copy(work / f"{name}.pdf", final)
    return final


def build(lesson) -> tuple[Path, Path]:
    work = lesson.build / "tex"
    problems = _compile(problems_tex(lesson), f"{lesson.slug}-problems", work, lesson.out)
    answers = _compile(answers_tex(lesson), f"{lesson.slug}-answers", work, lesson.out)
    return problems, answers
