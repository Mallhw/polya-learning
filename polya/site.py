"""A small local website for the lessons: watch, open the workbook, mark your work.

`polya site` writes out/index.html (one self-contained page). `polya serve` serves the
out/ folder. The server answers Range requests, which Safari needs to play or seek video.
"""
import json
import os
import re
import subprocess
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .lesson import Lesson, all_slugs, repo_root


def _duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def _lesson_data(slug: str) -> dict:
    lesson = Lesson(slug)
    subject = lesson.data.get("subject", "")
    # "CS109 · Unit 3" -> course "CS109", label "Unit 3"; anything else is its own group
    course, _, label = subject.partition(" · ")
    video = lesson.out / f"{slug}.mp4"
    beats = json.loads(lesson.timings_path.read_text()) if lesson.timings_path.exists() else []

    def rel(name: str):
        return f"{slug}/{name}" if (lesson.out / name).exists() else None

    return {
        "slug": slug, "title": lesson.title, "course": course or "Lessons", "label": label,
        "skills": lesson.skills, "beats": beats,
        "problems": [{"n": i, "skill": p["skill"]} for i, p in enumerate(lesson.problems, 1)],
        "video": rel(f"{slug}.mp4"), "duration": _duration(video) if video.exists() else 0,
        "workbook": rel(f"{slug}-problems.pdf"), "answers": rel(f"{slug}-answers.pdf"),
    }


def build() -> Path:
    lessons = []
    for slug in all_slugs():
        try:
            lessons.append(_lesson_data(slug))
        except Exception as err:  # one broken lesson should not take the site down
            print(f"  skipped {slug}: {err}")
    # </ inside a <script> block would end it early, so it is escaped
    data = json.dumps(lessons).replace("</", "<\\/")
    out = repo_root() / "out"
    out.mkdir(exist_ok=True)
    page = out / "index.html"
    page.write_text(PAGE.replace("__DATA__", data))
    return page


class _Handler(SimpleHTTPRequestHandler):
    """Static files plus HTTP Range support (video players ask for byte ranges)."""

    def send_head(self):
        path = self.translate_path(self.path)
        header = self.headers.get("Range")
        match = re.match(r"bytes=(\d*)-(\d*)$", header or "")
        if not match or not os.path.isfile(path):
            return super().send_head()
        size = os.path.getsize(path)
        first, last = match.groups()
        if first:
            start, end = int(first), min(int(last), size - 1) if last else size - 1
        else:  # "bytes=-500" means the final 500 bytes
            start, end = max(0, size - int(last or 0)), size - 1
        if start > end or start >= size:
            self.send_error(416, "Requested range not satisfiable")
            return None
        handle = open(path, "rb")
        handle.seek(start)
        self._left = end - start + 1
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(self._left))
        self.end_headers()
        return handle

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def copyfile(self, source, output):
        left = getattr(self, "_left", None)
        if left is None:
            return super().copyfile(source, output)
        self._left = None
        while left > 0:
            chunk = source.read(min(65536, left))
            if not chunk:
                break
            output.write(chunk)
            left -= len(chunk)

    def log_message(self, *args):
        pass  # keep the terminal quiet


