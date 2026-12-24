#!/usr/bin/env zsh
# Python 3.11+ and Codex CLI must be on PATH.
set -eu
athena_root=$(cd -P "$(dirname "$0")" && pwd -P)
if [ -n "${ATHENA_CODEX_HOME:-}" ]; then
    exec python "$athena_root/scripts/install_plugin.py" --codex-home "$ATHENA_CODEX_HOME"
fi
exec python "$athena_root/scripts/install_plugin.py"
