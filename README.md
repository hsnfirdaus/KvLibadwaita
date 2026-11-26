# KvLibadwaita

Libadwaita style theme for Kvantum. Originally based on
[Colloid-kde](https://github.com/vinceliuice/Colloid-kde).

This fork targets the current **libadwaita 1.10** palette and adds installer
options for GNOME's accent color and the Qt focus rectangle.

## Installation

```bash
git clone https://github.com/hsnfirdaus/KvLibadwaita.git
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

## What this fork changes

- Full libadwaita 1.10 light/dark palette (`#fafafb`/`#222226`, `#1d1d20`,
  `#2e2e32`, `#36363a`, etc.), including menus, tooltips, scrollbars, and
  selection colors.
- Updated widget radii: 9px buttons/entries/tabs/tooltips, 15px popovers,
  9px menu-item highlights.
- Corrected dark-mode surfaces, text colors, scrollbars, and the previously
  invisible dark slider handle.
- Optional GNOME accent colors and focus-ring handling.
- `dev/palette.py` as a single source of truth for colors, accents, and focus
  modes.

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

## Preview

Previews may show an older revision.

![Combined](images/combo.png)

![Light Version](images/sliders-light.png)

![Dark Version](images/sliders-dark.png)
