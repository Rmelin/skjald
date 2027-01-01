"""Verify image review and recovery using disposable files only."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

from preview import EXE, expect, send, tm


def check(base):
    root = base / "site"
    home = base / "settings"
    blog = root / "content/blog"
    notes = base / "notes"
    for folder in (home, blog, notes, root / "config", root / "themes/sample/layouts",
                   root / "content/about", root / "assets", root / "layouts"):
        folder.mkdir(parents=True)
    site = dict(name="test", root=str(root), articles=str(blog), micro="",
                source="obsidian", notes=str(notes), assets=str(notes))
    (home / "config.json").write_text(json.dumps(dict(active="test", sites=[site])))
    (blog / "post.md").write_text("---\ntitle: Test\ndate: 2026-03-05\n---\n")
    for n, (page, name) in enumerate([
        ("hugo.toml", "first.png"), ("config/theme.yaml", "icon.png"),
        ("themes/sample/layouts/home.html", "blue sky.jpg"), ("content/about/index.md", "view.jpg"),
        ("layouts/home.html", "third.png"), ("assets/site.css", "site.png"),
    ]):
        (root / page).write_text('image: "/' + name.replace(" ", "%20") + '"')
        (blog / name).write_bytes(b"other" + bytes([n]))
    (notes / "source.png").write_bytes(b"shared")
    (notes / "source2.png").write_bytes(b"shared")
    (blog / "shared.png").write_bytes(b"shared")
    target = blog / "sample.png"
    subprocess.run(["magick", "-size", "60x40", "gradient:red-blue", str(target)], check=True)
    original = target.read_bytes()
    before = {p: p.read_bytes() for p in base.rglob("*") if p.is_file() and p != target}
    try:
        tm("new-session", "-d", "-x", "124", "-y", "27", "-s", "test",
           "env", "-u", "NO_COLOR", "TERM=xterm-256color", "COLORTERM=truecolor",
           f"SKJALD_HOME={home}", f"HOME={base}", str(EXE))
        expect("Latest by date")
        send("I")
        screen = expect("1 candidate", "1 shared protected", "Shared: 1", "Obsidian: 1", "sample.png")
        assert screen.count("No reference") == 1
        send("Space")
        expect("sample.png", "▀")
        send("x")
        expect("Type MOVE")
        send("Escape")
        expect("x quarantine")
        assert target.read_bytes() == original
        send("x")
        expect("Type MOVE")
        target.write_bytes(b"new")
        send("MOVE", "Enter")
        expect("Source changed")
        assert target.read_bytes() == b"new"
        target.write_bytes(original)
        send("Q")
        expect("x quarantine")
        send("x")
        expect("Type MOVE")
        config = root / "config/added.toml"
        config.write_text('image = "sample.png"')
        send("MOVE", "Enter")
        expect("References or files changed")
        assert target.read_bytes() == original
        config.unlink()
        send("Q")
        expect("x quarantine")
        send("x", "MOVE", "Enter")
        expect("Quarantined", "1 image")
        stored, = home.glob("quarantine-*/*.png")
        assert not target.exists() and stored.read_bytes() == original
        assert not stored.parent.stat().st_mode & 0o077
        receipt, = stored.parent.glob("*.json")
        assert receipt.stat().st_mode & 0o777 == 0o600
        send("Space")
        expect("sample.png", "▀")
        target.write_bytes(b"collision")
        send("r", "RESTORE", "Enter")
        expect("destination exists")
        assert target.read_bytes() == b"collision" and stored.read_bytes() == original
        target.unlink()
        send("r", "RESTORE", "Enter")
        expect("Restored to original location")
        assert target.read_bytes() == original and not stored.exists()
        send("Q")
        expect("x quarantine")
        send("x", "MOVE", "Enter")
        expect("Quarantined")
        send("D", *"delete", "Enter")
        expect("Type DELETE")
        assert stored.exists()
        send("Escape")
        expect("D delete permanently")
        config.write_text('image = "sample.png"')
        send("D", *"DELETE", "Enter")
        expect("Check references before deletion")
        assert stored.read_bytes() == original
        config.unlink()
        send("D", *"DELETE", "Enter")
        expect("Permanently removed")
        assert not target.exists() and not stored.exists()
        assert all(p.read_bytes() == data for p, data in before.items())
        print("OK: audit sources, protected copies, preview, stale data, quarantine, restore, collision and deletion")
    finally:
        tm("kill-server")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-quarantine-") as directory:
        check(Path(directory))
