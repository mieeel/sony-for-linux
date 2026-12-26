"""Run with: python -m pytest tests  (uses the real libgphoto2, no camera needed)."""
import time
import ast, datetime, os, re, subprocess
from pathlib import Path

import gphoto2 as gp
import pytest

from sonyforlinux import autostart, cache, camera, errors, i18n, network, pairing, theme

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def card(tmp_path):
    """A folder that libgphoto2 treats as a camera."""
    dcim = tmp_path / "card/DCIM"
    dcim.mkdir(parents=True)
    (dcim / "DSC00001.JPG").write_bytes(os.urandom(400_000))
    (dcim / "DSC00001.ARW").write_bytes(os.urandom(3_000_000))
    (dcim / "notes.sh").write_bytes(b"echo")
    models, ports = gp.CameraAbilitiesList(), gp.PortInfoList()
    models.load()
    ports.load()
    cam = gp.Camera()
    cam.set_abilities(models[models.lookup_model("Directory Browse")])
    cam.set_port_info(ports[ports.lookup_path(f"disk:{tmp_path / 'card'}")])
    cam.init()
    yield cam, dcim
    cam.exit()


def test_download_is_identical_and_reports_progress(card, tmp_path):
    cam, dcim = card
    files = list(camera.list_files(cam))
    assert sorted(f[1] for f in files) == ["DSC00001.ARW", "DSC00001.JPG"]
    for f in files:
        seen = []
        assert camera.save(cam, tmp_path / "out", f, camera.progress_context(seen.append))
        assert camera.target(tmp_path / "out", f).read_bytes() == (dcim / f[1]).read_bytes()
        assert seen
        assert not camera.save(cam, tmp_path / "out", f)  # already saved
    assert len(camera.shots(files)) == 1  # JPEG and RAW together


def test_cancel_leaves_no_partial_file(card, tmp_path):
    cam, _dcim = card
    big = next(f for f in camera.list_files(cam) if f[1].endswith("ARW"))
    try:
        camera.save(cam, tmp_path / "out", big, camera.progress_context(lambda _: None, lambda: True))
    except gp.GPhoto2Error:
        assert not camera.target(tmp_path / "out", big).exists()
    assert not list((tmp_path / "out").rglob("*.part"))


@pytest.mark.parametrize("name", ["../x.jpg", "a/b.jpg", "a\\b.jpg", ".x.jpg", "x.sh", "x\n.jpg"])
def test_unsafe_names_are_rejected(name):
    assert not camera.safe_name(name)


def test_period_filter():
    today = datetime.date.today()
    files = [("/", f"{age}.jpg", today - datetime.timedelta(days=age)) for age in (0, 6, 7, 40)]
    assert [f[1] for f in camera.recent(files, 7)] == ["0.jpg", "6.jpg"]
    assert camera.recent(files, 0) == files


@pytest.mark.parametrize("location", ["http://10.0.0.1:80@example.com/x", "http://8.8.8.8/x", "file:///etc/passwd"])
def test_fake_announcements_are_ignored(location):
    packet = f"MtpNullService\r\nLOCATION: {location}\r\n"
    assert not network.is_sony(packet, "8.8.8.8" if "8.8" in location else "10.0.0.1")


def test_pairing_ids_are_unique():
    assert re.fullmatch("(ffff[0-9a-f]{12}){2}", pairing.new_guid())
    assert pairing.new_guid() != pairing.new_guid()


def test_every_text_is_translated():
    used = set()
    for path in (ROOT / "sonyforlinux").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            # every literal passed to _()
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "_" \
                    and node.args and isinstance(node.args[0], ast.Constant):
                used.add(node.args[0].value)
    used |= {"Choose", "Today only", "All", "Last 7 days", "Last 30 days", "All time"}
    for code, table in i18n.STRINGS.items():
        assert not used - set(table), f"missing in {code}"


