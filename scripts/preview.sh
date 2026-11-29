# Preview hook for .github/scripts/render-previews.sh. Claude Code needs an account and
# answers differently each time, so this does not record a session. It draws one fixed
# conversation with the color tokens of the theme file, and the status line is the real
# script run on sample data, so nothing of the machine that renders the images shows.
# Requires: python3, git.
# The renderer sources this file: it sets name, and provides work and root.
# shellcheck shell=bash disable=SC2034,SC2154
name="Claude Code"

# A repository with a branch, untracked files and stashes, under a fixed home, so the status line shows git state.
setup() {
  demo="$work/home/source/claude-code"
  mkdir -p "$demo"
  g() { git -C "$demo" -c user.name=kanagawa -c user.email=kanagawa@example.com "$@"; }
  g init -q -b main
  echo a >"$demo/a"
  g add a
  g commit -q -m init
  for i in 1 2; do echo "$i" >>"$demo/a"; g stash -q; done
  for i in 1 2 3 4 5; do echo "$i" >"$demo/new$i"; done
}

# capture VARIANT FILE: write the colored output of one variant to FILE.
capture() {
  KANAGAWA_VARIANT="$1" python3 -I - "$root" "$1" "$work" >"$2" <<'PY'
import json, os, subprocess, sys, time
root, variant, work = sys.argv[1:]
W = 104  # the width of the window, in columns
t = json.load(open(f"{root}/themes/kanagawa-{variant}.json"))["overrides"]
pal = json.load(open(f"{root}/statusline/colors.json"))[variant]
RST = "\033[0m"


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def fg(k):
    return "\033[38;2;%d;%d;%dm" % rgb(t[k])


def bg(k):
    return "\033[48;2;%d;%d;%dm" % rgb(t[k])


def line(*parts):
    print("".join(parts) + RST)


# The 16 terminal colors, from the palette through the terminal theme.
for base in (40, 100):
    print("".join(f"\033[{base + c}m   {RST}" for c in range(8)))
print()
line(fg("claude"), "* ", RST, fg("text"), "Welcome to ", fg("claude"), "Claude Code")
print()
line(bg("userMessageBackground"), fg("text"), " > rename `old_name` to `new_name` in the parser ".ljust(W))
print()
line(fg("claude"), "● ", RST, fg("text"), "I will update the two call sites and the test.")
print()
line(fg("success"), "● ", RST, fg("text"), "Update", fg("subtle"), "(src/parser.rs)")
line(fg("inactive"), "  └  Updated src/parser.rs with 1 addition and 1 removal")
line(bg("diffRemoved"), fg("text"), "  41 -    let old_name = scan(input);".ljust(W))
line(bg("diffAdded"), fg("text"), "  41 +    let new_name = scan(input);".ljust(W))
print()
line(fg("error"), "● ", RST, fg("text"), "Bash", fg("subtle"), "(cargo test)")
line(fg("error"), "  └  error[E0425]: cannot find value `old_name` in this scope")
line(fg("warning"), "  └  warning: unused variable: `scan`")
print()
def boxed(*segs):
    pad = W - 4 - sum(len(text) for _, text in segs)
    line(fg("permission"), "│ ", *(fg(k) + text for k, text in segs), " " * pad, fg("permission"), " │")


line(fg("permission"), "╭" + "─" * (W - 2) + "╮")
boxed(("text", "Allow Claude to run `cargo test`?"))
boxed(("suggestion", "❯ 1. Yes   "), ("text", "2. Yes, and don't ask again   "), ("inactive", "3. No"))
line(fg("permission"), "╰" + "─" * (W - 2) + "╯")
line(fg("promptBorder"), "─" * W)
line(fg("text"), "> ", fg("inactive"), "Try \"fix the failing test\"")
line(fg("promptBorder"), "─" * W)
line(fg("autoAccept"), "  » accept edits on", fg("inactive"), " (shift+tab to cycle)")
# The real status line, on fixed sample data.
sample = {
    "model": {"display_name": "Sonnet 5.5"},
    "effort": {"level": "medium"},
    "context_window": {"used_percentage": 25, "context_window_size": 1000000},
    "cost": {"total_cost_usd": 9.37, "total_duration_ms": 242 * 60000},
    "rate_limits": {"five_hour": {"used_percentage": 67, "resets_at": time.time() + 107 * 60 + 30}, "seven_day": {"used_percentage": 15}},
    "workspace": {"current_dir": f"{work}/home/source/claude-code"},
}
out = subprocess.run([sys.executable, f"{root}/statusline/statusline.py"], input=json.dumps(sample), capture_output=True, text=True,
                     env={"KANAGAWA_VARIANT": variant, "PATH": os.environ["PATH"], "HOME": f"{work}/home", "COLUMNS": str(W)}).stdout
print(out.rstrip("\n"))
PY
}
