"""What happened in the last session, with timings, to find where it was slow or failed."""
import contextlib, logging, time
from pathlib import Path

import gphoto2 as gp

PATH = Path.home() / ".cache/sony-for-linux/last-session.log"
LIMIT = 2000  # lines; a failing library can repeat itself forever
started, lines = time.monotonic(), 0


def log(message):
    global lines
    lines += 1
    if lines > LIMIT:
        return
    with contextlib.suppress(OSError):  # never get in the way of the import
        with PATH.open("a", encoding="utf-8") as file:
            file.write(f"{time.monotonic() - started:8.1f}s  {message}\n")


class Errors(logging.Handler):
    def emit(self, record):
        log(f"libgphoto2 {record.name}: {record.getMessage()}")


def start():
    """Begins a new log, also collecting libgphoto2's own error messages."""
    global started, lines
    started, lines = time.monotonic(), 0
    with contextlib.suppress(OSError):
        PATH.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        PATH.write_text("")
    logger = logging.getLogger("gphoto2")
    if not logger.handlers:
        logger.addHandler(Errors(logging.WARNING))  # library errors arrive as warnings
        logger.propagate = False
        start.callback = gp.check_result(gp.use_python_logging())  # must stay alive
