"""Turns camera thumbnails into textures."""
import gi

gi.require_version("Gdk", "4.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf


def black(pix, top, rows):
    pixels, stride, step = pix.get_pixels(), pix.get_rowstride(), pix.get_n_channels()
    return all(max(pixels[y * stride + x * step:y * stride + x * step + 3]) < 24
               for y in range(top, top + rows) for x in range(pix.get_width()))


def to_texture(data, turn):
    loader = GdkPixbuf.PixbufLoader()
    loader.write(data)
    loader.close()
    pix = loader.get_pixbuf()
    w, h = pix.get_width(), pix.get_height()
    bar = round((h - w * 2 / 3) / 2)
    if w * 3 == h * 4 and black(pix, 0, bar - 1) and black(pix, h - bar + 1, bar - 1):
        # 3:2 photo letterboxed in a 4:3 thumbnail; real 4:3 photos are left alone
        pix = pix.new_subpixbuf(0, bar, w, h - 2 * bar)
    angle = {3: 180, 6: 270, 8: 90}.get(turn)
    if angle:
        pix = pix.rotate_simple(angle)
    return Gdk.Texture.new_for_pixbuf(pix)
