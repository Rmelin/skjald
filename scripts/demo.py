"""Explore the real dashboard with a temporary Hugo site and isolated settings."""
from datetime import date, timedelta
import json
import os
from pathlib import Path
import subprocess
import tempfile


EXE = Path(__file__).resolve().parents[1] / "skjald"
TITLES = [
    "A winter walk along the coast", "Field notes from the dunes",
    "Three tools for a lighter pack", "At the lighthouse",
    "Finding north without a compass", "The last ferry home",
    "Sketching the old harbour", "The quiet side of the island",
    "A pocket guide to shorebirds", "Notes from the midnight train",
    "Mapping the coastal path", "Low tide at the headland",
]


def create(base, today):
    root = base / "site"
    articles, micro = root / "content/blog", root / "content/notes"
    for folder in (articles, micro, root / "layouts"):
        folder.mkdir(parents=True)
    (root / "hugo.toml").write_text('title = "Coastal Journal"\nbaseURL = "https://example.invalid/"\ntimeZone = "UTC"\n')
    (root / "layouts/home.html").write_text(
        "<h1>{{ site.Title }}</h1>{{ range site.RegularPages.ByDate.Reverse }}"
        "<article><h2>{{ .Title }}</h2>{{ .Content }}</article>{{ end }}")
    for i, title in enumerate(TITLES):
        day = today - timedelta(days=i * 3)
        path = (micro if i % 3 == 1 else articles) / title.lower().replace(" ", "-") / "index.md"
        path.parent.mkdir()
        draft = "true" if i in (2, 6) else "false"
        body = ("We left the harbour just before **sunrise**. The tide was still going out, "
                "leaving a narrow ribbon of wet sand beneath the cliffs.\n\n"
                "## The path inland\n\n"
                "Beyond the last boathouse the path turned inland, through tall grass "
                "and a stand of wind-bent pines.\n\n"
                "On the way back we saw:\n\n- Three seals on the sandbank\n- A pair of eiders by the pier") if not i else f"Notebook entry for {day}."
        path.write_text(f"---\ntitle: {title}\ndate: {day}\ndraft: {draft}\n---\n\n{body}\n")
    site = dict(name="journal.example", root=str(root), articles=str(articles), micro=str(micro), timezone="UTC")
    (base / "config.json").write_text(json.dumps(dict(active=site["name"], sites=[site])))
    (base / "appearance.json").write_text(json.dumps(dict(theme="mocha", icons=False)))
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(SKJALD_HOME=str(base), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_ALLOW_PROTOCOL="file", GIT_TERMINAL_PROMPT="0")
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=root, env=env, check=True)
    subprocess.run(["git", "add", "."], cwd=root, env=env, check=True)
    subprocess.run(["git", "-c", "user.name=Demo", "-c", "user.email=demo@example.invalid",
                    "commit", "-qm", "Sample journal"], cwd=root, env=env, check=True)
    return env


if __name__ == "__main__":
    if not EXE.is_file():
        raise SystemExit("Build the executable first: blood build -o skjald")
    with tempfile.TemporaryDirectory(prefix="skjald-demo-") as directory:
        env = create(Path(directory), date.today())
        raise SystemExit(subprocess.call([EXE], cwd=directory, env=env))
