"""Pixel room SVG for a GitHub profile README. Standard library only."""
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

USER = os.getenv("GITHUB_REPOSITORY_OWNER", "your-username")
NAME = os.getenv("ROOM_NAME") or USER
LAT = os.getenv("LAT") or "30.704"   # default: New Delhi
LON = os.getenv("LON") or "76.179"
TOKEN = os.getenv("GITHUB_TOKEN")
DEMO = "--demo" in sys.argv

def get(url):
    headers = {"User-Agent": "pixel-room"}
    if TOKEN and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return json.load(r)

def data():
    if DEMO:
        return (["api: add JWT auth", "scanner: fix port parsing", "docs: update README"],
                ["Python", "JavaScript", "C++", "Shell"], {"is_day": 0, "weather_code": 61})
    q = urllib.parse.quote(f"author:{USER}")
    found = get(f"https://api.github.com/search/commits?q={q}&sort=author-date&per_page=6")["items"]
    commits = [f'{c["repository"]["name"]}: {(c["commit"]["message"].splitlines() or [""])[0]}' for c in found]
    count = {}
    for repo in get(f"https://api.github.com/users/{USER}/repos?per_page=100"):
        if repo["language"] and not repo["fork"]:
            count[repo["language"]] = count.get(repo["language"], 0) + 1
    langs = sorted(count, key=count.get, reverse=True)[:6]
    try:
        weather = get(f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}&current=is_day,weather_code")["current"]
    except Exception:
        weather = {"is_day": 1, "weather_code": 0}
    return commits, langs, weather

def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'

