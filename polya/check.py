"""Score a finished workbook and say where the weak spots are.

You mark the paper against the answer key, then report what you missed and how
confident you felt (the sure / unsure / stuck circles). The combination matters:
  sure + wrong     a misconception. The most valuable thing to find.
  unsure + right   the idea is there but shaky. Needs another rep.
  stuck            you could not start. Rewatch that part of the video first.
"""
import datetime
import json

REVIEW_GAPS = [2, 7, 21]  # days until the next attempt; widening gaps help memory


def _clock(seconds: float) -> str:
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def check(lesson, missed: list[int], unsure: list[int], stuck: list[int]) -> None:
    n = len(lesson.problems)
    for group in (missed, unsure, stuck):
        bad = [x for x in group if not 1 <= x <= n]
        if bad:
            raise SystemExit(f"Problem numbers run 1 to {n}; got {bad}.")

    today = datetime.date.today()
    results = []
    for i, p in enumerate(lesson.problems, 1):
        feel = "stuck" if i in stuck else "unsure" if i in unsure else "sure"
        results.append({"n": i, "skill": p["skill"], "correct": i not in missed, "feel": feel})

    log_path = lesson.root / "progress" / f"{lesson.slug}.json"
    log_path.parent.mkdir(exist_ok=True)
    history = json.loads(log_path.read_text()) if log_path.exists() else []
    history.append({"date": today.isoformat(), "results": results})
    log_path.write_text(json.dumps(history, indent=1))

    spans = {}
    if lesson.timings_path.exists():
        for t in json.loads(lesson.timings_path.read_text()):
            if t.get("skill"):
                spans.setdefault(t["skill"], []).append(f"{_clock(t['start'])}-{_clock(t['end'])}")

    score = sum(r["correct"] for r in results)
    print(f"\n{lesson.title}: {score}/{n} correct  (attempt {len(history)}, {today})")
    if len(history) > 1:
        before = sum(r["correct"] for r in history[-2]["results"])
        print(f"Last attempt: {before}/{n} on {history[-2]['date']}")

    # a skill is weak if any of its problems was missed, or you were stuck on one
    weak = {}
    for r in results:
        if not r["correct"] or r["feel"] == "stuck":
            weak.setdefault(r["skill"], []).append(r["n"])
    if weak:
        print("\nWeak spots")
        for skill, nums in sorted(weak.items(), key=lambda kv: -len(kv[1])):
            where = f"  rewatch {', '.join(spans[skill])}" if skill in spans else ""
            print(f"  {lesson.skills[skill]}")
            print(f"    problems {', '.join(map(str, nums))}{where}")
    else:
        print("\nNo weak spots this round.")

    flags = []
    for r in results:
        if not r["correct"] and r["feel"] == "sure":
            flags.append(f"  #{r['n']}  sure but wrong: a misconception. Write it in the mistake log.")
        elif r["correct"] and r["feel"] != "sure":
            flags.append(f"  #{r['n']}  right but {r['feel']}: do one more problem like it.")
    if flags:
        print("\nWorth a second look")
        print("\n".join(flags))

    gap = REVIEW_GAPS[min(len(history), len(REVIEW_GAPS)) - 1]
    redo = "the problems you missed" if weak else "two or three problems, cold"
    print(f"\nNext: redo {redo} on {today + datetime.timedelta(days=gap)} without the video.\n")
