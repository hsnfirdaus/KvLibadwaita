# KvLibadwaita

Libadwaita style theme for Kvantum.

Forked from [GabePoel/KvLibadwaita](https://github.com/GabePoel/KvLibadwaita)
(upstream at `1f4e0be`), which is based on
[Colloid-kde](https://github.com/vinceliuice/Colloid-kde).

This fork targets the current **libadwaita 1.10** palette and adds installer
options for GNOME's accent color and the Qt focus rectangle.

## Installation

```bash
git clone https://github.com/sobatlinux/KvLibadwaita.git
cd KvLibadwaita
./install.sh
```

`install.sh` creates `~/.config/Kvantum` if it does not exist yet, so it works
on a fresh setup. Run it with `sudo` to install system-wide to
`/usr/share/Kvantum`.

### Options

| Command | Result |
| --- | --- |
| `./install.sh` | Adwaita blue, no generic focus rectangle |
| `./install.sh --accent` | Use the GNOME accent color from `gsettings` |
| `./install.sh --accent=orange` | Use a specific accent color |
| `./install.sh --focus=ring` | Solid accent focus ring |
| `./install.sh --focus=none` | Disable the generic focus rectangle (default) |
| `./install.sh --help` | Show all options |

Valid accents: `blue`, `teal`, `green`, `yellow`, `orange`, `red`, `pink`,
`purple`, `slate`.

Qt/Kvantum cannot distinguish mouse focus from keyboard focus, so
`--focus=none` is the closest match to GNOME's `:focus-visible` behavior.
`--focus=ring` keeps a keyboard focus indicator, but it also appears after
mouse clicks.

Alternatively, copy `src/KvLibadwaita` into `~/.config/Kvantum` manually. That
skips the installer's accent and focus options.

The dark variant is `KvLibadwaitaDark`; select it in Kvantum Manager or use
`-style kvantum-dark`.

## Changes from the original repo

Compared with upstream `1f4e0be`:

### Theme

- Completed the libadwaita 1.10 palette for both light and dark. Upstream had
  only a partial 1.7 pass on the light theme, and the dark variant still mixed
  older 1.5/1.6 colors with a few 1.7 surfaces.
  - Dark: window `#222226`, view/base `#1d1d20`, headerbar/sidebar `#2e2e32`,
    popover/dialog `#36363a`, text `#ffffff`.
  - Light: window `#fafafb`, text `#333338`, links `#0461be`.
  - Fixed stale accents (`#3c84f7`, `#4285f4`, `#4990e7`) and the KDE link
    colors (`#0057AE` / `#E040FB`).
  - Light selection/highlight text is now white on the accent instead of
    `#333333`.
- Updated widget radii: 9px buttons/entries/combos/tabs/tooltips, 15px
  popovers, 9px menu-item highlights, and 9px toolbar buttons.
- Fixed the dark slider handle, which was previously invisible
  (`#2c2c2c` on `#2c2c2c`); it is now `#d2d2d2`.
- Updated scrollbars, progress bars, menus, tooltips, checkboxes, radios, and
  item-view states with the 1.10-derived colors.
- Added proper toolbar button hover/pressed/toggled geometry (the old
  `tbutton` state produced a notched “I” highlight).
- Added a 32px menu-item highlight with a 9px radius using
  `frame.expansion` + custom `expand-menuitem-*` sprites.
- Fixed the menu container’s left/right padding (`spread_menuitems=false`) and
  reduced the gap between the menu bar and popup.
- Replaced the dashed gray focus rectangle with no rectangle by default, or a
  solid accent focus ring with `--focus=ring`.
- Rewrote the KDE `.colors` schemes with the 1.10 palette.

### Installer and tooling

- `install.sh` creates `~/.config/Kvantum` before copying, fixing the original
  `cp: target ...: No such file or directory` error.
- Works from any directory, and supports system-wide installation via `sudo`.
- Added `--accent[=NAME]`, `--accent=NAME`, and `--focus=none|ring`.
- `uninstall.sh` removes the theme and color files and handles the
  “not installed” case.
- Added `dev/palette.py` as the single source of truth for colors, accents,
  and focus modes.
- `dev/build.py` now resolves paths from its own location instead of
  `os.getcwd()`.

## Development

```bash
python3 dev/palette.py generate      # regenerate theme colors from the palette
python3 dev/palette.py list-accents  # show the accent table
python3 dev/palette.py accent --dest ~/.config/Kvantum --name orange
python3 dev/palette.py focus --dest ~/.config/Kvantum --mode ring
```

## Uninstall

```bash
./uninstall.sh
```

## Credits

- [GabePoel/KvLibadwaita](https://github.com/GabePoel/KvLibadwaita) — the
  original KvLibadwaita theme.
- [Colloid-kde](https://github.com/vinceliuice/Colloid-kde) — the base theme
  KvLibadwaita was derived from.
- [Kvantum](https://github.com/tsujan/Kvantum) by Pedram Pourang (Tsu Jan).

## Preview

Screenshots use the default Adwaita blue accent.

![KvLibadwaita widget gallery](images/combo.png)

![qBittorrent with KvLibadwaita Light](images/light.png)

![qBittorrent with KvLibadwaita Dark](images/dark.png)

![VLC with KvLibadwaita Dark](images/vlc-dark.png)
