#!/bin/sh
# Runs a script of a suite inside the Playwright image.
# usage: ./run.sh <suite> <script.mjs>      e.g. RUN=r1 ./run.sh ket-toan run.mjs
# The container uses the host network (frontend on localhost:3000) and the host's docker
# (docker CLI + socket mounted) to reach psql in the DB container and the fake ChatGPT.
set -e
TOOL=$(cd "$(dirname "$0")" && pwd)
SUITE=$1
shift
DOCKER_CLI=${DOCKER_CLI:-/mnt/wsl/docker-desktop/cli-tools/usr/bin/docker}
[ -x "$DOCKER_CLI" ] || DOCKER_CLI=$(command -v docker)
SOCKET_GROUP=$(stat -c %g /var/run/docker.sock)
# Test logins come from account.md at the workspace root ("user / password" per line),
# so no password is kept in this folder.
ACCOUNT_FILE=${AT_ACCOUNT_FILE:-"$TOOL/../../../account.md"}
[ -f "$ACCOUNT_FILE" ] || { echo "Không thấy $ACCOUNT_FILE (đặt AT_ACCOUNT_FILE)" >&2; exit 1; }
AT_ACCOUNTS=$(sed -nE 's#^([A-Za-z0-9_]+) / (.+)$#\1:\2#p' "$ACCOUNT_FILE" | paste -sd, -)
export AT_ACCOUNTS
exec docker run --rm --network host \
  --user "$(id -u):$(id -g)" --group-add "$SOCKET_GROUP" -e HOME=/tmp \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v "$DOCKER_CLI":/usr/bin/docker:ro \
  -v "$TOOL":"$TOOL" -w "$TOOL/suites/$SUITE" \
  -e RUN -e AT_ACCOUNTS -e AT_SUITE="$SUITE" -e AT_OUT -e AT_BASE_URL -e AT_DB_URL -e AT_DB_CONTAINER -e AT_BACKEND_CONTAINER \
  mcr.microsoft.com/playwright:v1.66.0-noble node "$@"
