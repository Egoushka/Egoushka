#!/usr/bin/env python3
"""Rewrite README.md's marked blocks from live data. Plain markdown only, so GitHub draws it in its own look.

Inputs: the GitHub API (every public repo of the owner: description, latest release, CI on the default branch),
hrabovskyi.online/status.json (written by cron on the box every 10 minutes) and hrabovskyi.online/feed.json (the
site's build). A block whose inputs did not arrive keeps its last text; the problem is reported through
GITHUB_OUTPUT so the run goes red. A status older than the site's own cut-off is shown as silent, never as the
last good numbers. Stdlib only, so the Action needs no install step.

A repo with no description is not listed: the description is what the list says about it.
"""
import http.client, json, os, re, sys, time, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")
OWNER = "Egoushka"
SITE = "https://hrabovskyi.online"
MAX_AGE_HOURS = 48  # same cut-off as the site's lib/status.ts
SKIP = {".github", OWNER}  # the community-health repo and this profile

# How the list is grouped. A repo not named here lands in "Other", so a new public repo shows up without an edit.
GROUPS = [
    ("For coding agents", ["chargehand", "switchboard", "agent-checks", "agent-skills", "claude-mods", "brickyard",
                           "ghgate", "subgate", "periscope", "tin", "implock"]),
    ("Libraries", ["attest", "switchknife", "x402-mcp-dotnet"]),
    ("Self-hosted", ["chronicle", "oura-platform", "oura-mcp-app", "recipes"]),
    ("Other", []),
]

problems = []


def fetch(url, missing_ok=False):
    headers = {"User-Agent": "Egoushka/Egoushka profile renderer"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    for attempt_no in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
                return json.loads(r.read())
        except (OSError, http.client.IncompleteRead, json.JSONDecodeError) as e:
            if missing_ok and getattr(e, "code", None) == 404:
                return None
            if attempt_no == 2:
                raise
            time.sleep(2 * (attempt_no + 1))


def attempt(what, fn):
    try:
        return fn()
    except Exception as e:  # any failure keeps the last text; the run reports it
        problems.append(f"{what}: {type(e).__name__}: {e}")
        return None


def status(repo):
    """Latest release and CI on the default branch, as the words after the description."""
    name = f"{OWNER}/{repo['name']}"
    rel = fetch(f"https://api.github.com/repos/{name}/releases/latest", missing_ok=True)
    runs = fetch(f"https://api.github.com/repos/{name}/actions/workflows/ci.yml/runs"
                 f"?branch={repo['default_branch']}&status=completed&per_page=1", missing_ok=True)
    ci = ((runs or {}).get("workflow_runs") or [{}])[0].get("conclusion")
    parts = [rel["tag_name"] if rel else "no release yet"]
    if ci:
        parts.append({"success": "ci passing", "failure": "ci failing"}.get(ci, f"ci {ci}"))
    return " · ".join(parts)


def products():
    repos = fetch(f"https://api.github.com/users/{OWNER}/repos?per_page=100&type=owner")
    shown = {r["name"]: r for r in repos
             if not (r["private"] or r["archived"] or r["fork"] or r["name"] in SKIP or not r.get("description"))}
    placed = {n for _, names in GROUPS for n in names}
    out = []
    for title, names in GROUPS:
        names = [n for n in names if n in shown] if names else sorted(n for n in shown if n not in placed)
        if not names:
            continue
        out.append(f"### {title}\n")
        for n in names:
            r = shown[n]
            words = attempt(f"repo {n}", lambda: status(r)) or ""
            out.append(f"- [**{n}**]({r['html_url']}): {r['description'].rstrip('.')}"
                       + (f" <sub>{words}</sub>" if words else ""))
        out.append("")
    return "\n".join(out).rstrip()


def when(iso):
    d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return d, f"{d.day} {d:%b}, {d:%H:%M} UTC"


def box(status_json, feed, now):
    generated, read = when(status_json["generated"])
    if (now - generated).total_seconds() / 3600 > MAX_AGE_HOURS:
        problems.append(f"status.json is stale: the box has not reported since {read}")
        return f"The box has not reported since {read}."
    coding = status_json.get("coding") or {}
    langs = [f"{l['name']} {l['percent']}%" for l in coding.get("languages") or [] if l["name"] != "Unknown"][:4]
    posts = sorted(feed["items"], key=lambda i: i["date_published"], reverse=True)
    latest = datetime.fromisoformat(posts[0]["date_published"].replace("Z", "+00:00"))
    line = (f"{status_json['containers']} containers running, {status_json['unhealthy']} unhealthy · "
            f"{coding.get('hours', 0)} hours coded in the last 30 days · {len(posts)} posts, latest {latest.day} {latest:%b}.")
    if langs:
        line += f" Most typed: {', '.join(langs)}."
    return f"{line} <sub>Read {read} from <a href=\"{SITE}/status.json\">status.json</a>.</sub>"


def put(text, name, body):
    pattern = re.compile(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
    new, n = pattern.subn(lambda m: m.group(1) + body + "\n" + m.group(2), text)
    if n != 1:
        sys.exit(f"README.md has {n} {name} blocks, expected 1")
    return new


def main():
    now = datetime.now(timezone.utc)
    st = attempt("status.json", lambda: fetch(f"{SITE}/status.json"))
    feed = attempt("feed.json", lambda: fetch(f"{SITE}/feed.json"))
    with open(README, encoding="utf-8") as f:
        readme = f.read()

    if st and feed:
        text = attempt("box", lambda: box(st, feed, now))
        if text:
            readme = put(readme, "box", text)
        posts = sorted(feed["items"], key=lambda i: i["date_published"], reverse=True)
        readme = put(readme, "posts", "\n".join(
            f"- `{datetime.fromisoformat(p['date_published'].replace('Z', '+00:00')):%d %b}` [{p['title']}]({p['url']})"
            for p in posts[:5]))
    listing = attempt("repo list", products)
    if listing:
        readme = put(readme, "products", listing)

    with open(README, "w", encoding="utf-8") as f:
        f.write(readme)
    if out := os.environ.get("GITHUB_OUTPUT"):
        with open(out, "a") as f:
            f.write("problems=" + " | ".join(problems).replace("\n", " ") + "\n")
    for p in problems:
        print("problem:", p, file=sys.stderr)
    print("drawn" + (f" with {len(problems)} problem(s)" if problems else ""))


if __name__ == "__main__":
    main()
