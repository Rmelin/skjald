"""Export an actual tmux capture of the demo dashboard as a text-only SVG."""
from datetime import date
from html import escape
from pathlib import Path
import re
import sys
import tempfile

from demo import create, EXE

sys.path.insert(0, str(EXE.parent / "tests"))
from preview import expect, tm


def export(screen):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 520" '
           'font-family="Menlo,Consolas,monospace" font-size="16" xml:space="preserve">',
           '<title>skjald dashboard with fictional journal entries</title>',
           '<rect width="1280" height="520" rx="14" fill="#1e1e2e"/>']
    fg, bg, bold = "#cdd6f4", "#1e1e2e", False
    for row, line in enumerate(screen.splitlines()):
        x, y = 20, 20 + 20 * row
        for token in re.split(r"(\033\[[0-9;]*m)", line):
            if not token:
                continue
            if token.startswith("\033["):
                codes = list(map(int, token[2:-1].split(";")))
                if codes == [0]:
                    fg, bg, bold = "#cdd6f4", "#1e1e2e", False
                elif codes == [1]:
                    bold = True
                elif codes == [22]:
                    bold = False
                elif codes == [39]:
                    fg = "#cdd6f4"
                elif codes == [49]:
                    bg = "#1e1e2e"
                elif codes[:2] == [38, 2]:
                    fg = "#%02x%02x%02x" % tuple(codes[2:])
                elif codes[:2] == [48, 2]:
                    bg = "#%02x%02x%02x" % tuple(codes[2:])
                else:
                    raise ValueError(codes)
                continue
            width = len(token) * 10
            if bg != "#1e1e2e":
                svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="20" fill="{bg}"/>')
            if token.strip():
                weight = ' font-weight="bold"' if bold else ""
                svg.append(f'<text x="{x}" y="{y+16}" fill="{fg}"{weight} textLength="{width}" '
                           f'lengthAdjust="spacingAndGlyphs">{escape(token)}</text>')
            x += width
        if bg != "#1e1e2e" and x < 1260:
            svg.append(f'<rect x="{x}" y="{y}" width="{1260-x}" height="20" fill="{bg}"/>')
    svg.append("</svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-capture-") as tmp:
        create(Path(tmp), date(2026, 12, 30))
        try:
            tm("new-session", "-d", "-x", "124", "-y", "24", "-s", "test",
               "env", "-u", "NO_COLOR", "COLORTERM=truecolor", "TERM=xterm-256color",
               f"SKJALD_HOME={tmp}", str(EXE))
            expect("journal.example", "Latest by date", "A winter walk")
            svg = export(tm("capture-pane", "-ept", "test"))
            (EXE.parent / "docs/dashboard.svg").write_text(svg, encoding="utf-8")
        finally:
            tm("kill-server")
