#!/usr/bin/env python3
"""Draw the profile's widgets into assets/ and rewrite README.md's marked blocks.

Inputs: hrabovskyi.online/status.json (written by cron on the box every
10 minutes), hrabovskyi.online/feed.json (the site's build) and the GitHub API
(each product's language, latest release, CI run on the default branch and last
commit). A widget is redrawn only when its inputs arrived; otherwise the last drawing stays and the problem is
reported through GITHUB_OUTPUT so the run goes red.

A status older than the site's own cut-off is drawn as silent, never as the
last good numbers. Stdlib only, so the Action needs no install step.
"""
import html, http.client, json, os, re, sys, time, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
README = os.path.join(ROOT, "README.md")
SITE = "https://hrabovskyi.online"
MAX_AGE_HOURS = 48  # same cut-off as the site's lib/status.ts

# The README system's tokens (Egoushka/ci docs/readme.md, tools/readme-kit/src/svg.rs), so these cards read as one
# thing with the banner above them: paper and graphite, one amber accent, a red kept for failures only.
THEMES = {
    "light": dict(bg="#fbfaf7", tile="#f4f1ea", ink="#1a1814", muted="#5f5a51", rule="#e4dfd5", accent="#9a5b00",
                  bad="#b3261e"),
    "dark": dict(bg="#111215", tile="#17181c", ink="#f2f0eb", muted="#a19c92", rule="#2a2c31", accent="#f2a03d",
                 bad="#f07167"),
}
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, 'Cascadia Mono', 'DejaVu Sans Mono', Consolas, monospace"

# The public products, in the order the README shows them: repo, name, promise (one line), what it is.
# Everything else on a card is read from GitHub at refresh time.
PRODUCTS = [
    ("Egoushka/chargehand", "chargehand", "Code answers where every claim cites a file at a pinned commit.", "MCP server"),
    ("Egoushka/attest", "Attest", "Validates ID, tax, VAT and postal codes for 87 countries.", "NuGet library"),
    ("Egoushka/switchboard", "switchboard", "One MCP front door to your tools; every write waits for a tap.", "MCP gateway"),
    ("Egoushka/chronicle", "Chronicle", "A chat archive as memory an assistant searches over MCP.", "MCP server"),
]

problems = []


def esc(s):
    return html.escape(str(s), quote=True)


