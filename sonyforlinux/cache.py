"""Thumbnails already seen, kept in ~/.cache so the camera only sends them once."""
import contextlib, hashlib
from pathlib import Path

DIR = Path.home() / ".cache/sony-for-linux/thumbnails"
LIMIT = 5000  # thumbnails kept; the least recently used go first


def key(f, mtime, size):
    """Names one shot: a reused file name has another date or size."""
    return hashlib.sha256(f"{f[0]}/{f[1]}/{mtime}/{size}".encode()).hexdigest()


def get(name):
    """(thumbnail bytes, orientation), or None."""
    try:
        data = (DIR / name).read_bytes()
        (DIR / name).touch()
    except OSError:
        return None
    return (data[1:], data[0]) if len(data) > 1 else None


def put(name, data, turn):
    with contextlib.suppress(OSError):  # no cache is not an error
        DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        part = DIR / f"{name}.part"
        part.write_bytes(bytes([turn if 0 < turn < 9 else 1]) + data)
        part.replace(DIR / name)


def drop(name):
    with contextlib.suppress(OSError):
        (DIR / name).unlink()


def prune(limit=LIMIT):
    with contextlib.suppress(OSError):
        for old in sorted(DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)[limit:]:
            old.unlink()
