#!/usr/bin/env python3
# Claude Code status line in Kanagawa colors.
# Reads session JSON on stdin; prints one row: left = path, git, model, context; right = usage, cost.
from datetime import datetime
import fcntl, json, time, os, re, struct, subprocess, sys, termios


def fg(hex_):
    return "\033[38;2;{};{};{}m".format(*(int(hex_[i:i + 2], 16) for i in (1, 3, 5)))


# Colors come from colors.json, written by scripts/generate.py from the shared palette.
# Pick the variant with $KANAGAWA_VARIANT (wave, dragon or lotus); wave is the default.
VARIANT = os.environ.get("KANAGAWA_VARIANT", "wave")
PALETTES = json.load(open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "colors.json")))
COLORS = PALETTES.get(VARIANT) or PALETTES["wave"]  # an unknown variant falls back to wave
BLUE, SPECIAL, DIM = fg(COLORS["blue"]), fg(COLORS["special"]), fg(COLORS["dim"])
CYAN, CHANGED, BRIGHT_CYAN = fg(COLORS["cyan"]), fg(COLORS["changed"]), fg(COLORS["bright_cyan"])
OK, WARN, ERR = fg(COLORS["ok"]), fg(COLORS["warn"]), fg(COLORS["err"])
ANTHROPIC, YELLOW, SKY = fg(COLORS["accent"]), fg(COLORS["yellow"]), fg(COLORS["sky"])
MARGIN = 4  # columns the status line row is narrower than the terminal
RST = "\033[0m"


def paint(color, text):
    return f"{color}{text}{RST}"


def level(pct):
    return ERR if pct >= 85 else WARN if pct >= 60 else OK


WORKTREE = re.compile(r"/\.claude/worktrees/[^/]+")


def path_text(path):
    # A worktree shows as its repo's path; the caller adds an icon for it.
    path = WORKTREE.sub("", path, count=1)
    home = os.path.expanduser("~")
    return "~" + path[len(home):] if path == home or path.startswith(home + os.sep) else path


def git(path, *args):
    return subprocess.run(["git", "-C", path, *args], capture_output=True, text=True, timeout=1).stdout


def counts(added, modified, deleted, untracked):
    parts = [(f"+{added}", added), (f"~{modified}", modified), (f"-{deleted}", deleted), (f"?{untracked}", untracked)]
    return " ".join(s for s, n in parts if n)


def git_segment(path):
    # Same shape as the theme's git template: HEAD, ahead/behind, working, | staged, stash.
    try:
        lines = git(path, "status", "--porcelain=v1", "--branch").splitlines()
    except Exception:
        return ""
    if not lines or not lines[0].startswith("## "):
        return ""
    head = lines[0][3:].split("...")[0].split(" ")[0]
    if head.startswith("HEAD"):
        head = git(path, "rev-parse", "--short", "HEAD").strip() or head
    ahead = int((re.search(r"ahead (\d+)", lines[0]) or [0, 0])[1])
    behind = int((re.search(r"behind (\d+)", lines[0]) or [0, 0])[1])

    work, stage = [0, 0, 0, 0], [0, 0, 0, 0]  # added, modified, deleted, untracked
    kind = {"A": 0, "M": 1, "R": 1, "C": 1, "T": 1, "D": 2}
    for l in lines[1:]:
        x, y = l[0], l[1]
        if l[:2] == "??":
            work[3] += 1
            continue
        if x in kind:
            stage[kind[x]] += 1
        if y in kind:
            work[kind[y]] += 1

    out = paint(SPECIAL, " " + head)
    if ahead or behind:
        out += " " + paint(BRIGHT_CYAN, ("↑%d" % ahead if ahead else "") + ("↓%d" % behind if behind else ""))
    w, s = counts(*work), counts(*stage)
    if w:
        out += " " + paint(CHANGED, w)
    if s:
        out += (" | " if w else " ") + paint(OK, s)
    try:
        stash = len(git(path, "stash", "list").splitlines())
    except Exception:
        stash = 0
    if stash:
        out += " " + paint(BLUE, f"*{stash}")
    return out


