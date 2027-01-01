"""Local-only publishing checks. Invoke with python3 tests/publishing.py after building."""

import json
import os
from pathlib import Path
import pty
import select
import subprocess
import tempfile
import time


EXE = Path(__file__).resolve().parents[1] / "skjald"


def interactive(env, action, approval, before_reply=None):
    master, slave = pty.openpty()
    proc = subprocess.Popen([EXE, action], stdin=slave, stdout=slave, stderr=slave, env=env)
    os.close(slave)
    output = b""
    replies = [approval] if isinstance(approval, str) else approval
    sent = 0
    deadline = time.monotonic() + 30
    try:
        while time.monotonic() < deadline:
            if select.select([master], [], [], 0.3)[0]:
                try:
                    chunk = os.read(master, 16384)
                except OSError:
                    break
                if not chunk:
                    break
                output += chunk
                if output.count(b"press Enter to cancel:") + output.count(b"Enter for at annullere:") > sent:
                    assert sent < len(replies), output.decode()
                    if before_reply and sent == len(replies) - 1:
                        before_reply()
                    os.write(master, (replies[sent] + "\n").encode())
                    sent += 1
            elif proc.poll() is not None:
                break
        status = proc.wait(timeout=2)
        assert sent == len(replies), output.decode()
        return status, output.decode()
    finally:
        os.close(master)
        if proc.poll() is None:
            proc.kill()
            proc.wait()


