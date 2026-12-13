#!/bin/zsh -f
set -eu
exec python3 -I -B -S "${0:A:h}/run_once.py" "$@"
