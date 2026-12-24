#!/usr/bin/env zsh
set -eu
demeter_root=$(cd -P "$(dirname "$0")" && pwd -P)
exec python "$demeter_root/scripts/setup.py" "$@"
