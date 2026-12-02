#!/usr/bin/env bash
set -Eeuo pipefail
# Run on the Linux Docker host. Pass --container NAME for custom installations.
command -v python3 >/dev/null || { echo 'Python 3 is required on the Docker host.' >&2; exit 1; }
command -v docker >/dev/null || { echo 'Docker is required.' >&2; exit 1; }
command -v curl >/dev/null || { echo 'curl is required.' >&2; exit 1; }
umask 077
update_tmp="$(mktemp -d)"
trap 'rm -rf -- "$update_tmp"' EXIT
curl --fail --show-error --silent --location --proto '=https' --proto-redir '=https' \
  'https://raw.githubusercontent.com/G0d0v/remnawave-shopbot/v2.1.0/src/shop_bot/updater/update.py' \
  --output "$update_tmp/update.py"
python3 "$update_tmp/update.py" "$@"
