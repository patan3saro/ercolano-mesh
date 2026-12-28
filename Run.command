#!/bin/sh
cd "$(dirname "$0")" || exit 1
if command -v python3.12 >/dev/null 2>&1; then
    python3.12 -B run.py "$@"
else
    python3 -B run.py "$@"
fi
status=$?
if [ -t 0 ] && [ "$(uname -s)" = Darwin ]; then
    printf '\nPress Return to close. '
    read -r answer
fi
exit "$status"