def width():
    # Claude Code runs this without a controlling tty, so ask its own terminal: walk up the parents and try their fds.
    def size(path):
        try:
            with open(path) as f:
                return struct.unpack("hh", fcntl.ioctl(f, termios.TIOCGWINSZ, b"\0" * 4))[1]
        except Exception:
            return 0
    pid = os.getpid()
    for _ in range(8):
        for fd in (0, 1, 2):
            if w := size(f"/proc/{pid}/fd/{fd}"):
                return w
        try:
            pid = int(re.search(r"^PPid:\s*(\d+)", open(f"/proc/{pid}/status").read(), re.M)[1])
        except Exception:
            break
    return size("/dev/tty") or int(os.environ.get("COLUMNS") or 0)  # $COLUMNS: for a renderer with no terminal


def epoch(value):
    # The reset time may arrive as epoch seconds or an ISO 8601 string.
    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    return float(value)


def countdown(reset):
    # Nothing is shown if the time is missing, unreadable or past.
    try:
        left = int(epoch(reset) - time.time())
    except Exception:
        return ""
    if left <= 0:
        return ""
    if left > 86400:
        return f"{left // 86400}d"
    h, m = divmod(left // 60, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m"


def human(n):
    return f"{n // 1_000_000}M" if n >= 1_000_000 and n % 1_000_000 == 0 else f"{n // 1000}k"


def visible(text):
    return len(re.sub(r"\033\[[0-9;]*m", "", text))


def main():
    try:
        d = json.load(sys.stdin)
    except Exception:
        d = {}

    cwd = (d.get("workspace") or {}).get("current_dir") or d.get("cwd") or os.getcwd()
    model = (d.get("model") or {}).get("display_name") or "model"
    effort = (d.get("effort") or {}).get("level") or ""
    used = (d.get("context_window") or {}).get("used_percentage")
    cost = (d.get("cost") or {}).get("total_cost_usd")
    dur_ms = (d.get("cost") or {}).get("total_duration_ms")
    rl = d.get("rate_limits") or {}
    five = (rl.get("five_hour") or {}).get("used_percentage")
    reset = countdown((rl.get("five_hour") or {}).get("resets_at"))
    week = (rl.get("seven_day") or {}).get("used_percentage")
    # Estimate: weekly use so far, spread over the week elapsed, runs out at this pace.
    hit = ""
    try:
        week_end = epoch((rl.get("seven_day") or {}).get("resets_at"))
        now, elapsed = time.time(), time.time() - (week_end - 7 * 86400)
        if week and elapsed > 0:
            hit = countdown(now + (100 - week) * elapsed / week)  # shown even past the reset: the pace still says when
    except Exception:
        pass

    size = (d.get("context_window") or {}).get("context_window_size")
    ico = lambda glyph, color: paint(color, glyph + " ")
    left = [ico("\uec82", ANTHROPIC) + paint(CYAN, model) + (" " + paint(DIM, effort) if effort else "")]
    if used is not None:
        left.append(ico("\uf2db", YELLOW) + paint(level(used), f"{used:.0f}%") + (paint(DIM, f" of {human(size)}") if size else ""))
    tree = ico("\uf1bb", OK) if WORKTREE.search(cwd) else ""  # worktree marker
    left.append(ico("\uf07b", BLUE) + tree + paint(BLUE, path_text(cwd)))
    g = git_segment(cwd)
    if g:
        left.append(g)

    right = []
    if five is not None:
        right.append(ico("\uf017", BRIGHT_CYAN) + paint(level(five), f"{five:.0f}%") + (paint(DIM, f" \u21bb {reset}") if reset else ""))
    if week is not None:
        right.append(ico("\uf073", SKY) + paint(level(week), f"{week:.0f}%") + (paint(DIM, f" ~{hit}") if hit else ""))
    if cost is not None:
        right.append(ico("\uf155", OK) + paint(DIM, f"{cost:.2f}"))
    if dur_ms:  # the theme's [exec time] slot, as session time
        right.append(ico("\uf252", CHANGED) + paint(DIM, f"{int(dur_ms // 60000)}m"))

    box = lambda item: paint(DIM, "[") + item + paint(DIM, "]")
    l, r = " ".join(map(box, left)), " ".join(map(box, right))
    pad = width() - MARGIN - visible(l) - visible(r)  # flush right
    # shortcut: the right side aligns only when a terminal reports a width; otherwise it follows the left, one space apart.
    print(l + (" " * pad if pad > 1 else " ") + r)


if __name__ == "__main__":
    main()
