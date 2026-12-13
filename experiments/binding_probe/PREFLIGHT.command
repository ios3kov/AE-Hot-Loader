#!/bin/zsh
# Read-only snapshot. No installation or launch.
set -eu
exec python3 -B "${0:A:h}/preflight.py"
