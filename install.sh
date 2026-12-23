#!/bin/sh
# Instalador do Sony Sync para Omarchy (rodar de novo atualiza o app)
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
sudo pacman -S --needed --noconfirm python python-gobject gtk4 libadwaita libusb gcc
# libera o anúncio que a câmera faz na rede
if command -v ufw >/dev/null; then sudo ufw allow 1900/udp; fi
APP="$HOME/.local/share/sony-sync"
/usr/bin/python3 -m venv --clear --system-site-packages "$APP/venv"
"$APP/venv/bin/pip" install --quiet gphoto2
mkdir -p ~/.local/bin ~/.local/share/applications
install -m755 "$SRC/sony-sync" ~/.local/bin/sony-sync
sed -i "1s|.*|#!$APP/venv/bin/python|" ~/.local/bin/sony-sync
cat > ~/.local/share/applications/io.github.sonysync.desktop <<FIM
[Desktop Entry]
Type=Application
Name=Sony Sync
Comment=Baixar fotos da câmera por Wi-Fi
Exec=$HOME/.local/bin/sony-sync
Icon=camera-photo
Categories=Graphics;
FIM
echo "Pronto. Abra o menu (Super + Espaço) e procure por Sony Sync."
