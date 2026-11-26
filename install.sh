#!/usr/bin/env bash
# Install KvLibadwaita as a user theme (~/.config/Kvantum) or system theme
# (/usr/share/Kvantum when run as root).

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
SRC="$SCRIPT_DIR/src"

ACCENT="blue"
FOLLOW_ACCENT=false
ACCENT_NAMES="blue teal green yellow orange red pink purple slate"
FOCUS="none"
FOCUS_NAMES="none ring"

usage() {
    cat <<EOF
Usage: $(basename "$0") [options]

Options:
  --accent[=NAME]   Recolor the installed theme with a GNOME accent color.
                    Without NAME, reads org.gnome.desktop.interface
                    accent-color. NAME is one of: $ACCENT_NAMES
  --focus=MODE      Generic focus rectangle: none (default, GNOME-like) or
                    ring (solid accent focus ring; also shows on mouse click).
  -h, --help        Show this help.

Examples:
  ./install.sh
  ./install.sh --accent
  ./install.sh --accent=orange
  ./install.sh --focus=ring
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --accent)
            if [[ $# -gt 1 && "$2" != -* ]]; then
                ACCENT="$2"
                shift 2
            else
                FOLLOW_ACCENT=true
                shift
            fi
            ;;
        --accent=*)
            ACCENT="${1#*=}"
            shift
            ;;
        --focus)
            if [[ $# -gt 1 && "$2" != -* ]]; then
                FOCUS="$2"
                shift 2
            else
                echo "Missing value for --focus. Use --focus=none or --focus=ring." >&2
                exit 2
            fi
            ;;
        --focus=*)
            FOCUS="${1#*=}"
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            usage >&2
            exit 2
            ;;
    esac
done

if $FOLLOW_ACCENT; then
    if command -v gsettings >/dev/null 2>&1; then
        detected="$(gsettings get org.gnome.desktop.interface accent-color 2>/dev/null | tr -d "'\"[:space:]")"
        if [[ -n "$detected" ]]; then
            ACCENT="$detected"
            echo "Detected GNOME accent color: $ACCENT"
        fi
    else
        echo "gsettings not found; keeping the default blue accent." >&2
    fi
fi

case " $ACCENT_NAMES " in
    *" $ACCENT "*) ;;
    *)
        if $FOLLOW_ACCENT; then
            echo "Warning: unsupported GNOME accent '$ACCENT'; using blue." >&2
            ACCENT="blue"
        else
            echo "Unknown accent color '$ACCENT'." >&2
            echo "Choose one of: $ACCENT_NAMES" >&2
            exit 2
        fi
        ;;
esac

case " $FOCUS_NAMES " in
    *" $FOCUS "*) ;;
    *)
        echo "Unknown focus mode '$FOCUS'." >&2
        echo "Choose one of: $FOCUS_NAMES" >&2
        exit 2
        ;;
esac

if [[ $EUID -eq 0 ]]; then
    MESSAGE="Installing KvLibadwaita as \033[1mroot\033[0m. Is this what you want? (y/n)"
    DEST="/usr/share/Kvantum"
else
    MESSAGE="Installing KvLibadwaita as a \033[1muser\033[0m. Is this what you want? (y/n)"
    DEST="${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum"
fi

echo -e "$MESSAGE"
if ! read -r -n 1; then
    REPLY="n"
fi
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Installation aborted."
    exit 0
fi

if [[ ! -d "$SRC/KvLibadwaita" ]]; then
    echo "Error: $SRC/KvLibadwaita was not found." >&2
    exit 1
fi

# This is the fix for the old "cp: target ...: No such file or directory".
mkdir -p "$DEST"
cp -a "$SRC/." "$DEST/"

if [[ "$ACCENT" != "blue" ]]; then
    if command -v python3 >/dev/null 2>&1 && [[ -f "$SCRIPT_DIR/dev/palette.py" ]]; then
        python3 "$SCRIPT_DIR/dev/palette.py" accent --dest "$DEST" --name "$ACCENT"
    else
        echo "Warning: python3 or dev/palette.py is missing; keeping the blue accent." >&2
    fi
fi

if command -v python3 >/dev/null 2>&1 && [[ -f "$SCRIPT_DIR/dev/palette.py" ]]; then
    python3 "$SCRIPT_DIR/dev/palette.py" focus --dest "$DEST" --mode "$FOCUS"
elif [[ "$FOCUS" == "ring" ]]; then
    echo "Warning: python3 or dev/palette.py is missing; keeping the focus rectangle disabled." >&2
fi

echo "Installation complete."
echo "Select 'KvLibadwaita' (or 'KvLibadwaitaDark') in Kvantum Manager."

if command -v gsettings >/dev/null 2>&1; then
    scheme="$(gsettings get org.gnome.desktop.interface color-scheme 2>/dev/null | tr -d "'\"[:space:]")"
    if [[ "$scheme" == "prefer-dark" ]]; then
        echo "Hint: your GNOME session prefers dark, so 'KvLibadwaitaDark' will match it."
    fi
fi
