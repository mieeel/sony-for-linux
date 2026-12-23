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


def list_files(camera, folder="/", depth=0):
    """Yields (folder, name, date) for every media file on the card."""
    for name in camera.folder_list_files(folder).keys():
        if not safe_name(name):
            continue
        info = camera.file_get_info(folder, name)
        yield folder, name, datetime.date.fromtimestamp(info.file.mtime)
    for name in camera.folder_list_folders(folder).keys():
        if depth < 8 and name not in (".", ".."):
            yield from list_files(camera, f"{folder.rstrip('/')}/{name}", depth + 1)


def recent(files, days):
    """Files from the last `days` days, today included (0 keeps everything)."""
    if not days:
        return files
    first = datetime.date.today() - datetime.timedelta(days=days - 1)
    return [f for f in files if f[2] >= first]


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
