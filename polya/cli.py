"""Command line: polya build | voice | video | pdf | check | list"""
import argparse

from . import check as check_mod
from . import pdf, tts, video
from .lesson import Lesson, all_slugs


def _voice(lesson, args):
    wav, timings, used = tts.synthesize(lesson, args.voice)
    print(f"  voice: {used}, {timings[-1]['end']:.1f}s  ({wav.relative_to(lesson.root)})")
    return wav


def _video(lesson, args):
    wav = _voice(lesson, args)
    print(f"  rendering animation at {args.quality} quality...")
    final = video.mux(lesson, video.render(lesson, args.quality), wav)
    print(f"  video: {final.relative_to(lesson.root)}")


def _pdf(lesson, args):
    for path in pdf.build(lesson):
        print(f"  pdf:   {path.relative_to(lesson.root)}")


def main():
    parser = argparse.ArgumentParser(prog="polya", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    def lesson_command(name, help_text):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("lesson", help="folder name under lessons/, e.g. big-o")
        return p

    for name, help_text in [("build", "voice + video + PDFs"), ("voice", "narration audio only"),
                            ("video", "voice + animation")]:
        p = lesson_command(name, help_text)
        p.add_argument("--voice", choices=["obama", "say"], default="obama",
                       help="obama = Hugging Face space (few requests per day); say = macOS voice")
        p.add_argument("--quality", choices=list(video.QUALITY), default="high")
    lesson_command("pdf", "problem set + answer key")
    p = lesson_command("check", "score a finished workbook and find weak spots")
    p.add_argument("--missed", type=int, nargs="*", default=[], help="problems you got wrong")
    p.add_argument("--unsure", type=int, nargs="*", default=[], help="problems you marked unsure")
    p.add_argument("--stuck", type=int, nargs="*", default=[], help="problems you marked stuck")
    sub.add_parser("list", help="show available lessons")

    args = parser.parse_args()
    if args.command == "list":
        for slug in all_slugs():
            print(f"{slug:24} {Lesson(slug).title}")
        return

    lesson = Lesson(args.lesson)
    if args.command == "check":
        check_mod.check(lesson, args.missed, args.unsure, args.stuck)
        return
    print(f"{lesson.title}")
    if args.command == "voice":
        _voice(lesson, args)
    elif args.command == "video":
        _video(lesson, args)
    elif args.command == "pdf":
        _pdf(lesson, args)
    elif args.command == "build":
        _video(lesson, args)   # video first so the answer key can cite video timestamps
        _pdf(lesson, args)


if __name__ == "__main__":
    main()
