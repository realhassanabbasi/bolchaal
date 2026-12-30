"""bolchaal CLI: score / fix / check Roman Urdu-Hinglish text."""
import argparse
import json
import sys

from . import __version__
from .check import DEFAULT_MAX, check
from .fix import fix
from .score import MODES, score, verdict


def _read_text(args):
    if args.text:
        return " ".join(args.text)
    if not sys.stdin.isatty():
        return sys.stdin.read().strip()
    return ""


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="bolchaal",
        description="AI ki Roman Urdu ko insaan jaisa banao — AI-tell score + rule-based fix.",
    )
    parser.add_argument("--version", action="version",
                        version="bolchaal " + __version__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("score", "AI-tell score (0-100) with named tells"),
        ("fix", "Rule-based natural rewrite of stiff phrases"),
        ("check", "Publish gate: exit 1 if the score is above --max"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("text", nargs="*", help="text (or pipe via stdin)")
        p.add_argument("--mode", choices=MODES, default="whatsapp")
        p.add_argument("--json", action="store_true", help="JSON output")
        if name == "check":
            p.add_argument("--max", type=int, default=DEFAULT_MAX, dest="maximum",
                           help="highest passing score (default %(default)s)")
    args = parser.parse_args(argv)

    text = _read_text(args)
    if not text:
        parser.error("text do ya stdin se pipe karo")

    if args.command == "check":
        try:
            result = check(text, mode=args.mode, maximum=args.maximum)
        except ValueError as exc:
            parser.error(str(exc))
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print("%s — AI-tell: %d/100, bar %d (mode: %s) — %s" % (
                "PASS" if result["passed"] else "FAIL",
                result["score"], result["maximum"], args.mode,
                result["verdict"]))
            for f in result["findings"]:
                print("  +%d %s" % (f["points"], f["tell"]))
            if not result["passed"]:
                print("  post karne se pehle `bolchaal fix` chala lo")
        return 0 if result["passed"] else 1
    if args.command == "score":
        result = score(text, mode=args.mode)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print("AI-tell: %d/100 — %s (mode: %s)" % (result["score"], verdict(result["score"]), args.mode))
            for f in result["findings"]:
                evidence = ", ".join(str(e) for e in f["evidence"])
                print("  +%d %s%s" % (f["points"], f["tell"], (" [%s]" % evidence) if evidence else ""))
                print("      fix: %s" % f["fix"])
            if not result["findings"]:
                print("  koi tell nahi mila — natural lag raha hai")
    else:
        result = fix(text, mode=args.mode)
        before = score(text, mode=args.mode)["score"]
        after = score(result["text"], mode=args.mode)["score"]
        if args.json:
            print(json.dumps({"before_score": before, "after_score": after, **result},
                             ensure_ascii=False, indent=2))
        else:
            print(result["text"])
            print()
            print("AI-tell: %d -> %d (mode: %s)" % (before, after, args.mode))
            if result["changes"]:
                print("Changes: " + "; ".join(result["changes"]))
            for s in result["suggestions"]:
                print("Suggestion: " + s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
