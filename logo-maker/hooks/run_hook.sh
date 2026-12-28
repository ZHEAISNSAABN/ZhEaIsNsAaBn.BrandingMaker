#!/bin/sh
# Start the enforcement hook with whichever Python 3 really runs.
# Windows ships a python3 stub that exists but only opens the store,
# so each candidate is executed, not just looked up.
# Without Python run.py cannot start a run either. If run state still
# exists here (made elsewhere), block; otherwise stay out of the way.
hook="$(dirname "$0")/enforcement_hook.py"
needs='import sys; sys.exit(sys.version_info < (3, 10))'
if python3 -c "$needs" >/dev/null 2>&1; then
  exec python3 "$hook"
fi
if python -c "$needs" >/dev/null 2>&1; then
  exec python "$hook"
fi
if [ -f .branding-run/state.json ] || [ -f .logo-run/active.json ]; then
  echo "Branding Maker: no Python 3.10+ found, the gate validator cannot run (blocked)" >&2
  exit 2
fi
exit 0