def fetch(url, raw=False, missing_ok=False):
    headers = {"User-Agent": "Egoushka/Egoushka profile renderer"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    for attempt_no in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
                body = r.read()
            return body if raw else json.loads(body)
        except (OSError, http.client.IncompleteRead, json.JSONDecodeError) as e:
            if missing_ok and getattr(e, "code", None) == 404:
                raise LookupError(url) from e
            if attempt_no == 2:
                raise
            time.sleep(2 * (attempt_no + 1))


def attempt(what, fn):
    try:
        return fn()
    except Exception as e:  # any failure keeps the last drawing; the run reports it
        problems.append(f"{what}: {type(e).__name__}: {e}")
        return None


def svg(w, h, t, alt, body, below=0):
    """A frame of w by h in the README system: 14px corners, a 1px rule, the 8px amber bar on the left edge.
    `below` adds transparent space under it, since stacked images on GitHub touch."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h + below}" viewBox="0 0 {w} {h + below}" role="img" aria-label="{esc(alt)}">
<style>
text {{ font-family: {SANS}; }}
.mono {{ font-family: {MONO}; }}
</style>
<defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="{t['bg']}"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{t['rule']}"/>
<rect width="8" height="{h}" fill="{t['accent']}"/>
{body}</g>
</svg>
"""


def label(t, x, y, text, color="muted", anchor="start", size=17):
    return (f'<text class="mono" x="{x}" y="{y}" font-size="{size}" fill="{t[color]}" '
            f'text-anchor="{anchor}">{esc(text)}</text>')


# ---------------------------------------------------------------- live dashboard

def dashboard(t, box):
    w, h = 1200, 336
    live, out = box["live"], []
    out.append(label(t, 48, 56, "live from the box" if live else "the box went silent", "muted" if live else "bad", size=20))
    right = f"read {box['read']}" if live else f"no report since {box['since']}"
    out.append(label(t, w - 48, 56, right, anchor="end", size=18))
    tiles = box["tiles"] if live else [("—", l, "", "muted") for _, l, _, _ in box["tiles"]]
    tw = (w - 96 - 3 * 16) / 4
    for i, (value, name, sub, sub_color) in enumerate(tiles):
        x = 48 + i * (tw + 16)
        out.append(f'<rect x="{x:.1f}" y="82" width="{tw:.1f}" height="128" rx="10" fill="{t["tile"]}" stroke="{t["rule"]}"/>'
                   f'<text x="{x + 24:.1f}" y="140" font-size="46" font-weight="700" letter-spacing="-1" fill="{t["ink"]}">{esc(value)}</text>'
                   f'<text x="{x + 24:.1f}" y="170" font-size="18" fill="{t["muted"]}">{esc(name)}</text>'
                   + label(t, f"{x + 24:.1f}", 194, sub, sub_color, size=15))
    if live and box["languages"]:
        # One accent, stepped down in strength per language: the share is the data, not the hue.
        out.append(label(t, 48, 252, "typed in the last 30 days", size=16))
        x, bw, lx = 48.0, w - 96, 48.0
        for i, (name, pct) in enumerate(box["languages"]):
            op = max(1 - i * 0.16, 0.14)
            sw = bw * pct / 100
            out.append(f'<rect x="{x:.1f}" y="266" width="{max(sw - 3, 1):.1f}" height="10" rx="2" fill="{t["accent"]}" fill-opacity="{op:.2f}"/>')
            x += sw
            text = f"{name} {pct}%"
            out.append(f'<rect x="{lx:.1f}" y="294" width="10" height="10" rx="2" fill="{t["accent"]}" fill-opacity="{op:.2f}"/>'
                       + label(t, f"{lx + 16:.1f}", 304, text, size=15))
            lx += len(text) * 15 * 0.602 + 44
    elif not live:
        out.append(f'<text x="48" y="270" font-size="18" fill="{t["muted"]}">The cron job on the box stopped writing status.json. '
                   'This card recovers on its own when it starts again.</text>')
    return svg(w, h, t, box["alt"], "".join(out))


# ---------------------------------------------------------------- product cards

def day(d, now):
    return f"{d.day} {d:%b}" + (f" {d:%Y}" if d.year != now.year else "")


def read_product(repo, now):
    """What a card states, read from GitHub now: latest release, CI on the default branch, last commit."""
    info = fetch(f"https://api.github.com/repos/{repo}")
    if info.get("archived"):
        raise ValueError("archived; drop it from PRODUCTS")
    branch = info["default_branch"]
    try:
        rel = fetch(f"https://api.github.com/repos/{repo}/releases/latest", missing_ok=True)
    except LookupError:
        rel = None
    runs = fetch(f"https://api.github.com/repos/{repo}/actions/workflows/ci.yml/runs"
                 f"?branch={branch}&status=completed&per_page=1")["workflow_runs"]
    commit = fetch(f"https://api.github.com/repos/{repo}/commits/{branch}")
    pushed = datetime.fromisoformat(commit["commit"]["committer"]["date"].replace("Z", "+00:00"))
    ci = runs[0]["conclusion"] if runs else None
    released = rel and datetime.fromisoformat(rel["published_at"].replace("Z", "+00:00"))
    return dict(language=info.get("language") or "", release=rel and rel["tag_name"],
                released=released and day(released, now), ci=ci, commit=day(pushed, now))


def card(t, name, promise, what, s):
    w, h = 800, 160
    ci_word = {"success": "ci passing", "failure": "ci failing", None: "no ci run"}.get(s["ci"], f"ci {s['ci']}")
    parts = [(s["release"], "accent") if s["release"] else ("no release yet", "muted")]
    if s["released"]:
        parts.append((f"({s['released']})", "muted"))
    parts += [(ci_word, "bad" if s["ci"] == "failure" else "muted"), (f"commit {s['commit']}", "muted")]
    status, sep = "", f'<tspan fill="{t["rule"]}"> · </tspan>'
    for i, (p, c) in enumerate(parts):
        status += ("" if i == 0 else " " if p.startswith("(") else sep) + f'<tspan fill="{t[c]}">{esc(p)}</tspan>'
    meta = " · ".join(x for x in (s["language"], what) if x)
    body = (f'<text x="44" y="56" font-size="34" font-weight="700" letter-spacing="-.5" fill="{t["ink"]}">{esc(name)}</text>'
            + label(t, w - 36, 54, meta, size=18, anchor="end")
            + f'<text x="44" y="94" font-size="23" fill="{t["ink"]}">{esc(promise)}</text>'
            f'<rect x="44" y="113" width="{w - 80}" height="1" fill="{t["rule"]}"/>'
            f'<text class="mono" x="44" y="141" font-size="20">{status}</text>')
    alt = f"{name}: {promise} Latest release {s['release'] or 'none yet'}" + (f" ({s['released']})" if s["released"] else "") \
        + f", {ci_word}, last commit {s['commit']}."
    return svg(w, h, t, alt, body, below=12), alt


# ---------------------------------------------------------------- data

def when(iso):
    d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return d, f"{d.day} {d:%b}, {d:%H:%M} UTC"


def read_box(status, feed, now):
    generated, read = when(status["generated"])
    live = (now - generated).total_seconds() / 3600 <= MAX_AGE_HOURS
    coding, package = status.get("coding") or {}, status.get("package") or {}
    langs = [(l["name"], l["percent"]) for l in coding.get("languages") or [] if l["name"] != "Unknown"][:6]
    other = 100 - sum(p for _, p in langs)
    if other > 0:
        langs.append(("other", other))
    posts = sorted(feed["items"], key=lambda i: i["date_published"], reverse=True)
    latest = datetime.fromisoformat(posts[0]["date_published"].replace("Z", "+00:00"))
    unhealthy = status["unhealthy"]
    tiles = [
        (str(status["containers"]), "containers running", f"{unhealthy} unhealthy", "muted" if unhealthy == 0 else "bad"),
        (f"{coding.get('hours', 0)}h", "coded in 30 days", "self-hosted Wakapi", "muted"),
        (f"{package.get('downloads', 0):,}", "NuGet installs", f"{package.get('id', 'Attest')} v{package.get('version', '?')}", "muted"),
        (str(len(posts)), "posts written", f"latest {latest.day} {latest:%b}", "muted"),
    ]
    alt = (f"Live from the box, read {read}: {status['containers']} containers running, {unhealthy} unhealthy; "
           f"{coding.get('hours', 0)} hours coded in 30 days; {package.get('downloads', 0)} NuGet installs; {len(posts)} posts."
           if live else f"The box has not reported since {read}.")
    return dict(live=live, read=read, since=read, containers=status["containers"], unhealthy=unhealthy,
                tiles=tiles, languages=langs, alt=alt, posts=posts)


def write(name, text):
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as f:
        f.write(text)


def put(text, name, body):
    pattern = re.compile(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
    new, n = pattern.subn(lambda m: m.group(1) + body + "\n" + m.group(2), text)
    if n != 1:
        sys.exit(f"README.md has {n} {name} blocks, expected 1")
    return new


def main():
    os.makedirs(ASSETS, exist_ok=True)
    now = datetime.now(timezone.utc)
    status = attempt("status.json", lambda: fetch(f"{SITE}/status.json"))
    feed = attempt("feed.json", lambda: fetch(f"{SITE}/feed.json"))
    with open(README, encoding="utf-8") as f:
        readme = f.read()

    box = read_box(status, feed, now) if status and feed else None
    if box:
        if not box["live"]:
            problems.append(f"status.json is stale: the box has not reported since {box['read']}")
        for theme, t in THEMES.items():
            write(f"box-{theme}.svg", dashboard(t, box))
        readme = put(readme, "box", f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/box-dark.svg">'
                                    f'<img alt="{esc(box["alt"])}" src="assets/box-light.svg" width="100%"></picture>')
        readme = put(readme, "posts", "\n".join(
            f"- `{datetime.fromisoformat(p['date_published'].replace('Z', '+00:00')):%d %b}` &nbsp;[{p['title']}]({p['url']})"
            for p in box["posts"][:5]))

    cards = []
    for repo, name, promise, what in PRODUCTS:
        slug = repo.split("/")[1].lower()
        state = attempt(f"repo {repo}", lambda: read_product(repo, now))
        alt = f"{name}: {promise}"
        if state:
            for theme, t in THEMES.items():
                drawing, alt = card(t, name, promise, what, state)
                write(f"card-{slug}-{theme}.svg", drawing)
        cards.append(f'<a href="https://github.com/{repo}"><picture><source media="(prefers-color-scheme: dark)" '
                     f'srcset="assets/card-{slug}-dark.svg"><img alt="{esc(alt)}" src="assets/card-{slug}-light.svg" '
                     f'width="100%"></picture></a>')
    readme = put(readme, "products", "\n".join(cards))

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
