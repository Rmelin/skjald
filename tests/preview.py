"""Check the real terminal renderer with a temporary site, ImageMagick and tmux."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


EXE = Path(__file__).resolve().parents[1] / "skjald"
SOCKET = f"preview-{os.getpid()}"


def tm(*args):
    return subprocess.check_output(["tmux", "-L", SOCKET, "-f", "/dev/null", *args], text=True)


def expect(*parts):
    for _ in range(120):
        screen = tm("capture-pane", "-pt", "test")
        if all(part in screen for part in parts):
            return screen
        time.sleep(0.04)
    raise AssertionError((parts, screen))


def send(*keys):
    tm("send-keys", "-t", "test", *keys)


def check(base):
    blog = base / "content/blog"
    blog.mkdir(parents=True)
    for name in ("Apple", "Berry"):
        folder = blog / name
        folder.mkdir()
        (folder / "index.md").write_text(f"---\ntitle: {name}\nimage: {name}.png\n---\nBody of {name}.")
        subprocess.run(["magick", "-size", "80x50", "gradient:red-blue", str(folder / f"{name}.png")], check=True)
    (blog / "broken.jpg").write_text("bad")
    site = dict(name="test", root=str(base), articles=str(blog), micro="")
    (base / "config.json").write_text(json.dumps(dict(active="test", sites=[site])))
    try:
        tm("new-session", "-d", "-x", "114", "-y", "27", "-s", "test", "env", "-u", "NO_COLOR",
           "COLORTERM=truecolor", "TERM=xterm-256color", f"SKJALD_HOME={base}", str(EXE))
        expect("Latest by date", "Body of Apple", "▀")
        assert tm("capture-pane", "-ept", "test").count("48;2;") > 30
        send("C-p", "user guide", "Enter")
        expect("User guide", "Search all chapters", "Get started")
        send("/", "comparison baseline", "Enter")
        expect("Obsidian and Markdown", "uppercase Y")
        tm("resize-window", "-t", "test", "-x", "40", "-y", "10")
        expect("Obsidian and Markdown", "Esc back")
        send("G")
        expect("merge manually")
        send("Escape")
        expect("User guide", "comparison baseline")
        send("q")
        tm("resize-window", "-t", "test", "-x", "114", "-y", "27")
        expect("Latest by date", "Body of Apple", "▀")
        send("c", "Tab", "j")
        expect("All posts · 2", "Body of Berry", "▀")
        send("P")
        expect("Body of Berry", "Categories: None", "▀")
        send("P", "Tab")
        expect("All posts · 2", "Apple")
        send("Escape")
        expect("Latest by date", "Body of Apple")
        send("l", "x")
        expect("Move to Trash?", "Entire folder", "2 files", "Apple.png", "index.md")
        send("Escape")
        expect("Latest by date")
        extra = blog / "Apple" / "other.md"
        extra.write_text("Another document")
        send("x")
        expect("Complex bundle")
        assert extra.read_text() == "Another document"
        extra.unlink()
        send("C-p", "recent")
        expect("Commands", "Toggle recently edited")
        send("Enter")
        expect("Recently edited", "o by date")
        send("o", "/", "status:warning Berry")
        expect("1 match", "Berry")
        send("Escape")
        expect("Latest by date", "Body of Apple")
        send("j")
        expect("Body of Berry", "▀")
        send("M")
        expect("Media", "Apple.png", "▀")
        send("?")
        expect("Keyboard shortcuts · Media")
        send("?")
        expect("Media", "Apple.png", "▀")
        send("j")
        expect("2/3", "▀")
        send("Enter")
        expanded = expect("Berry.png", "▀")
        assert "Apple.png" not in expanded
        send("j")
        expect("Preview unavailable")
        send("Escape")
        expect("Media")
        tm("resize-window", "-t", "test", "-x", "55", "-y", "17")
        send("k", "Enter")
        expect("Berry.png", "▀")
        send("q")
        expect("Latest by date")
        send("q")
        print("OK: live post covers, media, navigation, zoom, invalid file, narrow terminal")
    finally:
        subprocess.run(["tmux", "-L", f"preview-{os.getpid()}", "kill-server"], stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-preview-") as directory:
        check(Path(directory))
