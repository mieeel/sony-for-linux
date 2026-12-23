"""Turns library errors into something a person can act on."""
import errno, subprocess

import gphoto2 as gp

from .i18n import _


class Cancelled(Exception):
    pass


def explain(error, connecting):
    """Returns (title, what to do)."""
    if isinstance(error, PermissionError):
        return _("Cannot write to the folder"), _("Choose another folder in Settings.")
    if isinstance(error, OSError) and error.errno == errno.ENOSPC:
        return _("Not enough disk space"), _("Free some space, then choose “Send to Computer” again.")
    if isinstance(error, gp.GPhoto2Error):
        if connecting:
            return (_("The camera refused the connection"),
                    _("Choose “Send to Computer” again. If it keeps failing, pair the camera again."))
        return (_("Lost the connection to the camera"),
                _("Keep it on and near the router, then choose “Send to Computer” again."))
    return _("Something went wrong"), _("Try again. If it keeps happening, report it with the details below.")


def explain_pairing(error):
    if isinstance(error, FileNotFoundError):
        return _("The pairing tool is not installed. Run the installer again.")
    if isinstance(error, subprocess.TimeoutExpired):
        return _("The camera did not answer. Unplug it, plug it in again and retry.")
    if isinstance(error, RuntimeError):
        return str(error)  # already written for people
    return _("Pairing failed. Unplug the camera, plug it in again and retry.")
