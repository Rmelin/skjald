"""Verify Kitty graphics packets over a PTY without opening any desktop windows."""
import base64
import errno
import fcntl
import json
import os
from pathlib import Path
import pty
import re
import select
import struct
import subprocess
import tempfile
import termios
import time


EXE = Path(__file__).resolve().parents[1] / "skjald"
PACKET = re.compile(rb"\x1b_G([^;]+);([A-Za-z0-9+/=]*)\x1b\\")


def check(base, program, term):
    env = dict(os.environ, SKJALD_HOME=str(base), TERM=term, TERM_PROGRAM=program,
               COLORTERM="truecolor")
    for key in ("TMUX", "STY", "ZELLIJ", "KITTY_WINDOW_ID", "SKJALD_GRAPHICS"):
        env.pop(key, None)
    master, slave = pty.openpty()

    def resize(cols, rows):
        fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, cols * 10, rows * 20))

    def session():
        os.setsid()
        fcntl.ioctl(0, termios.TIOCSCTTY, 0)

    resize(120, 32)
    proc = subprocess.Popen([EXE], stdin=slave, stdout=slave, stderr=slave, env=env, preexec_fn=session)
    os.close(slave)
    deletion = f"\x1b_Ga=d,d=I,i={proc.pid},q=2;".encode()

    def read_until(marker):
        end = time.monotonic() + 8
        data = bytearray()
        while time.monotonic() < end:
            if select.select([master], [], [], 0.3)[0]:
                part = os.read(master, 65536)
                if not part:
                    break
                data.extend(part)
                if marker in data:
                    return bytes(data)
        raise AssertionError((marker, len(data), data[-300:]))

    def image(needs_delete=False):
        data = read_until(b"\x1b\\\x1b8")
        if needs_delete:
            assert deletion in data
        pieces = []
        for control, chunk in PACKET.findall(data):
            if not pieces and b"a=T," not in control:
                continue
            flags = dict(entry.split(b"=") for entry in control.split(b","))
            if not pieces:
                assert flags[b"f"] == b"100" and flags[b"i"] == str(proc.pid).encode()
                size = int(flags[b"c"]), int(flags[b"r"])
            assert len(chunk) <= 4096 and flags[b"q"] == b"2"
            pieces.append(chunk)
            if flags[b"m"] == b"0":
                break
        assert len(pieces) > 1
        png = base64.b64decode(b"".join(pieces), validate=True)
        assert png[:8] == b"\x89PNG\r\n\x1a\n"
        assert struct.unpack(">II", png[16:24]) == (800, 500)
        assert png.endswith(b"IEND\xaeB`\x82")
        return size

    try:
        cover = image()
        os.write(master, b"c")
        image(needs_delete=True)
        os.write(master, b"\x1b")
        image(needs_delete=True)
        os.write(master, b"lx")
        review = read_until(b"TRASH")
        assert b"\x1b[?1049l" not in review
        if program == "Rex":
            assert b"\x1b[?2026h" not in review
        os.write(master, b"\x1b")
        image()
        os.write(master, b"M")
        pane = image(needs_delete=True)
        os.write(master, b"\r")
        zoom = image(needs_delete=True)
        assert zoom[0] > pane[0] > cover[0], (zoom, pane, cover)
        resize(75, 20)
        small = image(needs_delete=True)
        assert small[0] < zoom[0]
        os.write(master, b" ")
        read_until(deletion)
        os.write(master, b" ")
        image()
        os.write(master, b"q")
        read_until(deletion)
        os.write(master, b"q")
        # Returning from Media can redraw the dashboard cover. Drain the PTY
        # until exit so a pending PNG cannot block the terminal writer.
        deadline = time.monotonic() + 8
        while proc.poll() is None and time.monotonic() < deadline:
            if select.select([master], [], [], 0.2)[0]:
                try:
                    if not os.read(master, 65536):
                        break
                except OSError as exc:
                    if exc.errno != errno.EIO:
                        raise
                    break
        assert proc.wait(timeout=1) == 0
        print(f"OK: {program} PNG chunks, cover {cover}, pane {pane}, zoom {zoom}, resize {small}, cleanup")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="skjald-kitty-") as directory:
        base = Path(directory)
        blog = base / "blog"
        blog.mkdir()
        (blog / "test.md").write_text("---\ntitle: Test\nimage: sky.png\n---\nBody")
        subprocess.run(["magick", "-size", "800x500", "plasma:fractal", str(blog / "sky.png")], check=True)
        site = dict(name="test", root=directory, articles=str(blog), micro="")
        (base / "config.json").write_text(json.dumps(dict(active="test", sites=[site])))
        for program, term in [("kitty", "xterm-kitty"), ("ghostty", "xterm-ghostty"), ("Rex", "xterm-256color")]:
            check(base, program, term)
