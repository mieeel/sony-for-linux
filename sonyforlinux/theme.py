"""Colors of the current Omarchy theme, for people who turn that option on."""
import re, tomllib
from pathlib import Path

# Omarchy 4 keeps the theme under ~/.local/state, older versions under ~/.config
FOLDERS = [Path.home() / ".local/state/omarchy/current", Path.home() / ".config/omarchy/current"]


def mix(a, b, amount):
    """A color `amount` of the way from a to b."""
    return "#" + "".join(f"{round(int(a[i:i+2], 16) * (1 - amount) + int(b[i:i+2], 16) * amount):02x}"
                         for i in (1, 3, 5))


def light(color):
    return sum(int(color[i:i+2], 16) * w for i, w in ((1, .299), (3, .587), (5, .114))) > 140


def colors():
    """Returns (dark, {name: color}) for the names used in style.css, or None."""
    for folder in FOLDERS:
        try:
            theme = tomllib.loads((folder / "theme/colors.toml").read_text())
        except (OSError, ValueError):
            continue
        paper, ink, accent = (theme.get(k) for k in ("background", "foreground", "accent"))
        if not all(isinstance(c, str) and re.fullmatch("#[0-9a-fA-F]{6}", c) for c in (paper, ink, accent)):
            continue  # only plain colors may reach the stylesheet
        dark = not light(paper)
        on_accent = "#141413" if light(accent) else "#ffffff"
        return dark, {"paper": paper, "ink": ink, "soft": mix(paper, ink, .10), "line": mix(paper, ink, .22),
                      "surface": mix(paper, ink, .05), "accent": accent, "on_accent": on_accent,
                      "accent_text": accent, "accent_hover": mix(accent, ink, .15),
                      "primary_hover": mix(ink, paper, .15)}
    return None


def stylesheet(css, names):
    """style.css with its palette swapped for the theme's."""
    for name, value in names.items():
        css = re.sub(rf"(?m)^@define-color {name} [^;]+;", f"@define-color {name} {value};", css)
    return css
