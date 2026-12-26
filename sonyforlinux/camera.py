"""Everything that talks to the camera (no interface code here)."""
import datetime
from pathlib import Path

import gphoto2 as gp

from .config import config

MEDIA = {".jpg", ".jpeg", ".arw", ".sr2", ".srf", ".hif", ".heif", ".mpo", ".mp4", ".mts", ".m2ts"}


def connect(ip):
    conf = Path.home() / ".gphoto/settings"
    conf.parent.mkdir(exist_ok=True)
    keep = [l for l in (conf.read_text().splitlines() if conf.exists() else [])
            if not l.startswith("ptp2_ip=guid=")]
    guid = bytes.fromhex(config["guid"]).hex(":")
    conf.write_text("\n".join(keep + [f"ptp2_ip=guid={guid}"]) + "\n")
    models, ports = gp.CameraAbilitiesList(), gp.PortInfoList()
    models.load()
    ports.load()
    camera = gp.Camera()
    camera.set_abilities(models[models.lookup_model("PTP/IP Camera")])
    camera.set_port_info(ports[ports.lookup_path(f"ptpip:{ip}")])
    camera.init()
    return camera


def safe_name(name):
    """Only plain media file names: never a path or a hidden file."""
    return (name == Path(name).name and not name.startswith(".") and "\\" not in name
            and name.isprintable() and Path(name).suffix.lower() in MEDIA)


OLDER_IN_A_ROW = 10  # that many old files and the rest of the folder is older still


def number(name):
    """The camera's file counter, newest highest (DSC01234.JPG and _DSC1234.ARW alike)."""
    return int("".join(c for c in Path(name).stem if c.isdigit()) or 0), name


def list_files(camera, since=None, check=lambda: None, sizes=None, folder="/", depth=0):
    """Yields (folder, name, date) for the media files on the card.

    With `since`, each folder is read newest first and left at the first run of
    older files: asking the camera about every file is what takes long.
    """
    older = 0
    for name in sorted(camera.folder_list_files(folder).keys(), key=number, reverse=True):
        if not safe_name(name):
            continue
        check()  # raises to cancel
        info = camera.file_get_info(folder, name)
        date = datetime.date.fromtimestamp(info.file.mtime)
        if since and date < since:
            older += 1
            if older >= OLDER_IN_A_ROW:
                break
            continue
        older = 0
        if sizes is not None:
            sizes[folder, name] = info.file.size
        yield folder, name, date
    for name in camera.folder_list_folders(folder).keys():
        if depth < 8 and name not in (".", ".."):
            yield from list_files(camera, since, check, sizes, f"{folder.rstrip('/')}/{name}", depth + 1)


def first_day(days):
    """The oldest date in the last `days` days, today included; None for all time."""
    return datetime.date.today() - datetime.timedelta(days=days - 1) if days else None


RETRIES = 2


def with_retries(attempt, wait, notify):
    """Runs attempt() again when the camera connection drops.

    wait() pauses and returns True if the person cancelled meanwhile.
    """
    for retry in range(1, RETRIES + 1):
        try:
            return attempt()
        except gp.GPhoto2Error as error:
            notify(retry, error)
            if wait():
                raise
    return attempt()


def estimate(size, speed):
    """"86 MB · ~1 min"; the time only once a download has shown the speed."""
    if not size:
        return ""
    text = f"{size / 1e9:.1f} GB" if size >= 1e9 else f"{max(1, round(size / 1e6))} MB"
    if speed:
        seconds = size / speed
        text += f" · ~{max(5, round(seconds / 5) * 5)} s" if seconds < 55 else f" · ~{max(1, round(seconds / 60))} min"
    return text


def recent(files, days):
    """Files from the last `days` days (0 keeps everything)."""
    first = first_day(days)
    return [f for f in files if not first or f[2] >= first]


def shots(files):
    """Groups the JPEG and RAW of the same shot; newest first."""
    groups = {}
    for f in files:
        groups.setdefault((f[0], Path(f[1]).stem), []).append(f)
    return sorted(groups.values(), key=lambda g: (g[0][2], g[0][1]), reverse=True)


def target(dest, f):
    return dest / f[2].isoformat() / f[1]


def fetch(camera, f, kind, context=None):
    # the C function: python-gphoto2 changed file_get()'s arguments between releases
    file = gp.CameraFile()
    gp.check_result(gp.gp_camera_file_get(camera, f[0], f[1], kind, file, context or gp.Context()))
    return file


def save(camera, dest, f, context=None):
    path = target(dest, f)
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    file = fetch(camera, f, gp.GP_FILE_TYPE_NORMAL, context)
    try:
        file.save(str(part))
        part.rename(path)
    finally:
        part.unlink(missing_ok=True)  # only left behind if saving failed
    return True


def progress_context(report, cancelled=lambda: False):
    """gphoto2 context that reports the downloaded fraction of the current file."""
    context = gp.Context()
    total = [0]

    def start(_context, target, *_):
        total[0] = target
        return 0

    def update(_context, _id, current, *_):
        if total[0]:
            report(min(current / total[0], 1))

    def cancel(_context, *_):
        return gp.GP_CONTEXT_FEEDBACK_CANCEL if cancelled() else gp.GP_CONTEXT_FEEDBACK_OK

    context.cancel_callback = context.set_cancel_func(cancel, None)
    # the return value must stay alive as long as the context is used
    context.callbacks = context.set_progress_funcs(start, update, lambda *_args: None, None)
    return context


def thumbnail(camera, f):
    # "file" must outlive the copy: the data belongs to it
    file = fetch(camera, f, gp.GP_FILE_TYPE_PREVIEW)
    return bytes(memoryview(file.get_data_and_size()))


def orientation(camera, f):
    """Reads the orientation from the start of the file (the thumbnail lacks it)."""
    head = bytearray(65536)
    size = camera.file_read(f[0], f[1], gp.GP_FILE_TYPE_NORMAL, 0, head)
    head = bytes(head[:size])
    for tag, order in ((b"\x12\x01\x03\x00\x01\x00\x00\x00", "little"),
                       (b"\x01\x12\x00\x03\x00\x00\x00\x01", "big")):
        at = head.find(tag)
        if at >= 0:
            return int.from_bytes(head[at + 8:at + 10], order)
    return 1
