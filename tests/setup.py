"""First run, edits, concurrent updates and cancellation in an isolated tmux session."""
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile

import preview
from preview import EXE, tm, expect, send


def check(base):
    home = base / "private" / "settings"
    config = home / "config.json"
    site = base / "news site"
    blog = base / "blog"
    vault = base / "vault"
    for folder in (site / "content/nyheder", site / "content/about",
                   blog / "content/danish/blog", blog / "content/danish/microposts", vault):
        folder.mkdir(parents=True)
    for root in (site, blog):
        (root / "hugo.toml").write_text('title = "Test"\n')
    before = {p: p.read_bytes() for p in base.rglob("*") if p.is_file()}

    generation = 0

    def start(*args):
        nonlocal generation
        # A previous tmux server may still be shutting down after kill-server.
        generation += 1
        preview.SOCKET = f"setup-{os.getpid()}-{generation}"
        wrapper = ('import subprocess,sys; p=subprocess.run(sys.argv[1:]); '
                   'print("Ended:",p.returncode);input()')
        tm("new-session", "-d", "-x", "114", "-y", "25", "-s", "test",
           "env", f"SKJALD_HOME={home}", f"HOME={base}", sys.executable, "-c", wrapper, str(EXE), *args)

    def stop():
        subprocess.run(["tmux", "-L", preview.SOCKET, "kill-server"], stderr=subprocess.DEVNULL)

    try:
        start()
        expect("Welcome to skjald")
        send("C-l")
        expect("Velkommen til skjald", "Hugo-mappe", "Ctrl+L English")
        send("Escape")
        expect("Ended: 0")
        assert not home.exists()
        stop()
        home.mkdir(parents=True)
        prefs = home / "appearance.json"
        prefs.write_text('{"theme":"nord","icons":false}')
        env = dict(os.environ, SKJALD_HOME=str(home))
        def cli(*args):
            return subprocess.check_output([EXE, *args], env=env, text=True)
        assert "Choose Danish" in cli("--help")
        assert "Sprog: Dansk" in cli("language", "da")
        assert "Vælg dansk" in cli("--help")
        assert json.loads(prefs.read_text()) == dict(theme="nord", icons=False, language="da")
        assert prefs.stat().st_mode & 0o777 == 0o600
        assert "Language: English" in cli("language", "en")
        start()
        expect("Welcome to skjald")
        send("C-l")
        expect("Velkommen til skjald")
        send("News", "Tab", "~/news site", "Enter")
        expect("Mapper fundet", "content/nyheder")
        send("Enter")
        expect("Gennemgå indstillinger")
        send("y")
        expect("Hjemmeside gemt", "Kategorier", "Indstillinger")
        assert json.loads(prefs.read_text())["language"] == "da"
        tm("resize-window", "-t", "test", "-x", "42", "-y", "12")
        expect("Overblik", "kladder")
        tm("resize-window", "-t", "test", "-x", "114", "-y", "25")
        expect("Indstillinger")
        send("C-p", "indstil", "Enter")
        expect("Sprog", "Dansk")
        send("j", "j", "Enter")
        expect("Language", "English")
        send("q")
        expect("Ended: 0")
        assert json.loads(prefs.read_text())["language"] == "en"
        stop()
        shutil.rmtree(home)
        start()
        expect("Welcome to skjald")
        send("News", "Tab", "~/news site", "Enter")
        expect("Detected folders", "content/nyheder", "(disabled)")
        send("Tab", "Tab", "Right", "Tab", "C-u", "UTC", "Tab", "Right", "Tab", "~/vault")
        expect("markdown", "UTC", "nvim")
        send("PageDown")
        expect("Images & draft fields")
        send("Tab", "Tab", "C-u", "110", "Enter")
        expect("Quality must be")
        send("C-u", "81", "Tab", "Tab", "Tab", "group=news; category!", "Enter")
        expect("Review settings", "group=news; category!")
        assert not config.exists()
        send("Escape")
        expect("Images & draft fields")
        send("Enter")
        expect("Review settings")
        send("y")
        expect("Site saved")
        raw = config.read_bytes()
        first = json.loads(raw)["sites"][0]
        assert first["root"] == str(site) and first["micro"] == "" and first["timezone"] == "UTC"
        assert first["source"] == "markdown" and first["notes"] == str(vault)
        assert first["editor"] == ["nvim"] and first["image_quality"] == 81
        assert first["article_fields"][1]["required"] and first["publishing"]["method"] == "none"
        assert not config.stat().st_mode & 0o077
        send("A")
        expect("Add site")
        send("News", "Tab", str(blog), "Enter")
        expect("Detected folders", "danish/blog", "danish/microposts")
        send("Enter")
        expect("site name is taken")
        send("C-u", "Blog", "Enter")
        expect("Review settings")
        send("y")
        expect("Site saved", "Microposts")
        data = json.loads(config.read_bytes())
        assert data["active"] == "Blog" and data["sites"][0] == first
        assert data["sites"][1]["micro"] == str(blog / "content/danish/microposts")
        backup, = (home / "backups").glob("config-*.json")
        assert backup.read_bytes() == raw and not backup.stat().st_mode & 0o077
        send("E")
        expect("Edit site")
        send("PageDown", "PageDown", "Tab", "Tab", "Right", "Enter")
        expect("Git writes require")
        send("main", "Enter")
        expect("Review settings", "Commit: false -> true")
        data["sites"][1]["author"] = "External edit"
        external = json.dumps(data).encode()
        config.write_bytes(external)
        send("y")
        expect("Settings changed")
        assert config.read_bytes() == external
        send("q")
        expect("Ended: 0")
        stop()
        start("setup")
        expect("Edit site")
        send("PageUp", "PageUp")
        expect("Deployment")
        send("Right", "Enter")
        expect("Local deployment requires")
        send("Escape")
        expect("Ended: 0")
        assert config.read_bytes() == external
        stop()
        start("setup")
        expect("Edit site")
        send("Tab", "Tab", "Tab", "C-u", "Enter")
        expect("Review settings", "Microposts:", "(empty)")
        send("y")
        expect("Ended: 0")
        data["sites"][1]["micro"] = ""
        assert json.loads(config.read_bytes()) == data
        assert external in [p.read_bytes() for p in (home / "backups").glob("config-*.json")]
        stop()
        config.write_text("invalid")
        start()
        expect("Invalid configuration", "Ended: 1")
        assert config.read_text() == "invalid"
        assert before == {p: p.read_bytes() for p in base.rglob("*") if p.is_file() and home not in p.parents}
        print("OK: setup, cancellation, detection, custom fields, backup, stale config, Git and target checks")
    finally:
        stop()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-setup-") as directory:
        check(Path(directory))
