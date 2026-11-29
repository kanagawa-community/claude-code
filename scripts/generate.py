#!/usr/bin/env python3
"""Write themes/kanagawa-<variant>.json and statusline/colors.json from the shared palette.

Usage: scripts/generate.py [path/to/palette.json]   (default: ../.github/palette.json)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VARIANTS = {"wave": "dark", "dragon": "dark", "lotus": "light"}  # variant -> Claude Code base preset

# Claude Code color token -> palette role. A token that is not listed falls through to the base preset.
TOKENS = {
    # text and accents
    "claude": "syn.constant",
    "text": "ui.fg",
    "inverseText": "ui.bg",
    "inactive": "syn.comment",
    "subtle": "ui.nontext",
    "suggestion": "syn.special1",
    "permission": "syn.fun",
    "remember": "syn.keyword",
    # status
    "success": "diag.ok",
    "error": "diag.error",
    "warning": "diag.warning",
    "merged": "syn.keyword",
    # prompt box and modes
    "promptBorder": "ui.nontext",
    "planMode": "diag.hint",
    "autoAccept": "syn.keyword",
    "bashBorder": "syn.number",
    "ide": "syn.fun",
    "fastMode": "syn.constant",
    "effortUltra": "syn.special3",
    # diff
    "diffAdded": "diff.add",
    "diffRemoved": "diff.delete",
    "diffAddedDimmed": "diff.add",
    "diffRemovedDimmed": "diff.delete",
    "diffAddedWord": "vcs.added",
    "diffRemovedWord": "vcs.removed",
    # fullscreen backgrounds
    "userMessageBackground": "ui.bg_p1",
    "userMessageBackgroundHover": "ui.bg_p2",
    "bashMessageBackgroundColor": "ui.bg_m1",
    "memoryBackgroundColor": "ui.bg_dim",
    "selectionBg": "ui.bg_visual",
    "composerSidebarBackground": "ui.bg_m2",
    # usage meter and labels
    "rate_limit_fill": "syn.fun",
    "rate_limit_empty": "ui.bg_p2",
    "briefLabelYou": "syn.fun",
    "briefLabelClaude": "syn.constant",
    # shimmer: a lighter neighbour of the color it animates
    "claudeShimmer": "syn.identifier",
    "warningShimmer": "syn.identifier",
    "permissionShimmer": "syn.special1",
    "promptBorderShimmer": "ui.special",
    "inactiveShimmer": "ui.fg_dim",
    "fastModeShimmer": "syn.identifier",
    # subagents
    "red_FOR_SUBAGENTS_ONLY": "term.red",
    "blue_FOR_SUBAGENTS_ONLY": "term.blue",
    "green_FOR_SUBAGENTS_ONLY": "term.green",
    "yellow_FOR_SUBAGENTS_ONLY": "term.yellow",
    "purple_FOR_SUBAGENTS_ONLY": "syn.keyword",
    "orange_FOR_SUBAGENTS_ONLY": "syn.constant",
    "pink_FOR_SUBAGENTS_ONLY": "syn.number",
    "cyan_FOR_SUBAGENTS_ONLY": "term.cyan",
    # ultrathink rainbow
    **{
        f"rainbow_{name}{suffix}": role if not suffix else "ui.fg_dim"
        for name, role in {
            "red": "term.bright_red",
            "orange": "syn.constant",
            "yellow": "syn.identifier",
            "green": "term.bright_green",
            "blue": "term.bright_blue",
            "indigo": "syn.keyword",
            "violet": "term.bright_magenta",
        }.items()
        for suffix in ("", "_shimmer")
    },
}

# Status line color name -> palette role.
STATUSLINE = {
    "blue": "syn.fun",
    "special": "ui.special",
    "dim": "syn.comment",
    "cyan": "term.cyan",
    "changed": "vcs.changed",
    "bright_cyan": "term.bright_cyan",
    "ok": "diag.ok",
    "warn": "diag.warning",
    "err": "diag.error",
    "accent": "syn.constant",
    "yellow": "syn.identifier",
    "sky": "term.bright_blue",
    "fg": "ui.fg",
}


def roles(variant):
    """Map each role to its hex color."""
    return {role: c["hex"] for c in variant["colors"].values() for role in c["usage"]}


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(path.relative_to(ROOT))


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / ".github" / "palette.json"
    variants = json.loads(path.read_text())["variants"]
    (ROOT / "themes").mkdir(exist_ok=True)
    colors = {}
    for v, base in VARIANTS.items():
        r = roles(variants[v])
        write(ROOT / "themes" / f"kanagawa-{v}.json", {
            "name": f"Kanagawa {v.title()}",
            "base": base,
            "overrides": {t: r[role] for t, role in TOKENS.items()},
        })
        colors[v] = {n: r[role] for n, role in STATUSLINE.items()}
    write(ROOT / "statusline" / "colors.json", colors)


if __name__ == "__main__":
    main()
