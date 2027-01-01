"""Isolated repair, approval, history, media and dashboard checks."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time


EXE = Path(__file__).resolve().parents[1] / "skjald"


def check(base):
    root = base / "web"
    blog = root / "content/blog"
    home = base / "home"
    home.mkdir()
    editor = base / "editor"
    editor.write_text('#!/bin/sh\nsed -i.bak "s/Raspberry Pi/Edited Pi/" "$1"\n')
    editor.chmod(0o700)
    site = dict(name="demo", root=str(root), articles=str(blog), micro="", editor=[str(editor)],
                article_fields=[dict(key="group", value="news"), dict(key="category", required=True)])
    (home / "config.json").write_text(json.dumps(dict(active="demo", sites=[site])))
    env = dict(os.environ, SKJALD_HOME=str(home))

    def cli(*args, expected=0):
        run = subprocess.run([EXE, *args], env=env, text=True, capture_output=True, timeout=12)
        assert run.returncode == expected, (args, run)
        return run.stdout + run.stderr

    def token(*args):
        preview = cli("fix", *args, "--dry-run")
        match = re.search(r"--approve ([a-f0-9]{64})", preview)
        assert match, preview
        return match[1]

    def apply(*args):
        return cli("fix", *args, "--apply", "--approve", token(*args))

    def bundle(name, text):
        path = blog / name / "index.md"
        path.parent.mkdir(parents=True)
        path.write_bytes(text)
        return path

    pi = bundle("raspberry-pi", b"Keep this exact body.\r\n")
    blank = bundle("2026-11-30", b"")
    pi.chmod(0o600)
    original = pi.read_bytes()
    assert "2 finding" in cli("warnings")
    stale = token("--all")
    assert pi.read_bytes() == original and blank.stat().st_size == 0
    assert len(list(home.iterdir())) == 1
    cli("fix", "--all", "--apply", expected=1)
    pi.write_text("external edit")
    cli("fix", "--all", "--apply", "--approve", stale, expected=1)
    assert not blank.read_bytes()
    pi.write_bytes(original)
    # Legacy installations may have pre-existing readable directories.
    home.chmod(0o755)
    (home / "backups").mkdir(mode=0o755)
    (home / "backups").chmod(0o755)
    assert "Warning: check SKJALD_HOME permissions" in apply("--all")
    assert home.stat().st_mode & 0o777 == 0o755
    assert (home / "backups").stat().st_mode & 0o777 == 0o755
    backups = list((home / "backups").glob("repair-*.md"))
    assert len(backups) == 2 and all(b.stat().st_mode & 0o777 == 0o600 for b in backups)
    assert next(home.glob("repairs-*.json")).stat().st_mode & 0o777 == 0o600
    assert "0 finding" in cli("warnings")
    assert pi.read_bytes().endswith(original) and pi.stat().st_mode & 0o777 == 0o600
    assert "draft: true" in pi.read_text() and "date: 2026-11-30" in blank.read_text()
    assert "Backup:" in cli("fix", "--history")
    changed = pi.read_bytes()
    pi.write_text("external edit")
    assert "Undo stopped" in cli("fix", "--undo", expected=1)
    pi.write_bytes(changed)
    apply("--undo")
    assert pi.read_bytes() == original and not blank.read_bytes()
    apply("raspberry-pi", "--ignore")
    assert "1 finding" in cli("warnings")
    apply("--undo")
    assert "2 finding" in cli("warnings")
    print("OK: dry-run, stale approval, batch repair, permissions, history, undo, ignore")

    damaged = bundle("invalid", b"---\ntitle: [\n---\n")
    cli("fix", "invalid", "--ignore", expected=1)
    assert "Invalid YAML" in cli("warnings")
    asset = blog / "sky.png"
    subprocess.run(["magick", "-size", "20x20", "xc:red", str(asset)], check=True)
    photo = bundle("photo", b"---\ntitle: Photo\ndate: 2025-01-02\nimage: missing.jpg\n---\nBody\n")
    apply("photo", "--image", str(asset))
    assert "missing.jpg" not in photo.read_text() and next(photo.parent.glob("*.webp")).is_file()
    apply("--undo")
    assert "missing.jpg" in photo.read_text() and asset.is_file()
    assert damaged.read_text() == "---\ntitle: [\n---\n"
    print("OK: invalid metadata refusal, replacement image, Markdown undo")

    def tm(*args):
        return subprocess.check_output(["tmux", "-L", f"fix-{os.getpid()}", "-f", "/dev/null", *args], text=True)

    def expect(text):
        for _ in range(100):
            screen = tm("capture-pane", "-pt", "test")
            if text in screen:
                return
            time.sleep(0.04)
        raise AssertionError((text, screen))

    def send(*keys):
        tm("send-keys", "-t", "test", *keys)

    try:
        tm("new-session", "-d", "-x", "114", "-y", "28", "-s", "test", "env", f"SKJALD_HOME={home}", str(EXE))
        expect("Latest by date")
        assert "micro" not in tm("capture-pane", "-pt", "test").lower()
        send("m", "n")
        expect("New article")
        send("News", "Enter")
        expect("Required field: category")
        send("EVENT", "Enter")
        expect("Review article")
        expect("category: EVENT")
        send("Enter")
        expect("Draft created")
        news = (blog / "news/index.md").read_text()
        assert 'group: "news"' in news and 'category: "EVENT"' in news and "draft: true" in news
        print("OK: article-only dashboard and required site-specific draft fields")
        send("W", "/", "raspberry", "Enter", "f")
        expect("Review fixes")
        expect("Raspberry Pi")
        send("Escape")
        expect("Suggested fix")
        assert pi.read_bytes() == original
        send("/", "raspberry", "Enter", "f")
        expect("Review fixes")
        send("e")
        expect("Edited Pi")
        assert pi.read_bytes() == original
        send("y")
        expect("Completed")
        assert "Edited Pi" in pi.read_text()
        send("u")
        expect("Review undo")
        send("y")
        expect("Completed")
        assert pi.read_bytes() == original
        send("/", "photo", "Enter", "f")
        expect("choose replacement")
        send("/", "sky", "Enter", "Enter")
        expect("Review fixes")
        send("y")
        expect("Completed")
        assert "missing.jpg" not in photo.read_text()
        print("OK: TUI cancel, edit temporary proposal, confirm, undo and media picker")
    finally:
        subprocess.run(["tmux", "-L", f"fix-{os.getpid()}", "kill-server"], stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-repairs-") as directory:
        check(Path(directory))
