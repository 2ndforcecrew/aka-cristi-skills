#!/usr/bin/env bash
# Run only from a reviewed, complete local release.
set -eu
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
root="$(pwd -P)"
if [ ! -f "$root/tools/installer_launcher.py" ] || [ ! -f "$root/tools/smart_install.py" ]; then
  echo "Extract the complete, reviewed CHEF package before opening the launcher." >&2
  exit 1
fi
system="$(uname -s)"
case "$system" in
  Darwin) brew_paths=(/opt/homebrew/bin /usr/local/bin) ;;
  Linux) brew_paths=(/home/linuxbrew/.linuxbrew/bin) ;;
  *) echo "CHEF supports macOS and Linux with this launcher; use Install-CHEF.cmd on Windows." >&2; exit 1 ;;
esac
case "${1:-}" in
  --preview) mode=preview; shift ;;
  --apply) mode=apply; shift ;;
  "") mode=ask ;;
  *) echo "Usage: bash install-chef.sh [--preview|--apply]" >&2; exit 2 ;;
esac
if [ "$#" -ne 0 ]; then exit 2; fi
if [ "$mode" = ask ]; then
  printf 'Install CHEF and required dependencies from this reviewed folder? [y/N] ' >&2
  IFS= read -r answer || answer=
  case "$answer" in y|Y|yes|YES) mode=apply ;; *) mode=preview ;; esac
fi
for brew_path in "${brew_paths[@]}"; do
  if [ -x "$brew_path/brew" ]; then
    PATH="$PATH:$brew_path"
  fi
done
export PATH
find_python() {
  for candidate in python3.13 python3 python3.12 python3.11 python; do
    executable="$(type -P "$candidate")" || continue
    ready="$("$executable" -I -B -c 'import ssl,sys; print("CHEF_PYTHON_READY") if sys.version_info >= (3,11) else sys.exit(1)' 2>/dev/null)" || continue
    if [ "$ready" = CHEF_PYTHON_READY ]; then
      py="$executable"; return 0
    fi
  done
  return 1
}
if ! find_python; then
  if [ "$mode" != apply ]; then echo "Python 3.11+ with TLS support required; preview made no package changes." >&2; exit 1; fi
  if manager="$(type -P brew)"; then bootstrap=("$manager" install python@3.13)
  elif [ "$system" = Linux ] && [ "$(id -u)" = 0 ] && manager="$(type -P apt-get)"; then bootstrap=("$manager" install -y python3 python3-venv)
  else echo "Install Python 3.11+ from an approved provider; no automatic privilege escalation." >&2; exit 1
  fi
  echo "[CHEF] installing Python" >&2
  if ! "${bootstrap[@]}" >/dev/null 2>&1; then
    echo "Python installation failed. Check your approved package manager or install Python 3.11+ with TLS support manually." >&2
    exit 1
  fi
  hash -r
  find_python || { echo "Python bootstrap verification failed; install a working Python 3.11+ with TLS support." >&2; exit 1; }
fi
versions="$HOME/.aka-chef-installers"
if [ "$mode" = apply ]; then
  exec "$py" -I -B -c 'import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module("tools.installer_launcher",run_name="__main__")' "$root" --versions-root "$versions" -- --apply --install-dependencies --profile core
else
  exec "$py" -I -B -c 'import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module("tools.smart_install",run_name="__main__")' "$root" --profile core
fi
