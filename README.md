# CI Failure Lab

Practice debugging three common CI and deployment failures: a stale regression test, a readiness probe that returns 404, and an incorrect Docker port mapping. The starter files are intentionally broken. The CLI creates editable copies so the originals stay untouched.

## 60-second demo (Ubuntu / WSL)

From the project directory, with Python 3.10+:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python lab.py start release
python lab.py verify release
```

Expected first result: **1 failed, 1 passed**. The homepage serves `Version 3`, but the regression test still expects `Version 2`. Run `python lab.py hint release`, then update only the expectation in `practice/release/test_home.py`. Run `python lab.py verify release` again: **2 passed**. Changing the app back to Version 2 won't work: a separate check enforces the release requirement.

| Exercise | Symptom | What the verifier checks |
| --- | --- | --- |
| `release` | Regression test expects the old version | The editable test and a separate release contract both pass. |
| `health` | The readiness probe returns 404 | The configured path returns HTTP 200 with healthy JSON. |
| `port` | The host cannot reach the service | The mapping targets Flask's declared listening port and uses host port 8080. |

Use `python lab.py list` to see the release briefs. Each exercise supports `start`, `hint`, and `verify`; use `hint CASE --level 2` for a second clue. Run commands from the project root. Starting the same exercise twice won't overwrite your changes under `practice/`.

## Verify the lab itself

```bash
python scripts/verify_exercises.py
bash scripts/docker_smoke.sh
```

The first command checks the broken and corrected states of all three exercises in temporary directories. The second requires a running Docker daemon, `curl`, internet access to pull the base image and dependency, and a free local port 8080. It verifies that the app is healthy inside the container but unreachable from the host with the broken mapping, then confirms that the corrected mapping returns **HTTP 200** and `{"status":"healthy"}` from the host. It removes its temporary container and image. The GitHub Actions workflow runs both commands.

Inspired by the local feedback loop in [act](https://github.com/nektos/act).