def text(x, y, s, size, fill, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'

def stats():
    if DEMO:
        return 12, 8
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100")
    stars = sum(r["stargazers_count"] for r in repos if not r["fork"])
    return stars, get(f"https://api.github.com/users/{USER}")["followers"]

def extras(day, code, now):
    stars, followers = stats()
    o = ['<style>.tw{animation:blink 1.6s steps(2) infinite}'
         '.steam{animation:z 2s ease-out infinite}'
         '.swim{animation:swim 4s ease-in-out infinite alternate}@keyframes swim{to{transform:translateX(52px)}}'
         '.shoot{animation:shoot 7s linear infinite}@keyframes shoot{0%{transform:translate(0,0);opacity:1}'
         '15%{transform:translate(-90px,45px);opacity:0}100%{opacity:0}}</style>']
    # string lights
    o.append(rect(0, 8, 960, 2, "#111"))
    for i in range(24):
        c = ["#ff5d5d", "#ffd84d", "#5dd6ff", "#7ee2a8"][i % 4]
        o.append(rect(16 + i * 40, 10, 10, 14, c, f'class="tw" style="animation-delay:{i % 4 * .4}s"'))
    # calendar
    o += [rect(660, 36, 70, 66, "#f6ecd2"), rect(660, 36, 70, 18, "#d8473b"),
          text(695, 50, now.strftime("%b").upper(), 13, "#fff", 'text-anchor="middle"'),
          text(695, 91, str(now.day), 30, "#222", 'text-anchor="middle"')]
    # trophy shelf
    o += [rect(740, 298, 200, 10, "#8a5a38"), rect(764, 252, 32, 26, "#f2d14b"), rect(756, 256, 48, 6, "#f2d14b"),
          rect(776, 278, 8, 12, "#f2d14b"), rect(766, 290, 28, 8, "#b8902a"),
          text(814, 272, f"{stars} stars", 14, "#fff"), text(814, 290, f"{followers} followers", 12, "#aab")]
    # coffee steam
    o += [rect(x, 276, 4, 10, "#ddd", f'class="steam" style="animation-delay:{d}s"') for x, d in [(684, 0), (694, .7)]]
    # fish tank
    o += [rect(184, 340, 100, 64, "#2a7fb8"), rect(184, 394, 100, 10, "#d9c28a"), rect(178, 404, 112, 12, "#444"),
          '<g class="swim">', rect(198, 362, 18, 10, "#ff9a3d"), rect(192, 358, 6, 18, "#ff9a3d"),
          rect(210, 364, 3, 3, "#000"), '</g>']
    if not day and code <= 2:
        o.append(rect(230, 72, 18, 3, "#fff", 'class="shoot"'))
    if now.month == 1 and now.day <= 7:
        o.append(text(480, 108, f"HAPPY NEW YEAR {now.year}", 14, "#ffd84d", 'text-anchor="middle" class="tw"'))
    return o

def build():
    commits, langs, w = data()
    day, code = w["is_day"], w["weather_code"]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="490" viewBox="0 0 960 490" font-family="monospace" shape-rendering="crispEdges">',
         '<style>.rain{animation:fall .7s linear infinite}@keyframes fall{to{transform:translateY(20px)}}'
         '.blink{animation:blink 1s steps(2) infinite}@keyframes blink{to{opacity:0}}'
         '.z{animation:z 3s ease-out infinite}@keyframes z{from{opacity:1}to{opacity:0;transform:translateY(-30px)}}</style>',
         rect(0, 0, 960, 490, "#22243a")]
    o += [rect(x, 0, 24, 385, "#262941") for x in range(20, 960, 64)]
    o += [rect(0, 385, 960, 105, "#4a2f24")] + [rect(0, y, 960, 3, "#3a241b") for y in (385, 420, 455)]
    # window: sky follows real weather
    sky = "#78b7e8" if day else "#101c4a"
    if code >= 3: sky = "#7d8a99" if day else "#1c2236"
    o += [rect(36, 54, 224, 180, "#111"), rect(44, 62, 208, 164, sky)]
    if code <= 2:
        o.append(rect(196, 82, 28, 28, "#ffd84d" if day else "#f4f4e0"))
        if not day:
            o += [rect(x, y, 4, 4, "#fff") for x, y in [(70, 90), (120, 180), (170, 75), (225, 195)]]
    if 51 <= code <= 67 or 80 <= code <= 99:
        o.append('<svg x="44" y="62" width="208" height="164"><g class="rain">')
        o += [rect((i * 37) % 208, y + (i * 13) % 20, 2, 9, "#a9cfff") for i in range(30) for y in [(i % 8) * 22 - 22]]
        o.append('</g></svg>')
    o += [rect(144, 62, 8, 164, "#111"), rect(44, 140, 208, 8, "#111"), rect(28, 234, 240, 14, "#8a5a38")]
    # name plate and clock (IST, time of last update)
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    o += [rect(340, 40, 280, 54, "#f6ecd2"), text(480, 77, NAME.upper()[:14], 30, "#222", 'text-anchor="middle" font-weight="bold"')]
    o += ['<circle cx="882" cy="70" r="30" fill="#f6ecd2"/>']
    for angle, length in [((now.hour % 12) * 30 + now.minute / 2, 15), (now.minute * 6, 23)]:
        o.append(f'<line x1="882" y1="70" x2="882" y2="{70-length}" stroke="#222" stroke-width="4" transform="rotate({angle} 882 70)"/>')
    # bookshelf: one book per language
    colors = ["#f2d14b", "#3d84d6", "#e8762c", "#4ea66b", "#d8473b", "#9b6bd1"]
    o += [rect(740, 204, 200, 12, "#8a5a38")]
    for i, lang in enumerate(langs):
        x = 748 + i * 31
        o += [rect(x, 112, 26, 92, colors[i]),
              text(x + 18, 198, lang[:11], 13, "#111", f'transform="rotate(-90 {x+18} 198)"')]
    # desk, monitor, lamp, mug
    o += [rect(300, 320, 410, 20, "#8a5a38"), rect(320, 340, 14, 75, "#5e3b25"), rect(676, 340, 14, 75, "#5e3b25"),
          rect(484, 290, 32, 30, "#555b70"), rect(330, 112, 340, 182, "#6b7189"), rect(339, 121, 322, 164, "#0d1526")]
    o += [text(347, 142 + i * 20, c[:38], 13, "#7ee2a8") for i, c in enumerate(reversed(commits[:6]))]
    o += [text(347, 274, "$ git log --oneline", 13, "#fff"), rect(498, 263, 8, 14, "#fff", 'class="blink"')]
    o += [rect(302, 160, 8, 160, "#777"), rect(278, 140, 48, 24, "#f2d14b"),
          '<polygon points="280,164 324,164 344,320 250,320" fill="#f2d14b" opacity=".12"/>',
          rect(680, 292, 24, 28, "#eee"), rect(704, 298, 8, 14, "#eee")]
    # plant and sleeping cat
    o += [rect(108, 280, 14, 90, "#3fa85b"), rect(74, 300, 48, 14, "#3fa85b"), rect(108, 326, 50, 14, "#3fa85b"),
          rect(84, 362, 62, 53, "#b5653d")]
    o += [rect(770, 390, 90, 28, "#e9a04b"), rect(836, 370, 36, 30, "#e9a04b"), rect(836, 360, 10, 10, "#e9a04b"),
          rect(862, 360, 10, 10, "#e9a04b"), rect(742, 408, 36, 10, "#e9a04b"),
          text(880, 350, "Z", 24, "#aab", 'class="z"')]
    o += extras(day, code, now)
    return "".join(o) + "</svg>"

