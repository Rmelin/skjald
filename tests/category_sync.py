"""Verify category-only writes across a disposable Hugo bundle and note."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

from preview import EXE, expect, send, tm


def check(base):
    root = base / "demo"
    blog = root / "content/posts"
    home = base / "config"
    notes = base / "notes"
    for folder in (blog / "guide", home, notes):
        folder.mkdir(parents=True)
    site = dict(name="demo", root=str(root), articles=str(blog), micro="",
                source="obsidian", notes=str(notes))
    config = home / "config.json"
    config.write_text(json.dumps(dict(active="demo", sites=[site])))
    hugo = blog / "guide/index.md"
    note = notes / "guide.md"
    header = "---\ntitle: Guide\nslug: guide\ndate: 2026-03-12\nlastmod:\n"
    old = header + "categories:\n  - Python\n  - Code\ntags:\n  - Python\n---\n"
    original = (old + "Vault [[Link]]\n").replace("\n", "\r\n").encode()
    article = (old + "Rendered [Link](/link)\n").encode()
    note.write_bytes(original)
    hugo.write_bytes(article)
    note.chmod(0o600)
    env = dict(os.environ, HOME=str(base), SKJALD_HOME=str(home))

    def cli(*args):
        return subprocess.check_output([EXE, *args], env=env, text=True)

    command = ["sync", "guide.md", "--link"]
    token = cli(*command).split("--approve ")[-1].strip()
    cli(*command, "--apply", "--approve", token)
    assert "clean\t" in cli("sync")

    def add():
        send("c", "A", "n", "Software", "Enter", "Enter")

    def undo():
        send("W", "u")
        expect("Review undo")
        send("y")
        expect("Completed")

    try:
        tm("new-session", "-d", "-x", "124", "-y", "35", "-s", "test",
           "env", f"HOME={base}", f"SKJALD_HOME={home}", str(EXE))
        expect("Latest by date")
        add()
        expect("Save categories to", "Hugo and Obsidian", "Hugo only")
        send("h")
        expect("Save: Hugo only")
        send("Escape")
        expect("Latest by date")
        add()
        expect("Save categories to")
        send("b")
        expect("Save: Hugo and Obsidian", "guide/index.md", "Obsidian · guide.md", "Software")
        note.write_bytes(original + b"External edit")
        send("y")
        expect("Post or note changed")
        assert hugo.read_bytes() == article and note.read_bytes() == original + b"External edit"
        note.write_bytes(original)
        send("E")
        expect("Edit site")
        send("Up", "Right")
        expect("Category sync", "Hugo and Obsidian")
        send("Enter")
        expect("Review settings")
        send("y")
        expect("Site saved")
        assert json.loads(config.read_text())["sites"][0]["category_sync"] == "both"
        add()
        expect("Save: Hugo and Obsidian", "Software")
        send("y")
        expect("Saved 2 files")
        updated = original.replace(b"- Code", b"- Code\r\n  - Software")
        assert note.read_bytes() == updated
        assert hugo.read_bytes() == article.replace(b"- Code", b"- Code\n  - Software")
        assert note.stat().st_mode & 0o777 == 0o600
        backups = {p.read_bytes() for p in (home / "backups").glob("repair-*.md")}
        assert {article, original} <= backups
        assert "clean\t" in cli("sync")
        undo()
        assert note.read_bytes() == original and hugo.read_bytes() == article
        assert "clean\t" in cli("sync")
        inline = (header + 'categories: ["Python","Code","docs","Software"]\n---\nHugo\n').encode()
        hugo.write_bytes(inline)
        send("r")
        expect("Latest by date")
        send("c", "A", "n", "Other", "Enter", "Enter")
        expect("Conflict:")
        assert hugo.read_bytes() == inline and note.read_bytes() == original
        send("c", "A", "b", "G", "Space", "Enter")
        expect("Save: Obsidian only", "Software")
        send("y")
        expect("Saved 1 file")
        assert note.read_bytes() == updated and hugo.read_bytes() == inline
        undo()
        assert note.read_bytes() == original and hugo.read_bytes() == inline
        send("c", "A", "b", "G", "Space", "Enter")
        expect("Save: Obsidian only")
        (notes / "guide!.md").write_bytes(original)
        send("y")
        expect("Note pairing changed")
        assert note.read_bytes() == original
        (notes / "guide!.md").unlink()
        note.rename(base / "outside.md")
        note.symlink_to(base / "outside.md")
        send("c", "A", "b", "G", "Space", "Enter")
        expect("No unique note")
        assert (base / "outside.md").read_bytes() == original
        print("OK: destination choice, conflict checks, paired save, backups, undo, styles and selective copy")
    finally:
        tm("kill-server")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-pair-") as directory:
        check(Path(directory))
