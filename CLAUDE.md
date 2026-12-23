# Sony Sync

Open-source (MIT) GTK4/libadwaita app for Omarchy (Arch Linux) that imports photos from a Sony a6400 over Wi-Fi.

## Files

- `sony-sync`: the whole app (Python, `gphoto2` binding).
- `install.sh`: dependencies, firewall, udev rule, venv, compiles the pairing tool.
- `third_party/sony-guid-setter.c`: LGPL, modified to take the GUID as argument.
- `docs/`: README screenshots (generated sample images).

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

Tests used a fake camera object under Xvfb; none are saved in the repo. A fake accepts wrong arguments, so also check `gphoto2` calls against the real library (model "Directory Browse", port `disk:/path`).