def activity():
    if DEMO:
        return [320, 24, 410, 5, 14]
    query = """query($u:String!){user(login:$u){contributionsCollection{
      totalCommitContributions totalPullRequestContributions
      contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
    body = json.dumps({"query": query, "variables": {"u": USER}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
        headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "pixel-room"})
    with urllib.request.urlopen(req, timeout=20) as r:
        c = json.load(r)["data"]["user"]["contributionsCollection"]
    days = [d["contributionCount"] for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    best = run = 0
    for n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    current = 0
    # today may still be empty, so that does not break the streak
    for n in reversed(days if days[-1] else days[:-1]):
        if not n:
            break
        current += 1
    return [c["totalCommitContributions"], c["totalPullRequestContributions"],
            c["contributionCalendar"]["totalContributions"], current, best]

ICONS = [  # 5x5 pixel icons: commit, pull request, grid, flame, trophy
    ["..#..", ".###.", "##.##", ".###.", "..#.."],
    ["##.##", "#...#", "#...#", "#..##", "##.##"],
    ["##.##", "##.##", ".....", "##.##", "##.##"],
    ["..#..", ".##..", ".###.", "##.##", ".###."],
    ["#####", "#####", ".###.", "..#..", ".###."],
]

def stats_card():
    labels = ["COMMITS", "PULL REQS", "CONTRIBUTIONS", "STREAK (DAYS)", "BEST STREAK"]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="150" viewBox="0 0 960 150" font-family="monospace">',
         rect(0, 0, 960, 150, "#0d1526", 'rx="12"')]
    for i, (value, label) in enumerate(zip(activity(), labels)):
        x = 96 + i * 192
        for row, line in enumerate(ICONS[i]):
            o += [rect(x - 15 + col * 6, 18 + row * 6, 6, 6, "#7ee2a8") for col, p in enumerate(line) if p == "#"]
        o += [text(x, 91, str(value), 32, "#fff", 'text-anchor="middle" font-weight="bold"'),
              text(x, 116, label, 13, "#aab", 'text-anchor="middle"')]
    o.append(text(480, 140, "last 12 months", 11, "#667", 'text-anchor="middle"'))
    return "".join(o) + "</svg>"

if __name__ == "__main__":
    with open("room.svg", "w", encoding="utf-8") as f:
        f.write(build())
    with open("stats.svg", "w", encoding="utf-8") as f:
        f.write(stats_card())