def check(base):
    site, target, home = base / "site", base / "destination", base / "config"
    blog = site / "content/blog"
    for folder in (blog, site / "layouts", target, home):
        folder.mkdir(parents=True)
    (site / "hugo.toml").write_text('baseURL = "https://example.invalid/"\n')
    (site / "layouts/home.html").write_text("<html>{{ range .Site.RegularPages }}{{ .Title }}{{ end }}</html>")
    (blog / "post.md").write_text("---\ntitle: Example\n---\nHello")
    (blog / "draft.md").write_text("---\ntitle: Hidden\ndraft: true\n---\nWork")
    env = dict(os.environ, HOME=str(base), SKJALD_HOME=str(home),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ALLOW_PROTOCOL="file", GIT_TERMINAL_PROMPT="0")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        env.pop(key, None)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=site, env=env, text=True, stderr=subprocess.PIPE).strip()

    def cli(*args, expected=0):
        proc = subprocess.run([EXE, *args], env=env, text=True, capture_output=True, timeout=30)
        assert proc.returncode == expected, (args, proc.stdout, proc.stderr)
        return proc.stdout + proc.stderr

    git("init", "-b", "main")
    git("config", "user.name", "Skjald Test")
    git("config", "user.email", "test@example.invalid")
    git("add", ".")
    git("commit", "-m", "Initial")
    git("init", "--bare", str(base / "remote.git"))
    git("remote", "add", "origin", str(base / "remote.git"))
    cli("init")
    cli("site", "add", "demo", str(site), str(blog))
    config = home / "config.json"
    data = json.loads(config.read_text())
    settings = dict(branch="main", commit=True, push=True, method="local", target=str(target))
    data["sites"][0]["publishing"] = settings

    def save():
        config.write_text(json.dumps(data))

    def last():
        return json.loads((home / "history.json").read_text())[0]

    save()
    cli("build")
    assert (home / "builds").stat().st_mode & 0o777 == 0o700
    assert (home / "history.json").stat().st_mode & 0o777 == 0o600
    html = (Path(last()["detail"]) / "index.html").read_text()
    assert "Example" in html and "Hidden" not in html, html
    before = git("rev-parse", "HEAD")
    (blog / "next.md").write_text("---\ntitle: Latest\n---\nTest")
    (site / "unrelated").write_text("leave this staged")
    git("add", "unrelated")
    draft = blog / "Øen test.md"
    draft.write_text("---\ntitle: Private\ndraft: true\n---\nPrivate test text")
    ignored = blog / "ignored.md"
    ignored.write_text(draft.read_text())
    (site / ".git/info/exclude").write_text("ignored.md\n")
    preview = cli("publish", "--dry-run")
    assert "Draft in Git commit: content/blog/Øen test.md" in preview, preview
    assert "Push can expose drafts" in preview and "Private test text" not in preview
    assert preview.count("Draft in Git commit:") == 1, preview
    assert last()["status"] == "dry-run" and not list(target.iterdir())
    assert git("rev-parse", "HEAD") == before
    cli("publish", expected=1)
    code, output = interactive(env, "publish", "publish demo")
    assert code == 2 and last()["status"] == "cancelled", output
    assert not list(target.iterdir()) and git("rev-parse", "HEAD") == before
    code, output = interactive(env, "publish", ["git demo", ""])
    assert code == 2 and last()["stage"] == "deployment approval", output
    assert output.index("Type 'git demo'") < output.index("Type 'deploy demo'")
    assert not list(target.iterdir()) and git("rev-parse", "HEAD") == before
    assert git("diff", "--cached", "--name-only") == "unrelated"
    assert not (base / "remote.git/refs/heads/main").exists()
    cli("language", "da")
    code, output = interactive(env, "publish", ["git demo", "git demo"])
    assert code == 2 and "Kladde i Git-commit: content/blog/Øen test.md" in output, output
    assert "Skriv 'deploy demo'" in output and git("rev-parse", "HEAD") == before
    cli("language", "en")
    draft.unlink()
    ignored.unlink()
    approvals = ["git demo", "deploy demo"]
    code, output = interactive(env, "publish", approvals,
                               lambda: (blog / "next.md").write_text("---\ntitle: Latest\n---\nEdited during review"))
    assert code == 1 and last()["stage"] == "recheck", output
    assert not list(target.iterdir()) and git("rev-parse", "HEAD") == before
    code, output = interactive(env, "publish", approvals, lambda: config.write_text(json.dumps(dict(active="", sites=[]))))
    assert code == 1 and last()["stage"] == "recheck", output
    assert not list(target.iterdir()) and git("rev-parse", "HEAD") == before
    save()
    code, output = interactive(env, "publish", approvals)
    assert code == 0 and last()["status"] == "success", output
    assert "Latest" in (target / "index.html").read_text()
    assert git("diff", "--cached", "--name-only") == "unrelated"
    assert git("log", "-1", "--name-only", "--format=") == "content/blog/next.md"
    assert git("rev-parse", "origin/main") == git("rev-parse", "HEAD")
    print("OK: private history, draft warnings, separate approvals, cancellation, stale settings, local push and upload")

    (target / "index.html").unlink()
    settings["branch"] = "other"
    save()
    cli("deploy", "--dry-run", expected=1)
    assert last()["stage"] == "Git check"
    settings.update(branch="main", required=["index.html", "missing.xml"])
    save()
    cli("publish", "--dry-run", expected=1)
    assert last()["stage"] == "output check"
    settings.update(required=["index.html"], remote="missing")
    save()
    code, output = interactive(env, "publish", approvals)
    assert code == 1 and last()["stage"] == "push" and not (target / "index.html").exists(), output
    code, output = interactive(env, "deploy", "deploy demo")
    assert code == 0 and (target / "index.html").exists(), output
    settings.update(method="none", remote="origin")
    save()
    code, output = interactive(env, "publish", "git demo")
    assert code == 0 and "Type 'deploy demo'" not in output, output
    # A local rsync receiver behind a test double for ssh. No socket or credentials.
    tools = base / "tools"
    tools.mkdir()
    ssh = tools / "ssh"
    ssh.write_text("""#!/bin/sh
set -eu
[ "$1" = "-p" ] && [ "$2" = "33" ] || exit 80
while [ "$1" != "test.invalid" ]; do shift; done
shift
[ "$1" = rsync ] && [ "$2" = --server ] || exit 81
cd "$HOME"
exec "$@"
""")
    ssh.chmod(0o755)
    env["PATH"] = str(tools) + os.pathsep + env["PATH"]
    settings.update(method="rsync", target="test.invalid:destination", port=33, delete=True)
    save()
    protected = target / ".well-known/acme-challenge/token"
    protected.parent.mkdir(parents=True)
    protected.write_text("keep")
    obsolete = target / "obsolete"
    obsolete.write_text("stale")
    cli("deploy", "--dry-run")
    assert obsolete.exists() and protected.exists()
    code, output = interactive(env, "deploy", "deploy demo")
    assert code == 0 and not obsolete.exists() and protected.read_text() == "keep", output
    print("OK: simulated SSH on port 33, dry-run, deletion and ACME protection")
    settings.update(method="script", script=["/usr/bin/false"])
    save()
    cli("deploy", "--dry-run")
    code, output = interactive(env, "deploy", "deploy demo")
    assert code == 1 and last()["status"] == "failed" and last()["stage"] == "script", output
    (site / "layouts/home.html").write_text("{{ invalidTemplate")
    cli("build", expected=1)
    assert last()["stage"] == "Hugo build" and last()["status"] == "failed"
    assert "cancelled" in cli("history")
    print("OK: wrong branch, incomplete output, failed push, deploy without Git, failed script/build, history")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-release-") as directory:
        check(Path(directory))
