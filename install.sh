#!/bin/bash
# Ajoute le lanceur au menu des applications et au bureau
set -e
ICI="$(dirname "$(readlink -f "$0")")"

manque() { echo "Il manque $1. Installez les paquets indiqués dans le README."; exit 1; }
command -v playerctl >/dev/null || manque playerctl
python3 -c "import tkinter" 2>/dev/null || manque tkinter

# lanceur dans le menu des applications et sur le bureau
MENU="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
BUREAU="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Desktop")"
mkdir -p "$MENU"
cat > "$MENU/mini-deezer.desktop" <<FIN
[Desktop Entry]
Type=Application
Name=Mini Deezer
Comment=Télécommande de lecture toujours au-dessus
Exec=python3 "$ICI/mini_deezer.py"
Icon=$ICI/icon.png
Terminal=false
Categories=AudioVideo;Audio;
FIN
chmod +x "$MENU/mini-deezer.desktop"
if [ -d "$BUREAU" ] && [ "$BUREAU" != "$HOME" ]; then
    cp "$MENU/mini-deezer.desktop" "$BUREAU/"
    gio set "$BUREAU/mini-deezer.desktop" metadata::trusted true 2>/dev/null || true
fi
echo "Mini Deezer est installé. À relancer si vous déplacez ce dossier."
