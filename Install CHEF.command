#!/bin/bash
# Finder opens this reviewed release launcher in Terminal.
status=0
/bin/bash "$(/usr/bin/dirname -- "${BASH_SOURCE[0]}")/install-chef.sh" "$@" || status=$?
if [ "$#" -eq 0 ] && [ -t 0 ]; then
  printf '\nPress Return to close. '
  IFS= read -r unused || :
fi
exit "$status"
