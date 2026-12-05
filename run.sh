#!/usr/bin/env sh
set -e

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

find_python() {
    for candidate in python python3 /c/Users/mbila/AppData/Local/Programs/Python/Python313/python.exe; do
        if [ -x "$candidate" ]; then
            printf '%s\n' "$candidate"
            return 0
        fi
        cmd_path="$(command -v "$candidate" 2>/dev/null || true)"
        if [ -n "$cmd_path" ]; then
            case "$cmd_path" in
                *WindowsApps*) ;;
                *)
                    printf '%s\n' "$cmd_path"
                    return 0
                    ;;
            esac
        fi
    done
    return 1
}

PY="$(find_python)" || {
    echo "Python not found" >&2
    exit 1
}

exec "$PY" "$SCRIPT_DIR/cli.py" "$@"