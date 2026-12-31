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
    assert f"Source: {version}" in (ROOT / "README.md").read_text()
    assert f">{version}<" in (ROOT / "docs/version.svg").read_text()
    assert not home.exists()
    cli("init")
    assert home.stat().st_mode & 0o077 == 0
    site = base / "sample site"
    news = site / "content/news"
    news.mkdir(parents=True)
    cli("site", "add", "demo", site, news)
    saved = (home / "config.json").read_bytes()
    assert (home / "config.json").stat().st_mode & 0o077 == 0
    assert json.loads(saved)["sites"][0]["micro"] == ""
    cli("init")
    assert (home / "config.json").read_bytes() == saved
    cli("new", "First article")
    assert "First article" in cli("list", "--drafts")
    assert not cli("list", "--micro")
    data = json.loads(saved)
    data["sites"][0]["article_fields"] = [
        {"key": "group", "value": "news"},
        {"key": "category", "required": True},
    ]
    (home / "config.json").write_text(json.dumps(data))
    for flags in ([], ["--field", "draft=false"], ["--field", "category=one", "--field", "category=two"],
                  ["--field", "category=test\ndraft: false"]):
        run = subprocess.run([exe, "new", "Blocked", *flags], cwd=base, env=env, capture_output=True, timeout=15)
        assert run.returncode == 1 and not (news / "blocked").exists(), run
    cli("new", "Event", "--field", "category=OPEN DAY")
    text = (news / "event/index.md").read_text()
    assert 'group: "news"' in text and 'category: "OPEN DAY"' in text and 'draft: true' in text
    result = cli("search", 'category:"Open Day" status:draft')
    assert "Event" in result and "First article" not in result
    cli("new", "Travel", "--field", "category=a=b", "--field", "group=journal")
    text = (news / "travel/index.md").read_text()
    assert 'group: "journal"' in text and 'category: "a=b"' in text
    cli("site", "use", "demo")
    assert json.loads((home / "config.json").read_text())["sites"][0]["article_fields"][1]["required"]
    print(f"OK: standalone skjald {version}, isolated config and draft creation")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-install-") as tmp:
        check(Path(tmp))
