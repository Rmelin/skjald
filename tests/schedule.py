"""Exercise scheduling with local files, a controlled Hugo clock and a pseudo-terminal."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from preview import EXE, tm, expect, send


def check(base):
    root = base / "site"
    blog = root / "content/blog"
    micro = root / "content/micro"
    blog.mkdir(parents=True)
    micro.mkdir()
    (root / "layouts").mkdir()
    (root / "layouts/index.html").write_text("Home: {{ range site.RegularPages }}{{ .Title }}{{ end }}")
    (root / "hugo.toml").write_text('timeZone = "Europe/Copenhagen"\n')
    site = dict(name="test", root=str(root), articles=str(blog), micro=str(micro))
    (base / "config.json").write_text(json.dumps(dict(active="test", sites=[site])))
    (base / "config.json").chmod(0o600)
    env = dict(os.environ, SKJALD_HOME=str(base))
    post = blog / "sample.md"
    raw = b"---\r\ntitle: Sample\r\ndate: 2020-03-04\r\ndraft: true\r\nextra: 3 # keep\r\n---\r\nBody"
    post.write_bytes(raw)

    def cli(*args, expected=0):
        run = subprocess.run([EXE, *args], env=env, capture_output=True, text=True, timeout=10)
        assert run.returncode == expected, run
        return run.stdout + run.stderr

    def apply(*args):
        preview = cli(*args)
        key = re.search(r"--approve ([0-9a-f]{64})", preview)
        assert key, preview
        cli(*args, "--apply", "--approve", key[1])

    def visible(at):
        subprocess.run(["hugo", "--source", root, "--clock", at, "--quiet"], check=True, timeout=10)
        return "Sample" in (root / "public/index.html").read_text()

    for bad in ["2030-03-31 02:30", "2030-10-27 02:30", "2020-01-01"]:
        cli("schedule", "set", "Sample", bad, expected=1)
    assert "+01:00" in cli("schedule", "set", "Sample", "2030-10-27T02:30:00+01:00")
    args = ("schedule", "set", "Sample", "2030-07-01 09:00")
    key = cli(*args).split("--approve ")[1].strip()
    assert post.read_bytes() == raw
    post.write_bytes(raw + b" edit")
    cli(*args, "--apply", "--approve", key, expected=1)
    post.write_bytes(raw)
    apply(*args)
    assert "09:00:00+02:00" in post.read_text() and "draft: false" in post.read_text()
    apply("schedule", "set", "Sample", "2030-07-02 09:00")
    cli("schedule", "expire", "Sample", "2030-07-02 08:00", expected=1)
    apply("schedule", "expire", "Sample", "2030-07-03 10:00")
    assert "Scheduled" in cli("schedule", "list") and "Expires" in cli("schedule", "list")
    snapshot = {p: p.read_bytes() for p in base.rglob("*") if p.is_file()}
    stats = cli("stats", "2030")
    assert "Scheduled 1" in stats and "2030 · 0 posts" in stats and "Upcoming · 2" in stats
    assert "2030-07-02 09:00  Publish  Sample" in stats
    cli("stats", "bad", expected=1)
    cli("stats", "--apply", expected=1)
    assert snapshot == {p: p.read_bytes() for p in base.rglob("*") if p.is_file()}
    print("OK: read-only statistics, year selection and upcoming events")
    assert not visible("2030-07-02T06:59:00Z")
    assert visible("2030-07-02T07:01:00Z")
    assert not visible("2030-07-03T08:01:00Z")
    apply("schedule", "clear", "Sample")
    apply("schedule", "cancel", "Sample")
    assert post.read_bytes() == raw
    apply("fix", "--undo")
    assert "draft: false" in post.read_text()
    apply("schedule", "cancel", "Sample")
    print("OK: Copenhagen DST, stale preview, schedule, move, expiry, Hugo clock, cancel and undo")
    try:
        tm("new-session", "-d", "-x", "114", "-y", "27", "-s", "test", "env", f"SKJALD_HOME={base}", str(EXE))
        expect("Latest by date")
        send("C")
        expect("Mo  Tu", "Europe/Copenhagen")
        send("D", "S")
        expect("Schedule · set")
        send("Tab", "2031-02-01 10:15", "Enter")
        expect("Review schedule", "draft: false")
        assert post.read_bytes() == raw
        send("y")
        expect("February 2031", "10:15 Scheduled", "Sample")
        send("m")
        expect("New micropost", "2031-02-01 09:00")
        send("Hello", "Enter", "Enter")
        expect("2 events", "Draft created")
        assert "publishDate:" in next(micro.rglob("*.md")).read_text()
        send("Tab", "U", "Enter")
        expect("Review schedule")
        send("Escape")
        expect("February 2031")
        assert "draft: false" in post.read_text()
        print("OK: terminal calendar, draft picker, date input, review, micropost, multiple events and cancel")
    finally:
        subprocess.run(["tmux", "-L", f"preview-{os.getpid()}", "kill-server"], stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-calendar-") as directory:
        check(Path(directory))
