"""Writes this computer's ID to the camera over USB."""
import secrets, subprocess
from pathlib import Path

from .config import save_config
from .i18n import _

# built next to the package by install.sh or the distro package
SETTER = Path(__file__).resolve().parent.parent / "sony-guid-setter"


def usb_id():
    for vendor in Path("/sys/bus/usb/devices").glob("*/idVendor"):
        # other Sony devices (controllers, headphones) share the vendor ID: require mass storage
        storage = any(c.read_text().strip() == "08"
                      for c in vendor.parent.glob(f"{vendor.parent.name}:*/bInterfaceClass"))
        if vendor.read_text().strip() == "054c" and storage:
            return "054c:" + (vendor.parent / "idProduct").read_text().strip()
    raise RuntimeError(_("Camera not found on USB. Check the cable and the Mass Storage mode."))


def new_guid():
    """Random ID per installation, so it is not shared between users."""
    return b"".join(b"\xff\xff" + secrets.token_bytes(6) for _half in range(2)).hex()


def pair():
    camera, guid = usb_id(), new_guid()
    out = subprocess.run([SETTER, camera, guid], capture_output=True, text=True, timeout=30).stdout
    if "Mass Storage Status: 00" not in out:
        raise RuntimeError(_("Pairing failed. Unplug the camera, plug it in again and retry."))
    save_config(guid=guid)
