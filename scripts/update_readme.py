"""Rewrites the 'Currently Working On' table in README.md with the
4 most recently pushed repositories of the profile owner."""
import json
import os
import re
import urllib.request

USER = os.environ.get("GH_USER", "khrizve")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
COUNT = 4
README = "README.md"
START, END = "<!-- RECENT:START -->", "<!-- RECENT:END -->"


def fetch_repos():
    url = (f"https://api.github.com/users/{USER}/repos"
           "?sort=pushed&direction=desc&per_page=50&type=owner")
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "readme-updater",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def build_table(repos):
    rows = ["| Project | Description | Language | Last push |",
            "|---------|-------------|----------|-----------|"]
    for r in repos:
        desc = (r.get("description") or "—").replace("|", "\\|")
        lang = r.get("language") or "—"
        date = r["pushed_at"][:10]
        rows.append(f"| **[{r['name']}]({r['html_url']})** | {desc} | {lang} | {date} |")
    return "\n".join(rows)


def main():
    repos = [
        r for r in fetch_repos()
        if not r["fork"]
        and not r["archived"]
        and r["name"].lower() != USER.lower()  # skip the profile repo itself
    ][:COUNT]

    with open(README, encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(f"{re.escape(START)}.*?{re.escape(END)}", re.S)
    if not pattern.search(content):
        raise SystemExit("Markers not found in README.md")

    new_block = f"{START}\n{build_table(repos)}\n{END}"
    new_content = pattern.sub(lambda _: new_block, content)

    if new_content != content:
        with open(README, "w", encoding="utf-8") as f:
            f.write(new_content)
        print("README updated")
    else:
        print("No changes")


if __name__ == "__main__":
    main()
