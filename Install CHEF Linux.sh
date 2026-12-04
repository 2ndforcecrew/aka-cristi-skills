#!/bin/bash
# Launch the reviewed Linux installer in an interactive terminal.
set -u
folder="$(cd -- "$(/usr/bin/dirname -- "${BASH_SOURCE[0]}")" && pwd -P)" || exit 1
if [ "$#" -gt 0 ]; then
  exec /bin/bash "$folder/install-chef.sh" "$@"
fi
if [ -t 0 ]; then
  status=0
  /bin/bash "$folder/install-chef.sh" || status=$?
  printf '\nPress Return to close. '
  IFS= read -r unused || :
  exit "$status"
fi
if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
  if terminal="$(type -P gnome-terminal)"; then
    exec "$terminal" -- /bin/bash "$folder/Install CHEF Linux.sh"
  fi
  if terminal="$(type -P xfce4-terminal)"; then
    exec "$terminal" -x /bin/bash "$folder/Install CHEF Linux.sh"
  fi
  for name in konsole x-terminal-emulator xterm; do
    if terminal="$(type -P "$name")"; then
      exec "$terminal" -e /bin/bash "$folder/Install CHEF Linux.sh"
    fi
  done
fi
echo 'Open a terminal in the reviewed CHEF folder and run ./install-chef.sh.' >&2
exit 1
