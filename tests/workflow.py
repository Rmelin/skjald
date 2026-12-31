"""Exercise the daily workflow with isolated settings and fictional sites."""
import json
import os
from pathlib import Path
import tempfile

from preview import EXE, expect, send, tm


def check(base):
    sites = []
    for name in ("Journal", "News"):
        root = base / name
        posts = root / "content/posts"
        posts.mkdir(parents=True)
        sites.append(dict(name=name, root=str(root), articles=str(posts), micro=""))
    home = base / "settings"
    home.mkdir()
    config = home / "config.json"
    config.write_text(json.dumps(dict(active="Journal", sites=sites)))
    folder = Path(sites[0]["articles"])
    post = folder / "first.md"
    raw = (b'---\r\ntitle: First\r\ndate: 2026-03-05\r\nslug: first\r\nauthor: Anne\r\n'
           b'tags: [Art, Sea]\r\ncategories: ["Field notes"]\r\ndraft: true\r\n'
           b'image: coast.png\r\nextra: 17 # keep\r\n---\r\nBody ![](coast.png)\r\n')
    post.write_bytes(raw)
    (folder / "second.md").write_text("---\ntitle: Second\ndate: 2026-03-04\n---\n")
    (folder / "coast.png").write_bytes(b"fixture")
    (folder / "copy.jpg").write_bytes(b"fixture")
    (folder / "other.jpg").write_bytes(b"another")
    before = {p: p.read_bytes() for p in folder.iterdir()}
    try:
        tm("new-session", "-d", "-x", "118", "-y", "27", "-s", "test",
           "env", f"HOME={base}", f"SKJALD_HOME={home}", str(EXE))
        expect("Latest by date", "First")
        send("l", "x")
        expect("Move to Trash?", "Markdown only", "first.md")
        send("Enter")
        expect("Type TRASH")
        send("Escape")
        expect("Latest by date")
        assert post.read_bytes() == raw
        send("x")
        expect("Type TRASH")
        post.write_bytes(raw + b"External edit")
        send("TRASH", "Enter")
        expect("Post or bundle changed")
        assert post.read_bytes() == raw + b"External edit"
        post.write_bytes(raw)
        send("r")
        expect("Latest by date", "First")
        send("I")
        audit = expect("Image audit", "1 duplicate", "2 unreferenced", "1 post with empty alt",
                       "No reference · content/posts/other.jpg")
        assert "No reference · content/posts/coast.png" not in audit
        send("Escape")
        expect("Latest by date")
        send("l", "j", "*")
        expect("Added to favorites", "★ Second")
        assert (home / "favorites.json").stat().st_mode & 0o077 == 0
        send("z")
        assert "First" not in expect("Favorites  ·  1", "★ Second")
        send("z", "j", "a")
        expect("Edit metadata", "title: First", "Art, Sea")
        send("C-u", "New title", "Enter")
        expect("Review metadata", "New title")
        assert post.read_bytes() == raw
        send("Escape")
        expect("Latest by date")
        assert post.read_bytes() == raw
        send("a")
        expect("Edit metadata")
        send("C-u", "New title", "Tab", "Tab", "Tab", "C-u", "Sky, Lake", "Enter")
        expect("Review metadata", "New title", "Sky")
        send("y")
        expect("Metadata saved", "New title")
        updated = raw.replace(b"title: First", b'title: "New title"').replace(b"[Art, Sea]", b'["Sky","Lake"]')
        assert post.read_bytes() == updated, post.read_bytes()
        assert any(p.read_bytes() == raw for p in (home / "backups").glob("repair-*.md"))
        send("W", "u")
        expect("Review undo")
        send("y")
        expect("Completed")
        assert post.read_bytes() == raw
        send("z")
        expect("★ Second")
        send("z", "j", "a")
        expect("Edit metadata", "First")
        send("C-u", "Rejected", "Enter")
        expect("Review metadata")
        post.write_bytes(raw + b"External edit")
        send("y")
        expect("Unsafe or changed file")
        assert post.read_bytes() == raw + b"External edit"
        post.write_bytes(raw)
        send("s", "j", "*")
        expect("Added to favorites", "★ News")
        send("B")
        expect("All sites", "2 sites · 2 posts · 1 draft", "★ News", "Journal")
        send("Up", "Enter")
        expect("Latest by date", "News", "No matching posts")
        assert json.loads(config.read_text())["active"] == "News"
        assert before == {p: p.read_bytes() for p in folder.iterdir()}
        print("OK: metadata approval, backup, undo, stale edit, favorites, site overview and image audit")
    finally:
        tm("kill-server")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-workflow-") as directory:
        check(Path(directory))
