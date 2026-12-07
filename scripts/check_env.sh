#!/usr/bin/env bash

set -u

failed=0

check_command() {
  label="$1"
  command_name="$2"

  if ! command -v "$command_name" >/dev/null 2>&1; then
    printf 'MISSING: %s (%s was not found)\n' "$label" "$command_name"
    failed=1
    return 1
  fi

  return 0
}

if check_command "Git" git; then
  git --version
fi

if check_command "Visual Studio Code" code; then
  code --version | head -n 1
fi

python_command=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys' >/dev/null 2>&1; then
    python_command="$candidate"
    break
  fi
done

if [ -z "$python_command" ]; then
  printf 'MISSING: Python 3.11+ (python3 or python was not found)\n'
  failed=1
else
  python_version="$("$python_command" --version 2>&1)"
  printf '%s\n' "$python_version"
  if ! "$python_command" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)'; then
    printf 'TOO OLD: Python 3.11 or newer is required\n'
    failed=1
  fi
fi

if check_command "Node.js 20+" node; then
  node --version
  if ! node -e 'const major = Number(process.versions.node.split(".")[0]); process.exit(major >= 20 ? 0 : 1)'; then
    printf 'TOO OLD: Node.js 20 or newer is required\n'
    failed=1
  fi
fi

if [ "$failed" -ne 0 ]; then
  printf 'Environment check failed. Install or update the missing tools above.\n'
  exit 1
fi

printf 'Environment check passed.\n'
