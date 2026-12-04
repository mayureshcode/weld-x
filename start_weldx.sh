#!/usr/bin/env bash
# Public one-command entrypoint; delegates lifecycle to the native launcher.
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ "${1:-}" == --demo ]]; then
 shift
 if [[ $# -ne 0 ]]; then echo "Usage: ./start_weldx.sh --demo" >&2; exit 2; fi
 exec bash "$ROOT/start_studio.sh"
fi
exec bash "$ROOT/scripts/start_weldx.sh" "$@"
