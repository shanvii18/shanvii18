"""Builds assets/analytics.svg: a GitHub stats card for the profile README.

Runs in GitHub Actions with the built-in GITHUB_TOKEN. Uses only the
standard library. Counts public activity only.
"""
import datetime
import json
import os
import urllib.parse
import urllib.request

USER = os.environ.get("GH_USER", "shanvii18")
NAME = os.environ.get("GH_NAME", "Shanvi Verma")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = os.environ.get("OUT", "assets/analytics.svg")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "User-Agent": f"{USER}-readme-analytics",
}


def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def graphql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body, headers=HEADERS, method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]


def search_count(q):
    url = "https://api.github.com/search/issues?per_page=1&q=" + urllib.parse.quote(q)
    return get(url)["total_count"]


def owned_repos():
    repos, page = [], 1
    while True:
        batch = get(
            f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}"
        )
        repos += batch
        if len(batch) < 100:
            return repos
        page += 1


def collect():
    repos = [r for r in owned_repos() if not r["fork"]]
    contrib = graphql(
        """query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            contributionsCollection {
              totalCommitContributions
              totalPullRequestReviewContributions
            }
          }
        }""",
        {"login": USER},
    )["user"]
    outside = f"author:{USER} -user:{USER}"
    return {
        "merged": search_count(f"{outside} is:pr is:merged"),
        "stars": sum(r["stargazers_count"] for r in repos),
        "issues": search_count(f"{outside} is:issue"),
        "repos": len(repos),
        "commits": contrib["contributionsCollection"]["totalCommitContributions"],
        "open_prs": search_count(f"{outside} is:pr is:open"),
        "reviews": contrib["contributionsCollection"]["totalPullRequestReviewContributions"],
        "followers": contrib["followers"]["totalCount"],
    }


# 16x16 outline icons (stroke), drawn in the accent colour.
ICONS = {
    "merged": '<circle cx="8" cy="8" r="6.5"/><path d="M5 8.2l2 2 4-4.4"/>',
    "stars": '<path d="M8 1.8l1.9 3.9 4.3.6-3.1 3 .7 4.3L8 11.6l-3.8 2 .7-4.3-3.1-3 4.3-.6z" fill="#38BDF8"/>',
    "issues": '<circle cx="8" cy="8" r="6.5"/><path d="M8 4.6v4.2"/><circle cx="8" cy="11.2" r=".6" fill="#38BDF8"/>',
    "repos": '<path d="M3.5 2.5h8a1 1 0 011 1v9h-8.5a1 1 0 01-1-1v-8a1 1 0 011-1z"/><path d="M5.5 5.5h5M5.5 8h5"/>',
    "commits": '<circle cx="8" cy="8" r="2.6"/><path d="M1 8h4.4M10.6 8H15"/>',
    "open_prs": '<circle cx="4" cy="3.5" r="1.6"/><circle cx="4" cy="12.5" r="1.6"/><circle cx="12" cy="12.5" r="1.6"/><path d="M4 5.1v5.8M12 10.9V6.5a2 2 0 00-2-2H7.5M9 3l-1.5 1.5L9 6"/>',
    "reviews": '<path d="M2.5 3h11v7.5H7l-3 2.5v-2.5H2.5z"/><path d="M5 6h6M5 8h4"/>',
    "followers": '<circle cx="8" cy="5.5" r="3"/><path d="M2.5 14a5.5 5.5 0 0111 0"/>',
}

LEFT = [("merged", "PULL REQUESTS MERGED"), ("stars", "STARS EARNED"),
        ("issues", "ISSUES OPENED"), ("repos", "OWNED REPOSITORIES")]
RIGHT = [("commits", "COMMITS (12 MO)"), ("open_prs", "PULL REQUESTS IN PROGRESS"),
         ("reviews", "PULL REQUEST REVIEWS (12 MO)"), ("followers", "FOLLOWERS")]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(stats, today):
    w, h = 850, 250
    font = "'Segoe UI', -apple-system, 'Helvetica Neue', Arial, sans-serif"
    rows = []
    for col, items in ((0, LEFT), (1, RIGHT)):
        x = 28 + col * 400
        for i, (key, label) in enumerate(items):
            y = 64 + i * 40
            rows.append(
                f'<g transform="translate({x},{y})">'
                f'<g fill="none" stroke="#38BDF8" stroke-width="1.4" stroke-linecap="round" '
                f'stroke-linejoin="round">{ICONS[key]}</g>'
                f'<text x="26" y="11" class="l">{label}</text>'
                f'<text x="26" y="30" class="v">{stats[key]:,}</text></g>'
            )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(NAME)} GitHub stats">
<style>
.t{{font:600 14px {font};fill:#38BDF8}}
.l{{font:600 10px {font};fill:#8B949E;letter-spacing:.4px}}
.v{{font:700 16px {font};fill:#F0F6FC}}
.f{{font:400 9px {font};fill:#6E7681}}
</style>
<defs><linearGradient id="u" x1="0" x2="1"><stop offset="0" stop-color="#38BDF8"/><stop offset="1" stop-color="#38BDF8" stop-opacity="0"/></linearGradient></defs>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="#0B1220" stroke="#1F3A5F" stroke-width="1.5"/>
<circle cx="32" cy="27" r="4.5" fill="#38BDF8"/>
<text x="44" y="32" class="t">{esc(NAME)} · GitHub Stats</text>
<rect x="28" y="44" width="{w-56}" height="1" fill="#1F2A3C"/>
<rect x="28" y="43.5" width="42" height="2" rx="1" fill="url(#u)"/>
{"".join(rows)}
<text x="28" y="{h-14}" class="f">Public activity · updated {today}</text>
</svg>
'''


def main():
    stats = collect()
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    svg = render(stats, today)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
