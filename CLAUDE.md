# Sony Sync

Open-source (MIT) GTK4/libadwaita app for Omarchy (Arch Linux) that imports photos from a Sony a6400 over Wi-Fi.

## Files

- `sonysync/`: `camera.py`, `network.py`, `pairing.py` (no GTK), `ui.py`, `widgets.py`, `images.py`, `style.css`, `i18n.py`, `errors.py`, `config.py`.
- `install.sh` (Arch, Ubuntu), `packaging/aur/PKGBUILD`, `data/` (desktop file, udev rule).
- `third_party/sony-guid-setter.c`: LGPL, modified to take the GUID as argument.
- `tests/`: `python -m pytest`, uses libgphoto2's "Directory Browse" driver. CI also installs on Ubuntu and Arch.

## How it works

1. Pairing (USB, Mass Storage mode): writes a random GUID to the camera and saves it in `~/.config/sony-sync/config.json`.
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

## Fedora (postponed)

- No prebuilt `gphoto2==2.6.4` wheel for the Python 3.15 in `fedora:latest`, and no `python3-gphoto2` package was found.
- Next try: build it with `python3-devel libgphoto2-devel pkgconf-pkg-config` (tried once in CI, commit "Fedora: build python-gphoto2").
- Then: run the tests there, add the firewalld rule back and test with a real camera.
