#!/usr/bin/env bash
# Remove the KvLibadwaita theme installed by install.sh.

set -euo pipefail

if [[ $EUID -eq 0 ]]; then
    MESSAGE="Uninstalling KvLibadwaita as \033[1mroot\033[0m. Is this what you want? (y/n)"
    DEST="/usr/share/Kvantum"
else
    MESSAGE="Uninstalling KvLibadwaita as a \033[1muser\033[0m. Is this what you want? (y/n)"
    DEST="${XDG_CONFIG_HOME:-$HOME/.config}/Kvantum"
fi

echo -e "$MESSAGE"
if ! read -r -n 1; then
    REPLY="n"
fi
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Uninstallation aborted."
    exit 0
fi

if [[ ! -d "$DEST/KvLibadwaita" ]]; then
    echo "KvLibadwaita is not installed in $DEST."
    exit 0
fi

rm -rf "$DEST/KvLibadwaita"
rm -f "$DEST/Colors/Libadwaita Light.colors" "$DEST/Colors/Libadwaita Dark.colors"
rmdir "$DEST/Colors" 2>/dev/null || true

echo "Uninstallation complete."
