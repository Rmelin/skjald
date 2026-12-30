"""Verify the standalone executable outside the checkout with an isolated home."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def check(base):
    version = re.search(r'version: "([^"]+)"', (ROOT / "package.blood").read_text())[1]
    exe = base / "bin/skjald"
    exe.parent.mkdir()
    shutil.copy2(ROOT / "skjald", exe)
    home = base / "settings"
    env = dict(os.environ, HOME=str(base), SKJALD_HOME=str(home))

    def cli(*args):
        return subprocess.check_output([exe, *args], env=env, cwd=base, text=True, timeout=15)

    assert cli("--version").strip() == f"skjald {version}"
    assert cli("--help").startswith(f"skjald {version} ")
    assert f"skjald {version} " in (ROOT / "README.md").read_text()
    assert not home.exists()
    cli("init")
    site = base / "sample site"
    news = site / "content/news"
    news.mkdir(parents=True)
    cli("site", "add", "demo", site, news)
    saved = (home / "config.json").read_bytes()
    assert json.loads(saved)["sites"][0]["micro"] == ""
    cli("init")
    assert (home / "config.json").read_bytes() == saved
    cli("new", "First article")
    assert "First article" in cli("list", "--drafts")
    assert not cli("list", "--micro")
    print(f"OK: standalone skjald {version}, isolated config and draft creation")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-install-") as tmp:
        check(Path(tmp))
