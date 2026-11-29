<img align="left" src="https://raw.githubusercontent.com/kanagawa-community/.github/main/assets/branding/logo.png" alt="Kanagawa logo" width="200">

<h3>Kanagawa for <a href="https://code.claude.com">Claude Code</a></h3>
<p>A community-maintained theme inspired by Hokusai's <em>The Great Wave off Kanagawa</em>.</p>
<p>Using the <a href="https://github.com/rebelot/kanagawa.nvim">Kanagawa palette</a> by <a href="https://github.com/rebelot">Tommaso Laurenzi (rebelot)</a>.</p>

<p>
  <a href="https://github.com/kanagawa-community/claude-code/stargazers">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/github/stars/kanagawa-community/claude-code?style=for-the-badge&amp;labelColor=1F1F28&amp;color=E6C384">
      <source media="(prefers-color-scheme: light)" srcset="https://img.shields.io/github/stars/kanagawa-community/claude-code?style=for-the-badge&amp;labelColor=F2ECBC&amp;color=77713F">
      <img src="https://img.shields.io/github/stars/kanagawa-community/claude-code?style=for-the-badge&amp;labelColor=1F1F28&amp;color=E6C384" alt="GitHub stars">
    </picture>
  </a>
  <a href="https://github.com/kanagawa-community/claude-code/releases/latest">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/github/v/release/kanagawa-community/claude-code?style=for-the-badge&amp;label=release&amp;labelColor=1F1F28&amp;color=7E9CD8">
      <source media="(prefers-color-scheme: light)" srcset="https://img.shields.io/github/v/release/kanagawa-community/claude-code?style=for-the-badge&amp;label=release&amp;labelColor=F2ECBC&amp;color=4D699B">
      <img src="https://img.shields.io/github/v/release/kanagawa-community/claude-code?style=for-the-badge&amp;label=release&amp;labelColor=1F1F28&amp;color=7E9CD8" alt="Latest release">
    </picture>
  </a>
  <a href="https://github.com/kanagawa-community/claude-code/issues">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/github/issues/kanagawa-community/claude-code?style=for-the-badge&amp;labelColor=1F1F28&amp;color=C34043">
      <source media="(prefers-color-scheme: light)" srcset="https://img.shields.io/github/issues/kanagawa-community/claude-code?style=for-the-badge&amp;labelColor=F2ECBC&amp;color=C84053">
      <img src="https://img.shields.io/github/issues/kanagawa-community/claude-code?style=for-the-badge&amp;labelColor=1F1F28&amp;color=C34043" alt="Open issues">
    </picture>
  </a>
</p>

<br clear="both">
<br>

## Previews

Claude Code needs an account and answers differently each time, so these images are not a recorded session. `scripts/preview.sh` draws one fixed conversation with the color tokens of each theme file, and runs the real status line on sample data.

![Windows showing Claude Code with Kanagawa Lotus, Dragon, and Wave](assets/showcase.png)

<details>
<summary>🌊 Wave</summary>
<img src="assets/screenshots/wave.png" alt="Screenshot of Claude Code using Kanagawa Wave">
</details>

<details>
<summary>🐉 Dragon</summary>
<img src="assets/screenshots/dragon.png" alt="Screenshot of Claude Code using Kanagawa Dragon">
</details>

<details>
<summary>🪷 Lotus</summary>
<img src="assets/screenshots/lotus.png" alt="Screenshot of Claude Code using Kanagawa Lotus">
</details>

## Requirements

- Claude Code with custom themes: `/theme` lists **New custom theme…** at the end.
- A terminal with truecolor.
- The status line, which is optional, needs Python 3.8 or later, `git`, and a
  [Nerd Font](https://www.nerdfonts.com/) for its icons.

## Installation

Clone the repository and run `./install.sh`. It copies the three themes to
`~/.claude/themes`, or to `$CLAUDE_CONFIG_DIR/themes` when that is set. Name the
variants you want instead, for example `./install.sh dragon lotus`. Run it again
after `git pull` to update. `./uninstall.sh` takes the same names and removes them.

Claude Code reloads that folder while it runs. If `~/.claude/themes` did not exist
when it started, restart it once.

## Usage

Run `/theme` in Claude Code and pick **Kanagawa Wave**, **Kanagawa Dragon**, or
**Kanagawa Lotus**. Wave and Dragon build on the `dark` preset, and Lotus builds on
the `light` preset. A token the theme does not set keeps the preset's color.

### Status line

The status line is optional. `./install.sh statusline` copies it to
`~/.claude/statusline` and prints the setting to add to
`~/.claude/settings.json`:

```json
{
  "statusLine": {
    "type": "command",
    "command": "KANAGAWA_VARIANT=wave python3 ~/.claude/statusline/statusline.py"
  }
}
```

`KANAGAWA_VARIANT` is `wave` (default), `dragon`, or `lotus`. Use the same variant
as your theme. The row shows:

- left: model, context fill, folder (a worktree shows its repository's path and a tree icon), and git state;
- right: five-hour usage with its reset countdown, seven-day usage, cost, and session time.

## Palette

Every color comes from the shared
[palette](https://github.com/kanagawa-community/.github/blob/main/docs/PALETTE.md),
picked by role, so each variant uses its own value for the same role.
`scripts/generate.py` holds the table that maps each Claude Code color token to a
role. The main choices:

| Claude Code token                    | Palette role                            |
| ------------------------------------ | --------------------------------------- |
| `text`, `inverseText`                | `ui.fg`, `ui.bg`                        |
| `claude`                             | `syn.constant`                          |
| `permission`, `ide`                  | `syn.fun`                               |
| `suggestion`                         | `syn.special1`                          |
| `success`, `error`, `warning`        | `diag.ok`, `diag.error`, `diag.warning` |
| `diffAdded`, `diffRemoved`           | `diff.add`, `diff.delete`               |
| `inactive`, `subtle`, `promptBorder` | `syn.comment`, `ui.nontext`             |
| fullscreen message backgrounds       | `ui.bg_p1`, `ui.bg_p2`, `ui.bg_m1`      |

A shimmer token takes a lighter neighbour of the color it animates. The subagent
and rainbow tokens use the terminal and syntax roles.

## Accessibility

Nobody has measured the contrast of the pairs this port ships yet. The theme does
not change a palette color to improve contrast. To change a color, open an issue in
the [.github repository](https://github.com/kanagawa-community/.github/issues).

## Credits

The colors come from [kanagawa.nvim](https://github.com/rebelot/kanagawa.nvim) by
Tommaso Laurenzi. The status line comes from a personal script of the maintainer.

## Issues and contributions

Report bugs and request changes in this port's
[issue tracker](https://github.com/kanagawa-community/claude-code/issues). Contributions are welcome.

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).
