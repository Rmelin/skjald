"""Exercise both sync directions using only a temporary Hugo tree and vault."""
import json
import os
from pathlib import Path
import subprocess
import tempfile


EXE = Path(__file__).resolve().parents[1] / "skjald"


def check(base):
    blog, vault, home = base / "site/content/blog", base / "notes", base / "config"
    for folder in (blog, vault, home):
        folder.mkdir(parents=True)
    home.chmod(0o700)
    site = dict(name="test", root=str(base / "site"), articles=str(blog), micro="",
                source="obsidian", notes=str(vault), image_format="original")
    (home / "config.json").write_text(json.dumps(dict(active="test", sites=[site])))
    (home / "config.json").chmod(0o600)
    env = dict(os.environ, SKJALD_HOME=str(home))

    def cli(*args, expected=0):
        result = subprocess.run([EXE, *args], env=env, text=True, capture_output=True, timeout=15)
        assert result.returncode == expected, (args, result)
        return result.stdout + result.stderr

    src = vault / "Øen.md"
    dst = blog / "oeen/index.md"
    image = vault / "photo.jpg"
    image.write_bytes(b"first")
    src.write_text("A note\n![[photo.jpg]]\n")
    cmd = ["sync", src.name]

    def preview(*options):
        text = cli(*cmd, *options)
        assert "=== SOURCE ===" in text and "=== HUGO ===" in text, text
        token = text.split("--approve ")[-1].strip()
        assert len(token) == 64, text
        return ["--apply", "--approve", token]

    cli(*cmd, "--dry-run")
    assert not dst.exists() and not (home / "sync").exists()
    cli(*cmd, "--apply")
    assert (home / "sync").stat().st_mode & 0o777 == 0o700
    assert next((home / "sync").glob("*.json")).stat().st_mode & 0o777 == 0o600
    assert cli("sync").splitlines()[1].startswith("clean"), cli("sync")
    original = dst.read_bytes()
    image.write_bytes(b"second")
    assert "source\t" in cli("sync")
    stale = preview()
    dst.write_text(dst.read_text() + "Hugo edit")
    dst.chmod(0o600)
    assert "conflict\t" in cli("sync")
    cli(*cmd, *stale, expected=1)
    cli(*cmd, "--apply", expected=1)
    assert dst.read_text().endswith("Hugo edit")
    approved = preview()
    cli(*cmd, "--reverse", *approved, expected=1)
    cli(*cmd, *approved)
    assert dst.stat().st_mode & 0o777 == 0o600
    assert (home / "backups" / (approved[-1] + ".md")).read_bytes() == original + b"Hugo edit"
    assert (home / "backups" / (approved[-1] + ".md")).stat().st_mode & 0o777 == 0o600
    assert (dst.parent / "1-photo.jpg").read_bytes() == b"first"
    assert next(dst.parent.glob("skjald-*.jpg")).read_bytes() == b"second"
    assert "clean\t" in cli("sync")
    dst.write_text(dst.read_text().replace("draft: true", "draft: false") + "Hugo version")
    assert "hugo\t" in cli("sync")
    old = src.read_bytes()
    approval = preview("--reverse")
    cli(*cmd, "--reverse", *approval)
    assert src.read_text().endswith("Hugo version") and "draft: false" in src.read_text()
    assert next(vault.glob("skjald-*.jpg")).read_bytes() == b"second"
    assert (home / "backups" / (approval[-1] + ".md")).read_bytes() == old
    assert "clean\t" in cli("sync")
    assert len(cli("media", "JPG").splitlines()) == 4
    src.write_text("Keep this")
    pair = src.read_bytes(), dst.read_bytes()
    cli(*cmd, "--link", *preview("--link"))
    assert pair == (src.read_bytes(), dst.read_bytes()) and "clean\t" in cli("sync")
    dst.unlink()
    dst.symlink_to(src)
    cli(*cmd, "--apply", expected=1)
    assert src.read_text() == "Keep this"
    print("OK: conflict, stale approval, backups, images, reverse, link, media, symlink refusal")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-sync-") as directory:
        check(Path(directory))