def serve(port: int = 8811, host: str = "127.0.0.1") -> None:
    page = build()
    os.chdir(page.parent)
    print(f"polya site: http://{host}:{port}  (Ctrl-C to stop)")
    ThreadingHTTPServer((host, port), _Handler).serve_forever()


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>polya</title>
<style>
  :root { --blue:#2634ac; --ink:#15171c; --gray:#6f7482; --line:#dfe2ec; --soft:#f5f6fa;
          --serif:"Source Serif 4","Source Serif Pro",Charter,"Iowan Old Style",Georgia,serif;
          --sans:-apple-system,BlinkMacSystemFont,"Source Sans 3","Helvetica Neue",Arial,sans-serif; }
  * { box-sizing:border-box }
  body { margin:0; color:var(--ink); font:17px/1.5 var(--serif); background:#fff }
  button, input { font:inherit }
  .wrap { display:grid; grid-template-columns:290px 1fr; min-height:100vh }
  nav { border-right:1px solid var(--line); padding:28px 20px; position:sticky; top:0; height:100vh; overflow:auto }
  nav h1 { font-size:26px; margin:0 0 2px; letter-spacing:-.01em }
  nav p { margin:0 0 22px; color:var(--gray); font:13px var(--sans) }
  .group { font:600 12px var(--sans); color:var(--blue); margin:20px 0 6px; letter-spacing:.02em }
  nav a { display:flex; gap:10px; padding:7px 9px; border-radius:7px; color:inherit; text-decoration:none; font-size:15.5px; line-height:1.3 }
  nav a:hover { background:var(--soft) }
  nav a.on { background:var(--soft); font-weight:600 }
  nav a .num { color:var(--blue); min-width:14px }
  nav a .state { margin-left:auto; font:12px var(--sans); color:var(--gray); white-space:nowrap; padding-top:2px }
  main { padding:40px 48px 80px; max-width:980px; width:100% }
  .eyebrow { font:600 14px var(--sans); color:var(--blue) }
  h2 { font-size:40px; line-height:1.1; margin:6px 0 22px; letter-spacing:-.015em }
  video { width:100%; aspect-ratio:16/9; background:#0d0d12; border-radius:10px; display:block }
  .missing { aspect-ratio:16/9; border:1px dashed var(--line); border-radius:10px; display:grid; place-items:center; color:var(--gray); font:14px var(--sans) }
  .beats { display:flex; flex-wrap:wrap; gap:8px; margin:14px 0 0 }
  .beats button { border:1px solid var(--line); background:#fff; border-radius:999px; padding:5px 12px; font:13px var(--sans); cursor:pointer; color:var(--ink) }
  .beats button:hover { border-color:var(--blue) }
  .beats b { color:var(--blue); font-weight:600; margin-right:6px; font-variant-numeric:tabular-nums }
  .files { display:flex; gap:10px; margin:26px 0 0; flex-wrap:wrap; align-items:center }
  .btn { display:inline-block; padding:9px 16px; border-radius:8px; font:600 14px var(--sans); text-decoration:none; border:1px solid var(--blue); cursor:pointer }
  .btn.primary { background:var(--blue); color:#fff }
  .btn.ghost { background:#fff; color:var(--blue) }
  .hint { font:13px var(--sans); color:var(--gray) }
  h3 { font-size:24px; margin:44px 0 4px }
  .sub { color:var(--gray); font:14px var(--sans); margin:0 0 14px }
  table { border-collapse:collapse; width:100% }
  td { border-top:1px solid var(--line); padding:9px 6px; vertical-align:middle }
  td.n { color:var(--blue); font-size:21px; width:42px }
  td.skill { font:13.5px var(--sans); color:var(--gray) }
  .seg { display:inline-flex; border:1px solid var(--line); border-radius:8px; overflow:hidden }
  .seg label { font:13px var(--sans); padding:5px 11px; cursor:pointer; border-left:1px solid var(--line); user-select:none }
  .seg label:first-child { border-left:0 }
  .seg input { position:absolute; opacity:0; pointer-events:none }
  .seg label:has(input:checked) { background:var(--blue); color:#fff }
  .seg.wrong label:has(input[value="0"]:checked) { background:#b3261e }
  .seg label:has(input:focus-visible) { outline:2px solid var(--blue); outline-offset:-2px }
  #report { margin-top:22px; border:1px solid var(--line); border-radius:10px; padding:20px 22px; display:none }
  #report h4 { margin:0 0 8px; font-size:20px }
  #report .k { font:600 12px var(--sans); color:var(--blue); margin:16px 0 4px }
  #report ul { margin:0; padding-left:20px } #report li { margin:3px 0 }
  #report a { color:var(--blue) }
  .history { font:13px var(--sans); color:var(--gray); margin-top:10px }
  @media (max-width:820px) { .wrap { grid-template-columns:1fr } nav { position:static; height:auto; border-right:0; border-bottom:1px solid var(--line) } main { padding:26px 20px 60px } h2 { font-size:32px } td.skill { display:none } }
</style>
<div class="wrap">
  <nav><h1>polya</h1><p>Watch once. Close it. Work the problems.</p><div id="list"></div></nav>
  <main id="main"></main>
</div>
<script>
const LESSONS = __DATA__;
const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const clock = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
const GAPS = [2, 7, 21];   // days until the next attempt

function history(slug) { try { return JSON.parse(localStorage.getItem('polya:' + slug)) || [] } catch { return [] } }

function renderList(current) {
  const groups = {};
  LESSONS.forEach(l => (groups[l.course] ||= []).push(l));
  $('#list').innerHTML = Object.entries(groups).map(([name, ls]) =>
    `<div class="group">${esc(name)}</div>` + ls.map(l => {
      const h = history(l.slug), last = h[h.length - 1];
      const state = last ? `${last.results.filter(r => r.correct).length}/${last.results.length}` : (l.video ? clock(l.duration) : 'not built');
      const num = (l.label.match(/\d+/) || [''])[0];
      return `<a href="#${l.slug}" class="${l.slug === current ? 'on' : ''}"><span class="num">${num}</span><span>${esc(l.title)}</span><span class="state">${state}</span></a>`;
    }).join('')).join('');
}

function renderLesson(l) {
  const spans = {};
  l.beats.forEach(b => { if (b.skill) (spans[b.skill] ||= []).push(b) });
  const beats = l.beats.map(b => `<button data-t="${b.start}"><b>${clock(b.start)}</b>${esc(l.skills[b.skill] || b.id)}</button>`).join('');
  const rows = l.problems.map(p => `<tr>
      <td class="n">${p.n}</td><td class="skill">${esc(l.skills[p.skill])}</td>
      <td><span class="seg wrong"><label><input type="radio" name="c${p.n}" value="1" checked>right</label><label><input type="radio" name="c${p.n}" value="0">wrong</label></span></td>
      <td><span class="seg">${['sure','unsure','stuck'].map((f, i) => `<label><input type="radio" name="f${p.n}" value="${f}" ${i ? '' : 'checked'}>${f}</label>`).join('')}</span></td>
    </tr>`).join('');
  $('#main').innerHTML = `
    <div class="eyebrow">${esc([l.course, l.label].filter(Boolean).join(' · '))}</div>
    <h2>${esc(l.title)}</h2>
    ${l.video ? `<video id="v" controls preload="metadata" src="${l.video}"></video>` : `<div class="missing">Not built yet. Run: polya build ${l.slug}</div>`}
    <div class="beats">${l.video ? beats : ''}</div>
    <div class="files">
      ${l.workbook ? `<a class="btn primary" href="${l.workbook}" target="_blank">Workbook (PDF)</a>` : ''}
      ${l.answers ? `<a class="btn ghost" href="${l.answers}" target="_blank">Answer key</a><span class="hint">Open the key only after you finish.</span>` : ''}
    </div>
    <h3>Mark your work</h3>
    <p class="sub">Check each problem against the key, then copy the circle you filled in.</p>
    <table>${rows}</table>
    <div class="files"><button class="btn primary" id="go">Find my weak spots</button><span class="history" id="hist"></span></div>
    <div id="report"></div>`;
  const video = $('#v');
  const seek = t => { if (video) { video.currentTime = t; video.play(); video.scrollIntoView({behavior:'smooth', block:'center'}) } };
  $('.beats').addEventListener('click', e => { const b = e.target.closest('button'); if (b) seek(+b.dataset.t) });
  const showHistory = () => { const h = history(l.slug); $('#hist').textContent = h.length ? 'Past attempts: ' + h.map(a => `${a.results.filter(r => r.correct).length}/${a.results.length} on ${a.date}`).join(', ') : '' };
  showHistory();
  $('#go').addEventListener('click', () => {
    const results = l.problems.map(p => ({ n: p.n, skill: p.skill,
      correct: $(`input[name=c${p.n}]:checked`).value === '1', feel: $(`input[name=f${p.n}]:checked`).value }));
    const h = history(l.slug);
    const today = new Date(), iso = d => d.toLocaleDateString('en-CA');
    h.push({ date: iso(today), results });
    localStorage.setItem('polya:' + l.slug, JSON.stringify(h));
    const weak = {};
    results.forEach(r => { if (!r.correct || r.feel === 'stuck') (weak[r.skill] ||= []).push(r.n) });
    const flags = results.map(r => !r.correct && r.feel === 'sure' ? `<li><b>#${r.n}</b> sure but wrong: a misconception. Write it in the mistake log.</li>`
      : r.correct && r.feel !== 'sure' ? `<li><b>#${r.n}</b> right but ${r.feel}: do one more problem like it.</li>` : '').join('');
    const weakHtml = Object.entries(weak).sort((a, b) => b[1].length - a[1].length).map(([s, ns]) =>
      `<li>${esc(l.skills[s])} <span class="hint">(problems ${ns.join(', ')})</span>${(spans[s] || []).map(b => ` <a href="#" data-t="${b.start}">rewatch ${clock(b.start)}</a>`).join('')}</li>`).join('');
    const next = new Date(today); next.setDate(next.getDate() + GAPS[Math.min(h.length, GAPS.length) - 1]);
    const score = results.filter(r => r.correct).length;
    const box = $('#report');
    box.style.display = 'block';
    box.innerHTML = `<h4>${score}/${results.length} correct</h4>
      <div class="k">WEAK SPOTS</div><ul>${weakHtml || '<li>None this round.</li>'}</ul>
      ${flags ? `<div class="k">WORTH A SECOND LOOK</div><ul>${flags}</ul>` : ''}
      <div class="k">NEXT</div>Redo ${weakHtml ? 'the problems you missed' : 'two or three problems, cold'} on ${iso(next)}, without the video.`;
    box.querySelectorAll('a[data-t]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); seek(+a.dataset.t) }));
    showHistory(); renderList(l.slug);
    box.scrollIntoView({behavior:'smooth', block:'nearest'});
  });
}

function route() {
  const slug = decodeURIComponent(location.hash.slice(1));
  const lesson = LESSONS.find(l => l.slug === slug) || LESSONS.find(l => l.video) || LESSONS[0];
  renderList(lesson.slug); renderLesson(lesson); window.scrollTo(0, 0);
}
addEventListener('hashchange', route); route();
</script>
</html>
"""
