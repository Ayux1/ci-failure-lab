"""Local CI troubleshooting exercises."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
CASES = {
    "release": ("Ship Version 3 and make the existing regression test pass.",
                ["Read the assertion diff.", "Compare the test expectation with the release brief."]),
    "port": ("Expose the app on host port 8080 using the published Docker port mapping.",
             ["Docker uses HOST:CONTAINER order.", "Compare the second port with app.run in app.py."]),
    "health": ("Configure the readiness probe to fetch healthy JSON.",
               ["Read the HTTP status in the failed check.", "Compare probe-path.txt with the Flask routes."]),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    for command in ("start", "hint", "verify"):
        sub = commands.add_parser(command)
        sub.add_argument("case", choices=CASES)
        if command == "hint":
            sub.add_argument("--level", type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    if args.command == "list":
        for name, (brief, _) in CASES.items():
            print(f"{name}: {brief}")
        return 0
    brief, hints = CASES[args.case]
    work = Path.cwd() / "practice" / args.case
    if args.command == "hint":
        print(hints[args.level - 1])
        return 0
    if args.command == "start":
        if work.exists():
            parser.exit(2, f"Exercise already exists at {work}\n")
        shutil.copytree(ROOT / "starter", work)
        shutil.copytree(ROOT / "cases" / args.case, work, dirs_exist_ok=True)
        print(f"{brief}\nEdit files in {work}\nRun: python lab.py verify {args.case}")
        return 0
    if not work.is_dir():
        parser.exit(2, f"First run: python lab.py start {args.case}\n")
    tests = [str(ROOT / "checks" / f"{args.case}.py")]
    if args.case == "release":
        tests.append("test_home.py")
    env = dict(os.environ, PYTHONPATH=str(work), PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests],
                          cwd=work, env=env).returncode


if __name__ == "__main__":
    sys.exit(main())
