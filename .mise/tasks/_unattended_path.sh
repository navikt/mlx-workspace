# Sourced by the unattended bench-* scripts: `. .mise/tasks/_unattended_path.sh python3 go || exit 1`.
# Sets PATH to absolute tool dirs, never a mise shim (shims fail outside an interactive shell).
# Each named tool is resolved with `mise which`; a missing one or a shim fails closed.
_up_base=/opt/homebrew/bin:/usr/sbin:/usr/bin:/bin:/sbin
_up_mise=$(PATH="$_up_base:$HOME/.local/bin" command -v mise) || { echo "unattended path: mise not found in $_up_base" >&2; return 1; }
_up_dirs=""
for _up_t in "$@"; do
  _up_p=$("$_up_mise" which "$_up_t" 2>/dev/null)
  case "$_up_p" in ""|*/mise/shims/*) echo "unattended path: no absolute mise $_up_t (mise which: '$_up_p')" >&2; return 1 ;; esac
  _up_dirs="$_up_dirs$(dirname "$_up_p"):"
done
# The inherited PATH is kept, minus every mise shims dir.
_up_rest=$(printf %s "${PATH:-}" | /usr/bin/tr : '\n' | /usr/bin/grep -v '/mise/shims/*$' | /usr/bin/paste -sd: -)
export PATH="$_up_dirs$_up_base${_up_rest:+:$_up_rest}"
unset _up_base _up_mise _up_dirs _up_t _up_p _up_rest
