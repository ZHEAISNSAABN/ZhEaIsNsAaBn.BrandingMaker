#!/bin/sh
# Wakes only inside a Logo Studio job; every other project pays one
# folder walk and never starts Python.
folder="$(pwd)"
while [ ! -f "$folder/.logo-studio/record.json" ]; do
  parent="$(dirname "$folder")"
  [ "$parent" = "$folder" ] && exit 0
  folder="$parent"
done
hook="$(dirname "$0")/studio_hook.py"
needs='import sys; sys.exit(sys.version_info < (3, 10))'
if python3 -c "$needs" >/dev/null 2>&1; then
  exec python3 "$hook" "$folder"
fi
if python -c "$needs" >/dev/null 2>&1; then
  exec python "$hook" "$folder"
fi
echo "Logo Studio: no Python 3 found, taps are not witnessed" >&2
exit 0
