#!/usr/bin/env bash
# Verify the broken and fixed mappings on a real Docker daemon.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
work="$(mktemp -d)"
image="ci-failure-lab-port:smoke-$$"
container="ci-failure-lab-port-$$"
cleanup() {
  docker rm -f "$container" >/dev/null 2>&1 || true
  docker image rm "$image" >/dev/null 2>&1 || true
  rm -rf -- "$work"
}
trap cleanup EXIT
docker info >/dev/null
cd "$work"
python "$root/lab.py" start port
cd practice/port
docker build -t "$image" .
broken="$(cat publish.txt)"
docker run -d --name "$container" -p "127.0.0.1:${broken}" "$image" >/dev/null

# Prove the app is already healthy inside the container before checking the
# host. Otherwise a startup delay could look like a broken port mapping.
ready=0
for attempt in {1..20}; do
  if docker exec "$container" python -c 'import urllib.request; assert urllib.request.urlopen("http://127.0.0.1:5000/health", timeout=1).status == 200' >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
if [[ "$ready" != 1 ]]; then docker logs "$container"; exit 1; fi

url=http://127.0.0.1:8080/health
if curl -fsS --max-time 2 "$url" >/dev/null 2>&1; then
  echo "Unexpected success through the broken mapping"; exit 1
fi
echo "Broken mapping: app is healthy inside Docker, but the host cannot reach it."
docker rm -f "$container" >/dev/null
printf '8080:5000\n' > publish.txt
docker run -d --name "$container" -p "127.0.0.1:$(cat publish.txt)" "$image" >/dev/null
for attempt in {1..20}; do
  if status="$(curl -s --max-time 2 -o response.json -w '%{http_code}' "$url")" && [[ "$status" == 200 ]]; then
    python -c 'import json; assert json.load(open("response.json")) == {"status": "healthy"}'
    echo "Fixed mapping: host returned HTTP 200 with healthy JSON."
    exit 0
  fi
  sleep 1
done
docker logs "$container"
exit 1
