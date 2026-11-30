#!/usr/bin/env bash
# Run only from a reviewed, complete local release.
set -eu
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$(pwd -P)"
case "${1:-}" in
  --preview) mode=preview; shift ;;
  --apply) mode=apply; shift ;;
  "") mode=ask ;;
  *) echo "Usage: bash install-chef.sh [--preview|--apply]" >&2; exit 2 ;;
esac
if [ "$#" -ne 0 ]; then exit 2; fi
if [ "$mode" = ask ]; then
  printf 'Install CHEF and required dependencies from this reviewed folder? [y/N] '
  read -r answer
  case "$answer" in y|Y|yes|YES) mode=apply ;; *) mode=preview ;; esac
fi
find_python() {
  for candidate in python3.13 python3.12 python3.11 python3 python /opt/homebrew/bin/python3.13 /usr/local/bin/python3.13; do
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -I -c 'import sys; sys.exit(sys.version_info < (3,11))' >/dev/null 2>&1; then
      py="$(command -v "$candidate")"; return 0
    fi
  done
  return 1
}
if ! find_python; then
  if [ "$mode" != apply ]; then echo "Python 3.11+ required; preview made no package changes." >&2; exit 1; fi
  if command -v brew >/dev/null 2>&1; then brew install python@3.13
  elif [ "$(uname -s)" = Linux ] && [ "$(id -u)" = 0 ] && command -v apt-get >/dev/null 2>&1; then apt-get install -y python3 python3-venv
  else echo "Install Python 3.11+ from an approved provider; no automatic privilege escalation." >&2; exit 1
  fi
  find_python || { echo "Python bootstrap verification failed." >&2; exit 1; }
fi
versions="$HOME/.aka-chef-installers"
if [ "$mode" = apply ]; then
  exec "$py" -I -B -c 'import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module("tools.installer_launcher",run_name="__main__")' "$root" --versions-root "$versions" -- --apply --install-dependencies --profile core
else
  exec "$py" -I -B -c 'import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module("tools.smart_install",run_name="__main__")' "$root" --profile core
fi
