from pathlib import Path

from app import app


def test_readiness_probe():
    path = Path("probe-path.txt").read_text().strip()
    response = app.test_client().get(path)
    assert response.status_code == 200, f"GET {path} returned {response.status_code}"
    assert response.json == {"status": "healthy"}
