#!/bin/sh
# Sony Sync installer for Omarchy / Arch (run again to update)
set -eu
[ "$(id -u)" -ne 0 ] || { echo "Run as your normal user, not root." >&2; exit 1; }
SRC="$(cd "$(dirname "$0")" && pwd)"
sudo pacman -S --needed --noconfirm python python-gobject gtk4 libadwaita libusb gcc

# accept the camera announcement from local networks only
if command -v ufw >/dev/null; then
    sudo ufw delete allow 1900/udp >/dev/null 2>&1 || true
    for net in 192.168.0.0/16 10.0.0.0/8 172.16.0.0/12; do
        sudo ufw allow proto udp from "$net" to any port 1900
    done
fi

# let the logged-in user talk to Sony USB devices, so pairing needs no root
echo 'SUBSYSTEM=="usb", ENV{DEVTYPE}=="usb_device", ATTR{idVendor}=="054c", TAG+="uaccess"' |
    sudo tee /etc/udev/rules.d/70-sony-sync.rules >/dev/null
sudo udevadm control --reload

APP="$HOME/.local/share/sony-sync"
/usr/bin/python3 -m venv --clear --system-site-packages "$APP/venv"
"$APP/venv/bin/pip" install --quiet --only-binary=:all: gphoto2==2.6.4
gcc -O2 "$SRC/third_party/sony-guid-setter.c" -o "$APP/sony-guid-setter" -lusb-1.0

mkdir -p "$HOME/.local/share/fonts/sony-sync"
cp "$SRC"/fonts/*/*.ttf "$HOME/.local/share/fonts/sony-sync/"
fc-cache -f "$HOME/.local/share/fonts/sony-sync"

mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications"
install -m755 "$SRC/sony-sync" "$HOME/.local/bin/sony-sync"
sed -i "1s|.*|#!$APP/venv/bin/python|" "$HOME/.local/bin/sony-sync"
cat > "$HOME/.local/share/applications/io.github.sonysync.desktop" <<FIM
[Desktop Entry]
Type=Application
Name=Sony Sync
Comment=Import photos from your Sony camera over Wi-Fi
Exec="$HOME/.local/bin/sony-sync"
Icon=camera-photo
Categories=Graphics;
FIM
echo "Done. Open the launcher (Super + Space) and search for Sony Sync."
