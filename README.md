<div align="center">

<img src="data/io.github.sonysync.svg" alt="" width="112">

# Sony Sync

**Import photos from your Sony camera over Wi-Fi, on Linux.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Platform](https://img.shields.io/badge/platform-Omarchy%20%7C%20Arch%20Linux-1793d1)
![Toolkit](https://img.shields.io/badge/GTK4-libadwaita-4a86cf)

English · Português (Brasil) · Español

<img src="docs/choose.png" alt="Choosing which photos to download" width="750">

</div>

Sony's desktop software does not run on Linux. Sony Sync is a small native app that receives your photos when you pick **Send to Computer** on the camera.

## Features

- 🖼️ Thumbnails grouped by day, for the last 7 days, 30 days or all time: download only what you want
- ⚡ Or grab today's shots, or everything, automatically
- 🎞️ JPEG and RAW (`.ARW`) kept together
- ✅ Shows what is already saved, and never deletes anything from the camera
- 🌍 English, Portuguese and Spanish

| Ready | Downloading |
|---|---|
| <img src="docs/home.png" alt="Home screen"> | <img src="docs/progress.png" alt="Download progress"> |

<sub>Screenshots use generated sample images.</sub>

## Install

Works on **Arch / Omarchy**, **Ubuntu 24.04+ / Debian 13+** and **Fedora**.

```bash
git clone https://github.com/mieeel/sony-sync.git
```

```bash
bash sony-sync/install.sh
```

Run it again after `git pull` to update.

On Arch you can also build the package in [`packaging/aur`](packaging/aur) with `makepkg -si`.

## First use: pair the camera

1. On the camera: **MENU → Setup → USB Connection → Mass Storage**
2. Connect the USB cable (Multi/Micro USB port)
3. In the app, click **Pair camera**

## Everyday use

Put the camera on the same Wi-Fi as your computer, open Sony Sync and choose **MENU → Network → Send to Computer** on the camera.

## Compatibility

Sony Sync is meant for cameras with **Send to Computer** over Wi-Fi, the feature Sony's PlayMemories Home used.

| Status | Cameras |
|---|---|
| Tested | α6400 |
| Expected to work, untested | Other models with **Send to Computer** in their menu (many α, Cyber-shot and Handycam from the PlayMemories era) |
| Not supported | ILCE-1, 1M2, 9M3, 7M4, 7SM3, 7RM5, 7C, 7CM2, 7CR, 6700, ZV-E1, ZV-E10, ZV-E10M2, ZV-1F, ZV-1M2, FX3, FX30, FX6 |

The unsupported list comes from [Sony's support article](https://www.sony.com/electronics/support/articles/00047471) and its regional versions. Tried another model? Please open an issue.

## Privacy and security

- No accounts, telemetry or cloud. Photos go straight from the camera to your computer.
- The app contacts only the camera. The internet is used only by the installer.
- Pairing creates a random ID for your installation and runs without root.
- Only media files with plain names are accepted from the network.
- Photos and settings are readable only by your user.
- The firewall rule accepts camera announcements from private networks only.

> [!WARNING]
> The camera protocol (PTP/IP) is **not encrypted**. Someone on the same network could see your photos in transit or imitate your computer or camera. Use a network you trust, not public Wi-Fi.

The installer also lets the logged-in user access Sony USB devices (`/etc/udev/rules.d/70-sony-sync.rules`).

## Uninstall

```bash
rm -rf ~/.local/bin/sony-sync ~/.local/share/sony-sync ~/.local/share/fonts/sony-sync ~/.config/sony-sync ~/.local/share/applications/io.github.sonysync.desktop ~/.local/share/icons/hicolor/scalable/apps/io.github.sonysync.svg ~/.local/bin/sony-sync
```

```bash
sudo rm /etc/udev/rules.d/70-sony-sync.rules
```

```bash
for net in 192.168.0.0/16 10.0.0.0/8 172.16.0.0/12; do sudo ufw delete allow proto udp from "$net" to any port 1900; done
```

## Contributing

Reports from other camera models are very welcome: open a [camera report](../../issues/new?template=camera-report.yml).

The code is in `sonysync/`: `camera.py`, `network.py` and `pairing.py` talk to the camera, `ui.py` is the window and `i18n.py` holds the translations. Run the tests (no camera needed) with `python -m pytest`.

## Credits and license

Released under the [MIT License](LICENSE).

`third_party/sony-guid-setter.c` is © Clemens Fruhwirth and libusb contributors, from [falk0069/sony-pm-alt](https://github.com/falk0069/sony-pm-alt), modified here, under [LGPL-2.1-or-later](third_party/LICENSE.LGPL-2.1).

Fonts in `fonts/` (Lora, Poppins, DM Mono) are under the SIL Open Font License; see each `OFL.txt`.

Not affiliated with or endorsed by Sony.
