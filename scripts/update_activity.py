"""Refresh the "From the forge" block of the profile README.

Reads public GitHub data only (latest commits, latest releases, the FORGE patrol
issue) and rewrites the text between the HEPHAESTUS-LOG markers. Standard
library only, so the workflow needs no pip install. Prints whether it changed.

    python scripts/update_activity.py ReadMe.md
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

OWNER = "githubsouf"
REPOS = {"forge": "FORGE", "cupellum": "Cupellum", "SouL-Flame-CLM": "SouL Flame", "pyrite": "pyrite"}
MAX_ROWS = 6
START, END = "<!-- HEPHAESTUS-LOG:START -->", "<!-- HEPHAESTUS-LOG:END -->"
BOTS = ("[bot]", "dependabot", "github-actions")


def api(path: str):
    req = urllib.request.Request(f"https://api.github.com{path}", headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-activity-updater",
        **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def clean(text: str, limit: int = 72) -> str:
    text = text.strip().splitlines()[0] if text.strip() else ""
    text = re.sub(r"[|<>]", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 3].rstrip() + "..."


def commits() -> list[dict]:
    rows = []
    for repo, label in REPOS.items():
        for c in api(f"/repos/{OWNER}/{repo}/commits?per_page=15") or []:
            login = ((c.get("author") or {}).get("login") or c["commit"]["author"]["name"] or "").lower()
            msg = c["commit"]["message"]
            if any(b in login for b in BOTS) or msg.startswith("Merge ") or len(c.get("parents", [])) > 1:
                continue
            rows.append({
                "date": c["commit"]["author"]["date"][:10],
                "ts": c["commit"]["author"]["date"],
                "repo": repo,
                "label": label,
                "msg": clean(msg),
                "url": c["html_url"],
            })
    rows.sort(key=lambda r: r["ts"], reverse=True)
    return rows[:MAX_ROWS]


def releases() -> list[str]:
    out = []
    for repo, label in REPOS.items():
        rel = api(f"/repos/{OWNER}/{repo}/releases/latest")
        if rel:
            out.append(f'<a href="{rel["html_url"]}">{label} {rel["tag_name"]}</a>')
    return out


def patrol() -> str | None:
    issues = api(f"/repos/{OWNER}/forge/issues?labels=patrol&state=open&per_page=1") or []
    if not issues:
        return None
    body = issues[0].get("body") or ""
    counts = [int(n) for n in re.findall(r"^\| [^|\n]+ \| (\d+) \| [^|\n]+ \|$", body, re.M)]
    total, repos = sum(counts), len(counts)
    noun = "finding" if total == 1 else "findings"
    return f'<a href="{issues[0]["html_url"]}">FORGE patrol: {total} open {noun} across {repos} repos</a>'


def render() -> str:
    lines = [START, "", "| Date | Project | Change |", "|---|---|---|"]
    for r in commits():
        lines.append(f"| {r['date']} | [{r['label']}](https://github.com/{OWNER}/{r['repo']}) | [{r['msg']}]({r['url']}) |")
    extras = releases()
    p = patrol()
    if p:
        extras.append(p)
    lines += ["", '<p align="center"><sub>']
    if extras:
        lines.append("  " + " &nbsp;/&nbsp; ".join(extras) + "<br/>")
    lines += ["  refreshed every day by a GitHub Action in this repo", "</sub></p>", "", END]
    return "\n".join(lines)


def main(path: str) -> int:
    readme = Path(path)
    text = readme.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        print(f"error: markers not found in {path}", file=sys.stderr)
        return 2
    new = pattern.sub(lambda _: render(), text, count=1)
    if new == text:
        print("unchanged")
        return 0
    readme.write_text(new, encoding="utf-8", newline="\n")
    print("updated")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "ReadMe.md"))
