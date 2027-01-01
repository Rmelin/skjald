"""Use disposable Hugo posts to exercise taxonomy review, apply and undo."""
import json
from pathlib import Path
import tempfile

from preview import EXE, expect, send, tm


def check(base):
    root = base / "demo"
    blog = root / "content/posts"
    blog.mkdir(parents=True)
    site = dict(name="demo", root=str(root), articles=str(blog), micro="")
    config = base / "config.json"
    config.write_text(json.dumps(dict(active="demo", sites=[site])))
    one, two = blog / "one.md", blog / "two.md"
    one.write_bytes(b"---\r\ntitle: One\r\ntags: [Art, Sea]\r\ncategories: [Travel]\r\n---\r\nBody\r\n")
    two.write_text("---\ntitle: Two\ntags: [Art]\n---\nBody\n")
    before = [one.read_bytes(), two.read_bytes()]
    try:
        tm("new-session", "-d", "-x", "116", "-y", "27", "-s", "test",
           "env", f"HOME={base}", f"SKJALD_HOME={base}", str(EXE))
        expect("Latest by date")
        send("n", "Trip", "Tab", "Tab", "tra")
        expect("Travel · 1", "Tab insert")
        send("Tab")
        expect("Categories: Travel")
        send("Escape")
        expect("Latest by date")
        send("j", "j", "j")
        expect("Categories · 1", "Uncategorized · 1", "Enter to open")
        send("Enter")
        expect("Uncategorized · 1", "Travel · 1", "All posts · 2")
        send("?")
        expect("Categories · Help", "Quick categorization")
        send("?", "H")
        expect("Tagged without categories: 1", "Used once: 1")
        send("T")
        expect("All years", "50% · Travel")
        send("Escape")
        expect("All posts · 2")
        send("q")
        expect("Quick · 1/1", "Suggested: Travel", "art")
        send("s")
        expect("1 pending", "Category: Travel")
        send("Enter")
        expect("Review Quick assign", "1 change(s)")
        assert [one.read_bytes(), two.read_bytes()] == before
        send("Escape")
        expect("Quick · 1/1", "1 pending")
        send("0")
        expect("0 pending")
        send("1", "Enter")
        expect("Review Quick assign")
        send("y")
        expect("Saved 1 post")
        assert 'categories: ["Travel"]' in two.read_text()
        send("W", "u")
        expect("Review undo")
        send("y")
        expect("Completed")
        assert [one.read_bytes(), two.read_bytes()] == before
        send("c")
        expect("All posts · 2")
        send("j", "Tab", "Space", "a", "Space", "Enter")
        expect("Review Add", "Travel", "1 change(s)")
        send("Escape")
        expect("Latest by date")
        assert [one.read_bytes(), two.read_bytes()] == before
        send("c", "A", "n", "Photo", "Enter", "Enter")
        expect("Review Add", "2 change(s)")
        two.write_bytes(before[1] + b"edited")
        send("y")
        expect("Unsafe or changed")
        assert one.read_bytes() == before[0] and two.read_bytes().endswith(b"edited")
        two.write_bytes(before[1])
        send("r")
        expect("Latest by date")
        send("c", "A", "n", "Photo", "Enter", "Enter")
        expect("Review Add", "2 change(s)")
        send("y")
        expect("Saved 2 posts")
        assert one.read_bytes() == before[0].replace(b'[Travel]', b'["Travel","Photo"]')
        assert 'categories: ["Photo"]' in two.read_text()
        send("c", "G", "m", "Enter", "Photo", "Enter")
        expect("Review Rename / merge", "1 change(s)")
        send("y")
        expect("Saved 1 post")
        assert 'categories: ["Photo"]' in one.read_text()
        for _ in range(2):
            send("W", "u")
            expect("Review undo")
            send("y")
            expect("Completed")
        assert [one.read_bytes(), two.read_bytes()] == before
        send("K", "A", "v", "Space", "Enter")
        expect("Review Convert tags", "2 change(s)")
        send("y")
        expect("Saved 2 posts")
        assert 'tags: ["Sea"]' in one.read_text() and '["Travel","Art"]' in one.read_text()
        assert 'tags: []' in two.read_text() and 'categories: ["Art"]' in two.read_text()
        send("E")
        expect("Site & content")
        send("PageUp", "Tab", "Right", "Tab", "Right", "Tab", "Right", "Tab", "Travel", "Enter")
        expect("Review settings", "Default category", "Travel")
        send("y")
        expect("Site saved")
        assert json.loads(config.read_text())["sites"][0]["taxonomies"] == dict(
            categories=True, tags=False, multiple=False, required=True, default_category="Travel")
        send("n")
        assert "Tags:" not in expect("New article", "Categories: Travel")
        send("New", "Tab", ",Art", "Enter")
        expect("Only one category")
        print("OK: category hints, quick review, completion, health, statistics, stale batch, add, merge, undo, convert and settings")
    finally:
        tm("kill-server")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-tax-") as directory:
        check(Path(directory))
