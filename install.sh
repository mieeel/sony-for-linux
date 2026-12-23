#!/bin/sh
# Sony for Linux installer for Arch/Omarchy, Ubuntu/Debian and Fedora (run again to update)
set -eu
[ "$(id -u)" -ne 0 ] || { echo "Run as your normal user, not root." >&2; exit 1; }
SRC="$(cd "$(dirname "$0")" && pwd)"

PIP_FLAGS="--only-binary=:all:"
if command -v pacman >/dev/null; then
    sudo pacman -S --needed --noconfirm python python-gobject gtk4 libadwaita libusb gcc fontconfig
elif command -v apt-get >/dev/null; then
    sudo apt-get update
    sudo apt-get install -y python3-venv python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 gir1.2-gdkpixbuf-2.0 \
        libusb-1.0-0-dev gcc libc6-dev fontconfig
elif command -v dnf >/dev/null; then
    sudo dnf install -y python3 python3-gobject gtk4 libadwaita libusb1-devel gcc fontconfig \
        python3-devel libgphoto2-devel pkgconf-pkg-config
    PIP_FLAGS="--prefer-binary" # very new Pythons have no prebuilt gphoto2: compile it
else
    echo "Unsupported distribution: this installer needs pacman, apt or dnf." >&2
    exit 1
fi

/usr/bin/python3 -c '
import sys, gi
gi.require_version("Gtk", "4.0"); gi.require_version("Adw", "1")
from gi.repository import Gtk
if sys.version_info < (3, 11) or (Gtk.get_major_version(), Gtk.get_minor_version()) < (4, 10):
    sys.exit("Sony for Linux needs Python 3.11+ and GTK 4.10+ (Ubuntu 24.04 or newer).")
'

# accept the camera announcement from local networks only
for net in 192.168.0.0/16 10.0.0.0/8 172.16.0.0/12; do
    if command -v ufw >/dev/null; then
        sudo ufw allow proto udp from "$net" to any port 1900 || true
    elif command -v firewall-cmd >/dev/null && sudo firewall-cmd --state >/dev/null 2>&1; then
        sudo firewall-cmd --permanent --add-rich-rule="rule family=\"ipv4\" source address=\"$net\" port port=\"1900\" protocol=\"udp\" accept"
        sudo firewall-cmd --reload
    fi
done
# older versions opened the port to every network
if command -v ufw >/dev/null; then sudo ufw delete allow 1900/udp >/dev/null 2>&1 || true; fi

# let the logged-in user talk to Sony USB devices, so pairing needs no root
sudo install -Dm644 "$SRC/data/70-sony-for-linux.rules" /etc/udev/rules.d/70-sony-for-linux.rules
sudo udevadm control --reload 2>/dev/null || true

APP="$HOME/.local/share/sony-for-linux"
mkdir -p "$APP" "$HOME/.local/bin" "$HOME/.local/share/applications" "$HOME/.local/share/fonts/sony-for-linux"
/usr/bin/python3 -m venv --clear --system-site-packages "$APP/venv"
"$APP/venv/bin/pip" install --quiet $PIP_FLAGS gphoto2==2.6.4
gcc -O2 "$SRC/third_party/sony-guid-setter.c" -o "$APP/sony-guid-setter" -lusb-1.0

rm -rf "$APP/sonyforlinux"
cp -r "$SRC/sonyforlinux" "$APP/sonyforlinux"
rm -rf "$APP/sonyforlinux/__pycache__"
cat > "$HOME/.local/bin/sony-for-linux" <<WRAPPER
#!/bin/sh
PYTHONPATH="$APP" exec "$APP/venv/bin/python" -P -m sonyforlinux "\$@"
WRAPPER
chmod +x "$HOME/.local/bin/sony-for-linux"

cp "$SRC"/fonts/*/*.ttf "$HOME/.local/share/fonts/sony-for-linux/"
fc-cache -f "$HOME/.local/share/fonts/sony-for-linux"
sed "s|^Exec=.*|Exec=\"$HOME/.local/bin/sony-for-linux\"|" "$SRC/data/io.github.sonyforlinux.desktop" \
    > "$HOME/.local/share/applications/io.github.sonyforlinux.desktop"
ICON=io.github.sonyforlinux
USER_ICONS="$HOME/.local/share/icons/hicolor/scalable/apps"
if command -v omarchy-theme-set-icons >/dev/null; then
    # Omarchy draws the icon in the theme's colors and links it into USER_ICONS, which must
    # be free for that; the fixed icon stays below it, for the "original" icon set
    sudo install -Dm644 "$SRC/data/$ICON.svg" -t /usr/local/share/icons/hicolor/scalable/apps/
    [ -L "$USER_ICONS/$ICON.svg" ] || rm -f "$USER_ICONS/$ICON.svg"
    for set in papercraft arcade "$(omarchy-icons-current --id)"; do
        [ "$set" = original ] || install -Dm644 "$SRC/data/omarchy/$ICON.svg.tpl" -t "$HOME/.config/omarchy/icons/$set/"
    done
    omarchy-theme-set-icons || echo "Could not redraw the icon; it will follow the next theme change."
else
    install -Dm644 "$SRC/data/$ICON.svg" -t "$USER_ICONS/"
fi
# remove what was installed under the old name (settings are moved, photos stay)
OLD="$HOME/.config/sony-sync"
if [ -d "$OLD" ] && [ ! -e "$HOME/.config/sony-for-linux" ]; then mv "$OLD" "$HOME/.config/sony-for-linux"; fi
rm -rf "$HOME/.local/share/sony-sync" "$HOME/.local/share/fonts/sony-sync" "$HOME/.local/bin/sony-sync" \
    "$HOME/.local/share/applications/io.github.sonysync.desktop" \
    "$HOME/.local/share/icons/hicolor/scalable/apps/io.github.sonysync.svg"
sudo rm -f /etc/udev/rules.d/70-sony-sync.rules
echo "Done. Open your app launcher and search for Sony for Linux."