def test_disk_and_camera_errors_are_explained():
    assert "disk" in errors.explain(OSError(28, "full"), connecting=False)[0]
    assert "refused" in errors.explain(gp.GPhoto2Error(-1), connecting=True)[0]
    assert errors.explain_pairing(subprocess.TimeoutExpired("x", 1))


def test_thumbnail_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(cache, "DIR", tmp_path / "thumbs")
    f = ("/DCIM", "_DSC0001.JPG")
    name = cache.key(f, 100, 2000)
    assert name != cache.key(f, 101, 2000) != cache.key(f, 100, 2001)
    assert cache.get(name) is None
    cache.put(name, b"jpeg", 6)
    assert cache.get(name) == (b"jpeg", 6)
    cache.put(cache.key(f, 101, 2000), b"other", 1)
    cache.prune(limit=1)
    assert len(list(cache.DIR.iterdir())) == 1


def test_only_the_chosen_dates_are_asked_for(card):
    cam, dcim = card
    today = datetime.date.today()
    for i in range(2, 62):  # 3 new shots on top of 57 old ones
        path = dcim / f"DSC{i:05}.JPG"
        path.write_bytes(b"x")
        age = 0 if i > 58 else 40
        stamp = time.mktime((today - datetime.timedelta(days=age)).timetuple()) + 3600
        os.utime(path, (stamp, stamp))
    asked = []

    class Spy:
        def __getattr__(self, name):
            return getattr(cam, name)

        def file_get_info(self, folder, name):
            asked.append(name)
            return cam.file_get_info(folder, name)

    files = list(camera.list_files(Spy(), since=today))
    assert sorted(f[1] for f in files if f[1] > "DSC00002") == ["DSC00059.JPG", "DSC00060.JPG", "DSC00061.JPG"]
    assert len(asked) == 3 + camera.OLDER_IN_A_ROW


def test_a_dropped_connection_is_tried_again():
    calls, notices = [], []

    def attempt():
        calls.append(1)
        if len(calls) < 3:
            raise gp.GPhoto2Error(gp.GP_ERROR)
        return "done"

    assert camera.with_retries(attempt, lambda: False, lambda n, e: notices.append(n)) == "done"
    assert notices == [1, 2]
    calls.clear()
    with pytest.raises(gp.GPhoto2Error):  # cancelled while waiting
        camera.with_retries(attempt, lambda: True, lambda n, e: None)
    assert len(calls) == 1


def test_sizes_and_estimate(card):
    cam, _dcim = card
    sizes = {}
    list(camera.list_files(cam, sizes=sizes))
    assert sorted(sizes.values()) == [400_000, 3_000_000]
    assert camera.estimate(3_400_000, None) == "3 MB"
    assert camera.estimate(120_000_000, 1_000_000) == "120 MB · ~2 min"
    assert camera.estimate(0, 1) == ""


def test_omarchy_theme_colors(tmp_path, monkeypatch):
    folder = tmp_path / "theme"
    folder.mkdir()
    monkeypatch.setattr(theme, "FOLDERS", [tmp_path])
    assert theme.colors() is None
    (folder / "colors.toml").write_text('background = "#1a1b26"\nforeground = "#a9b1d6"\naccent = "#7aa2f7"\n')
    dark, names = theme.colors()
    css = theme.stylesheet((Path(theme.__file__).with_name("style.css")).read_text(), names)
    assert dark and "@define-color paper #1a1b26;" in css and "#FAF9F5;" not in css.split("window, popover")[0]
    (folder / "colors.toml").write_text('background = "red; } *{"\nforeground = "#000000"\naccent = "#000000"\n')
    assert theme.colors() is None


def test_background_mode_autostart(tmp_path, monkeypatch):
    monkeypatch.setattr(autostart, "ENTRY", tmp_path / "autostart/app.desktop")
    autostart.set_enabled(True)
    assert "--background" in autostart.ENTRY.read_text()
    autostart.set_enabled(False)
    autostart.set_enabled(False)
    assert not autostart.ENTRY.exists()
