"""Test that each starter fails as intended and each known fix passes."""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FIXES = {
    "release": ("test_home.py", '"Version 2"', '"Version 3"', "Version 2"),
    "health": ("probe-path.txt", "/healthz", "/health", "returned 404"),
    "port": ("publish.txt", "8080:8000", "8080:5000", "Mapping targets 8000"),
}


def run_lab(work, command, case):
    return subprocess.run(
        [sys.executable, str(ROOT / "lab.py"), command, case],
        cwd=work, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )


def require(result, code, expected=""):
    if result.returncode != code or expected not in result.stdout:
        raise SystemExit(f"Expected exit {code} and {expected!r}; got {result.returncode}:\n{result.stdout}")


with tempfile.TemporaryDirectory(prefix="ci-lab-") as tmp:
    work = Path(tmp)
    for case, (name, before, after, failure) in FIXES.items():
        require(run_lab(work, "start", case), 0)
        broken = run_lab(work, "verify", case)
        require(broken, 1, failure)
        path = work / "practice" / case / name
        starter = path.read_text()
        if starter.count(before) != 1:
            raise SystemExit(f"{case}: expected exactly one known starter value")
        path.write_text(starter.replace(before, after, 1))
        require(run_lab(work, "verify", case), 0, "passed")

        if case == "release":
            app = path.with_name("app.py")
            app.write_text(app.read_text().replace('"Version 3"', '"Version 2"', 1))
            path.write_text(starter)
            require(run_lab(work, "verify", case), 1, "Version 3")
        print(f"{case}: expected failure → known fix passes")
