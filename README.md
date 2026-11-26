# KvLibadwaita

 Libadwaita style theme for Kvantum. Originally based on [Colloid-kde](https://github.com/vinceliuice/Colloid-kde).

## Whoops it's an info dump

This project is not *currently* being actively maintained (although I'm reluctant to formally archive it because I might pick it up again someday) on account of me not currently using it and also being in busy PhD/life mode. If anyone wants to pick up maintenance, they are welcome to.

## Installation

```
git clone https://github.com/GabePoel/KvLibadwaita.git
cd KvLibadwaita
./install.sh
```

`install.sh` creates `~/.config/Kvantum` if it does not exist yet, so it also
works on a fresh setup.

To use your GNOME accent color (read from
`org.gnome.desktop.interface accent-color`):

```
./install.sh --accent
```

Or pick one explicitly:

```
./install.sh --accent=orange
```

Valid accents are `blue`, `teal`, `green`, `yellow`, `orange`, `red`, `pink`,
`purple`, and `slate`. The default is Adwaita blue.

The generic Qt focus rectangle can also be controlled:

```bash
./install.sh --focus=none   # default: GNOME-like, no rectangle on mouse click
./install.sh --focus=ring   # solid accent focus ring (also shows on mouse click)
```

Qt/Kvantum cannot distinguish mouse focus from keyboard focus, so `none` is the
closest match to GNOME's `:focus-visible` behavior.

The theme follows libadwaita 1.10 colors and widget radii (buttons, entries,
menus, menu items, tabs, and tooltips). The dark variant is
`KvLibadwaitaDark`; select it in Kvantum Manager (or use `-style kvantum-dark`).

Or just copy `src/KvLibadwaita` into `~/.config/Kvantum`.

## Preview

![Combined](images/combo.png)

![Light Version](images/sliders-light.png)

![Dark Version](images/sliders-dark.png)
