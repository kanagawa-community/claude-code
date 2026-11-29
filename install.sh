#!/usr/bin/env bash
# Install the Kanagawa themes for Claude Code: every variant, or only the ones named.
# ./uninstall.sh takes the same arguments and removes them again.
#
# The status line is optional: it installs only when you name it.
#
# Usage: ./install.sh [all|wave|dragon|lotus|statusline ...]
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
claude="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
# Print "<file in this repository>\t<folder it goes in>" for one variant, or for the status line.
items() {
  if [[ "$1" == statusline ]]; then
    printf "statusline\t%s\n" "$claude"
  else
    printf "themes/kanagawa-%s.json\t%s\n" "$1" "$claude/themes"
  fi
}
after() {
  case " $selected " in *" statusline "*) ;; *) return ;; esac
  [[ "$uninstall" == true ]] && return
  echo
  echo "Set the status line in $claude/settings.json (pick the variant with KANAGAWA_VARIANT):"
  echo "  \"statusLine\": { \"type\": \"command\", \"command\": \"KANAGAWA_VARIANT=wave python3 $claude/statusline/statusline.py\" }"
}

uninstall=false
if [[ "${1:-}" == --uninstall ]]; then
  uninstall=true
  shift
fi
selected=""
add() { case " $selected " in *" $1 "*) ;; *) selected="$selected $1" ;; esac; }
for arg in "${@:-all}"; do
  case "$arg" in
    all) add wave; add dragon; add lotus ;;
    wave | dragon | lotus | statusline) add "$arg" ;;
    *) echo "usage: $0 [all|wave|dragon|lotus|statusline ...]" >&2; exit 2 ;;
  esac
done

for v in $selected; do
  # Remove first, so a reinstall drops files the repository no longer has.
  while IFS=$'\t' read -r src dir; do
    rm -rf "${dir:?}/$(basename "$src")"
    if [[ "$uninstall" == false ]]; then
      mkdir -p "$dir"
      cp -R "$src" "$dir/"
    fi
  done < <(items "$v")
  if [[ "$uninstall" == true ]]; then echo "Removed kanagawa $v"; else echo "Installed kanagawa $v"; fi
done
after
