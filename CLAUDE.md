# Sony for Linux

Open-source (MIT) GTK4/libadwaita app for Omarchy (Arch Linux) that imports photos from a Sony a6400 over Wi-Fi.

## Files

- `sonyforlinux/`: `camera.py`, `network.py`, `pairing.py` (no GTK), `ui.py`, `widgets.py`, `images.py`, `style.css`, `i18n.py`, `errors.py`, `config.py`, `cache.py` (thumbnails on disk), `journal.py` (log of the last session), `theme.py` (optional Omarchy colors), `autostart.py` (background mode).
- `install.sh` (Arch, Ubuntu, Fedora), `packaging/aur/PKGBUILD`, `data/` (desktop file, udev rule).
- `third_party/sony-guid-setter.c`: LGPL, modified to take the GUID as argument.
- `tests/`: `python -m pytest`, uses libgphoto2's "Directory Browse" driver. CI also installs on the three distros.

## How it works

1. Pairing (USB, Mass Storage mode): writes a random GUID to the camera and saves it in `~/.config/sony-for-linux/config.json`.
2. Camera's "Send to Computer" announces itself via SSDP (UDP 1900).
3. Transfer over PTP/IP in a single connection.

## Rules

- UI strings are English keys in `_()`; add PT-BR and ES to `STRINGS` for each new one. `_` is the translation function: never use it as a throwaway variable.
- Everything from the network is untrusted (file names, URLs, images).
- Keep the `CameraFile` referenced while reading `get_data_and_size()`, or thumbnails corrupt.
- Commit with the owner as sole author, with no co-author or session trailers.

## Status

Confirmed on the real camera (earlier version): pairing, Wi-Fi download, choosing photos.

Not yet confirmed on the real camera: pairing without root with a random GUID, thumbnails, portrait rotation, per-file progress.
