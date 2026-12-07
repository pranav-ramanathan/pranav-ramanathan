"""Rewrite the block between the recent-repos markers in README.md with the
most recently pushed public, non-fork repositories."""
import json, os, re, urllib.request
from pathlib import Path

USER = os.environ.get("GH_USER", "pranav-ramanathan")
SKIP = {USER, "neetcode-submissions", "MTH6150", "NeuralNetworks_DL_CW"}
LIMIT = 5

req = urllib.request.Request(
    f"https://api.github.com/users/{USER}/repos?type=owner&sort=pushed&per_page=50",
    headers={"Accept": "application/vnd.github+json",
             **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {})},
)
repos = json.load(urllib.request.urlopen(req))
rows = []
for r in repos:
    if r["fork"] or r["private"] or r["archived"] or r["name"] in SKIP:
        continue
    desc = (r["description"] or "").strip()
    line = f"- [**{r['name']}**]({r['html_url']})"
    if desc:
        line += f": {desc}"
    line += f" <sub>· updated {r['pushed_at'][:10]}</sub>"
    rows.append(line)
    if len(rows) == LIMIT:
        break

readme = Path("README.md")
text = readme.read_text()
new = re.sub(r"(<!-- recent-repos:start -->).*?(<!-- recent-repos:end -->)",
             lambda m: m.group(1) + "\n" + "\n".join(rows) + "\n" + m.group(2), text, flags=re.S)
readme.write_text(new)
