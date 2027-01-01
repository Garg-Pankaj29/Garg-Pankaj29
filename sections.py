"""Extra profile cards: about, quest log, projects, commit city."""
import hashlib, json, textwrap, urllib.request
from room import DEMO, TOKEN, USER, get, rect, text

# EDIT ME
ABOUT = ["Second-year engineering student, India", "Python backend + application security", "Linux, networking, open source"]
QUESTS = [  # name, note, status
    ("1. How My Machine Works", "How code runs, from fundamentals to advanced", "IN PROGRESS"),
    ("2. AI", "Understand it well enough to use it well", "NEXT"),
    ("3. Cybersecurity", "The goal", "FINAL QUEST"),
    ("Side: Backend", "Python and FastAPI", "IN PROGRESS"),
    ("Side: Japanese", "One word closer every day", "IN PROGRESS"),
    ("Side: Open Source", "Looking to collaborate", "OPEN"),
]

BG, GREEN, GREY = "#0d1526", "#7ee2a8", "#9aa4bf"

def save(name, title, height, body):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}" font-family="monospace">'
            '<style>.in{animation:in .8s ease both}@keyframes in{from{opacity:0;transform:translateY(12px)}}</style>')
    with open(name, "w", encoding="utf-8") as f:
        f.write(head + rect(0, 0, 960, height, BG, 'rx="12"') + text(28, 42, "> " + title, 24, GREEN)
                + "".join(body) + "</svg>")

def about():
    save("about.svg", "ABOUT", 170, [text(28, 84 + i * 30, line, 19, "#fff", f'class="in" style="animation-delay:{i*.3}s"')
                                     for i, line in enumerate(ABOUT)])

def quests():
    body = []
    for i, (name, note, status) in enumerate(QUESTS):
        y = 66 + i * 52
        color = {"IN PROGRESS": "#ffd84d", "FINAL QUEST": "#ff7d7d"}.get(status, GREY)
        body += [rect(28, y, 904, 42, "#17223b", 'rx="6"'), rect(42, y + 13, 16, 16, color),
                 text(72, y + 27, name, 17, "#fff"), text(340, y + 27, note, 14, GREY),
                 text(915, y + 27, status, 13, color, 'text-anchor="end"')]
    save("quests.svg", "QUEST LOG", 66 + len(QUESTS) * 52 + 10, body)

def icon(name, x, y):
    h = hashlib.sha256(name.encode()).digest()
    color = f"hsl({h[0] * 360 // 256},70%,62%)"
    return [rect(x + c * 11, y + r * 11, 11, 11, color) for r in range(5) for c in range(5) if h[1 + r * 3 + min(c, 4 - c)] % 2]

def projects():
    if DEMO:
        repos = [{"name": f"project-{i}", "description": "A sample description of what this project does.",
                  "stargazers_count": i, "language": "Python", "fork": False} for i in range(1, 5)]
    else:
        repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed")
    mine = [r for r in repos if not r["fork"] and r["name"].lower() != USER.lower()]
    mine = sorted(mine, key=lambda r: r["stargazers_count"], reverse=True)[:4]
    body = []
    for i, r in enumerate(mine):
        x, y = 28 + i % 2 * 456, 66 + i // 2 * 134
        body += [rect(x, y, 448, 122, "#17223b", 'rx="8"')] + icon(r["name"], x + 16, y + 24)
        body.append(text(x + 88, y + 30, r["name"][:32], 17, "#fff"))
        lines = textwrap.wrap(r["description"] or "No description yet", 40)[:2]
        body += [text(x + 88, y + 56 + j * 19, line, 13, GREY) for j, line in enumerate(lines)]
        body.append(text(x + 88, y + 106, f'★ {r["stargazers_count"]}   {r["language"] or ""}', 13, GREEN))
    save("projects.svg", "PROJECTS", 66 + (len(mine) + 1) // 2 * 134 + 6, body)

def weeks():
    if DEMO:
        return [[(w * 7 + d * 3) % 11 % 6 for d in range(7)] for w in range(53)]
    q = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
                                 headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "pixel-room"})
    with urllib.request.urlopen(req, timeout=20) as r:
        cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]

def city():
    data = weeks()
    peak = max(max(w) for w in data) or 1
    body = []
    for w, week in enumerate(data):
        for d, n in enumerate(week):
            x, y = 110 + w * 14 - d * 12, 150 + w * 4 + d * 8
            h = 4 + (n * 80 // peak)
            top, left, right = ("#6ff0a0", "#2f9e62", "#237a4c") if n else ("#222f4d", "#1a2540", "#151e35")
            body.append(f'<g class="in" style="animation-delay:{w * .03:.2f}s">'
                        f'<path d="M{x} {y-h}l12 -3l11 7l-12 3z" fill="{top}"/>'
                        f'<path d="M{x} {y-h}l11 7v{h}l-11 -7z" fill="{left}"/>'
                        f'<path d="M{x+11} {y-h+7}l12 -3v{h}l-12 3z" fill="{right}"/></g>')
    save("city.svg", "COMMIT CITY", 430, body)

if __name__ == "__main__":
    about(); quests(); projects(); city()
