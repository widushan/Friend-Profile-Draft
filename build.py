import os, io, sys, json, math, random, base64, urllib.request
from datetime import datetime, date, timedelta
from html import escape as e
from PIL import Image, ImageOps

USER = "LakshithaSankalpa"

TECH = [
    ("Frontend", "#38bdf8", [
        ("React", "UI Library", "#61DAFB"),
        ("Next.js", "Meta Framework", "#ffffff"),
        ("Vue", "Progressive UI", "#41B883"),
        ("Nuxt", "Vue Framework", "#00DC82"),
        ("JavaScript", "Core Web", "#F7DF1E"),
        ("TypeScript", "Typed JS", "#3178C6"),
        ("HTML", "Semantic Web", "#E34F26"),
        ("CSS", "Modern Styling", "#33A9DC"),
    ]),
    ("Backend", "#c084fc", [
        ("PHP", "Server Scripting", "#777BB4"),
        ("Laravel", "PHP Framework", "#FF2D20"),
        ("Java", "Enterprise", "#ED8B00"),
        ("Python", "Scripting & AI", "#3776AB"),
        ("C", "Systems", "#4B8BBE"),
        (".NET", "Platform", "#7C5CFF"),
    ]),
    ("Tools & Database", "#34d399", [
        ("Git", "Version Control", "#F05032"),
        ("GitHub", "Dev Platform", "#e2e8f0"),
        ("MySQL", "Relational DB", "#4499C6"),
    ]),
]

LANG_COLORS = {
    "JavaScript": "#f1e05a",
    "CSS": "#663399",
    "PHP": "#4F5D95",
    "Java": "#b07219",
    "HTML": "#e34c26",
    "Blade": "#f7523f",
    "Visual Basic .NET": "#945db7",
    "C": "#555555",
    "TypeScript": "#3178c6",
    "Python": "#3572A5",
    "Batchfile": "#C1F12E",
    "Shell": "#89e051",
    "Vue": "#41b883",
    "SCSS": "#c6538c",
    "C#": "#178600",
    "C++": "#f34b7d",
    "SQL": "#e38c00",
    "Dart": "#00B4AB",
    "Go": "#00ADD8",
    "Rust": "#dea584",
}

BG = "#0d1117"
CARD = "#131824"
CARD_ALT = "#161c2a"
LINE = "#242b3b"
TXT = "#f0f4fc"
DIM = "#94a3b8"
MUTED = "#64748b"
PINK = "#e879f9"
VIOLET = "#8b5cf6"
CYAN = "#38bdf8"
GOLD = "#fbbf24"
MINT = "#34d399"
FONT = "'Segoe UI',-apple-system,BlinkMacSystemFont,Roboto,Helvetica,Arial,sans-serif"
MONO = "'Cascadia Code','JetBrains Mono','Fira Code',Consolas,monospace"


def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {
            "Authorization": "bearer " + os.environ["GITHUB_TOKEN"],
            "Content-Type": "application/json",
            "User-Agent": "LakshithaSankalpa-Profile-Builder",
        },
    )
    res = json.load(urllib.request.urlopen(req))
    if "errors" in res and "data" not in res:
        raise RuntimeError(res["errors"])
    return res["data"]["user"]


def fetch():
    q1 = """query($u:String!){
      user(login:$u){
        avatarUrl(size:400)
        createdAt
        followers{totalCount}
        pullRequests(first:1){totalCount}
        issues(first:1){totalCount}
        repositoriesContributedTo(first:1,contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount}
        contributionsCollection{
          contributionYears
          contributionCalendar{
            totalContributions
            weeks{contributionDays{date contributionCount contributionLevel}}
          }
        }
        repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
          totalCount
          nodes{
            name
            stargazerCount
            languages(first:10){edges{size node{name color}}}
          }
        }
      }
    }"""
    u = gql(q1, {"u": USER})
    years = sorted(set(u["contributionsCollection"].get("contributionYears") or []))
    if not years:
        cy = int(u["createdAt"][:4])
        years = list(range(cy, datetime.utcnow().year + 1))

    parts = []
    for yr in years:
        parts.append(
            f'y{yr}: contributionsCollection(from:"{yr}-01-01T00:00:00Z",to:"{yr}-12-31T23:59:59Z"){{'
            f'totalCommitContributions restrictedContributionsCount '
            f'contributionCalendar{{totalContributions weeks{{contributionDays{{date contributionCount}}}}}}}}'
        )
    q2 = "query($u:String!){user(login:$u){" + " ".join(parts) + "}}"
    yearly = gql(q2, {"u": USER})
    u["yearly"] = {yr: yearly[f"y{yr}"] for yr in years if yearly.get(f"y{yr}")}
    return u


def t(x, y, s, size=14, fill=TXT, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{e(str(s))}</text>'


def fmt_k(n):
    if n >= 10000:
        return f"{n/1000:.1f}k"
    if n >= 1000:
        return f"{n/1000:.1f}k"
    return str(n)


def fmt_date(d_str, include_year=True):
    dt = datetime.strptime(d_str[:10], "%Y-%m-%d")
    return dt.strftime("%b %d, %Y" if include_year else "%b %d").replace(" 0", " ")


def compute_streaks(day_map):
    if not day_map:
        return 0, "", "", 0, "", ""
    dates = sorted(day_map.keys())
    today_str = date.today().isoformat()
    all_dates = [d for d in dates if d <= today_str] or dates

    longest_len = 0
    longest_start = longest_end = ""
    run_len = 0
    run_start = ""
    prev_dt = None

    for ds in all_dates:
        dt = date.fromisoformat(ds)
        cnt = day_map[ds]
        if cnt > 0:
            if prev_dt is not None and (dt - prev_dt).days == 1 and run_len > 0:
                run_len += 1
            else:
                run_len = 1
                run_start = ds
            if run_len >= longest_len:
                longest_len = run_len
                longest_start = run_start
                longest_end = ds
        else:
            run_len = 0
            run_start = ""
        prev_dt = dt

    # Current streak: start at today if >0, else yesterday if >0
    latest_dt = date.fromisoformat(all_dates[-1])
    cur_dt = latest_dt
    if day_map.get(cur_dt.isoformat(), 0) == 0:
        yest = cur_dt - timedelta(days=1)
        if day_map.get(yest.isoformat(), 0) > 0:
            cur_dt = yest

    cur_len = 0
    cur_end = cur_dt.isoformat() if day_map.get(cur_dt.isoformat(), 0) > 0 else ""
    cur_start = cur_end
    while day_map.get(cur_dt.isoformat(), 0) > 0:
        cur_len += 1
        cur_start = cur_dt.isoformat()
        cur_dt = cur_dt - timedelta(days=1)

    return cur_len, cur_start, cur_end, longest_len, longest_start, longest_end


def compute_rank(commits, prs, issues, stars, followers):
    def exp_cdf(x):
        return 1.0 - (2.0 ** (-x))

    def log_norm_cdf(x):
        return x / (1.0 + x)

    total_w = 2 + 3 + 1 + 4 + 1
    score = (
        2 * exp_cdf(commits / 250.0)
        + 3 * exp_cdf(prs / 50.0)
        + 1 * exp_cdf(issues / 25.0)
        + 4 * log_norm_cdf(stars / 50.0)
        + 1 * log_norm_cdf(followers / 10.0)
    ) / total_w
    pct = (1.0 - score) * 100.0
    thresholds = [
        (1, "S+"), (12.5, "S"), (25, "A++"), (37.5, "A+"),
        (50, "A"), (62.5, "B+"), (75, "B"), (87.5, "B-"), (100, "C+"),
    ]
    grade = "A+"
    for th, g in thresholds:
        if pct <= th:
            grade = g
            break
    # Keep progress ring visually filled (higher score = fuller ring)
    ring_ratio = max(0.18, min(0.95, 1.0 - pct / 100.0))
    return grade, ring_ratio


def section_header(eyebrow, title, icon_svg="", accent=CYAN, right_pill=None, y=22):
    out = ""
    # Eyebrow tag (clean left-aligned, no icon box)
    out += t(28, y + 12, eyebrow, 10, accent, extra=f'font-family="{MONO}" font-weight="600" letter-spacing="2.2" opacity="0.9"')
    # Crisp display title
    out += t(28, y + 36, title, 21, "url(#titleGrad)", extra='font-weight="700" letter-spacing="-0.4"')
    # Subtle modern hairline divider with crisp accent segment
    out += (
        f'<line x1="28" y1="{y+50}" x2="872" y2="{y+50}" stroke="{LINE}" stroke-width="1"/>'
        f'<rect x="28" y="{y+49}" width="54" height="2" rx="1" fill="{accent}" opacity="0.85"/>'
    )
    # Optional right pill badge
    if right_pill:
        pw = max(110, len(right_pill) * 7.1 + 32)
        px = 872 - pw
        out += (
            f'<rect x="{px:.0f}" y="{y+8}" width="{pw:.0f}" height="26" rx="13" fill="{CARD_ALT}" stroke="{LINE}" stroke-width="1"/>'
            f'<circle cx="{px+14:.0f}" cy="{y+21}" r="3" fill="{accent}"/>'
            + t(px + 24, y + 25, right_pill, 11.2, DIM, extra=f'font-family="{MONO}" font-weight="500"')
        )
    return out


def save(name, h, body, seed=1, extra_defs="", extra_css="", cosmic=False):
    random.seed(seed)
    stars = []
    if cosmic:
        # Subtle, realistic pinpoint stardust only on cosmic hero & orbit canvases
        for _ in range(max(28, h // 6)):
            sx = random.randint(14, 886)
            sy = random.randint(14, h - 14)
            sr = random.choice([0.45, 0.65, 0.85, 1.05])
            op = random.choice([0.18, 0.28, 0.42, 0.55])
            delay = f"{random.random()*5:.1f}s"
            stars.append(f'<circle class="tw" style="animation-delay:{delay}" cx="{sx}" cy="{sy}" r="{sr}" fill="#e2e8f0" opacity="{op}"/>')

    ambient = ""
    if cosmic:
        ambient = (
            f'<ellipse cx="730" cy="{h*0.42:.0f}" rx="320" ry="{max(110, h*0.55):.0f}" fill="url(#nebB)"/>'
            f'<ellipse cx="180" cy="{h*0.85:.0f}" rx="280" ry="{max(100, h*0.45):.0f}" fill="url(#nebP)"/>'
        )
    else:
        # Natural subtle overhead ambient surface light (no artificial neon blobs or grids)
        ambient = f'<ellipse cx="450" cy="0" rx="520" ry="{max(90, int(h*0.45))}" fill="url(#topAmbient)"/>'

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}" font-family="{FONT}">
<style>
  .tw{{animation:twinkle 5s ease-in-out infinite}}
  .pulse{{animation:pulseGlow 2.8s ease-in-out infinite}}
  @keyframes twinkle{{0%,100%{{opacity:.55}}50%{{opacity:.12}}}}
  @keyframes pulseGlow{{0%,100%{{opacity:1}}50%{{opacity:.45}}}}
  {extra_css}
</style>
<defs>
  <linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#111622"/>
    <stop offset="100%" stop-color="#0b0f17"/>
  </linearGradient>
  <radialGradient id="topAmbient" cx="50%" cy="0%" r="80%">
    <stop offset="0%" stop-color="#94a3b8" stop-opacity="0.06"/>
    <stop offset="100%" stop-color="#94a3b8" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="frameBorder" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0.14"/>
    <stop offset="100%" stop-color="#ffffff" stop-opacity="0.06"/>
  </linearGradient>
  <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#f8fafc"/>
    <stop offset="100%" stop-color="#cbd5e1"/>
  </linearGradient>
  <linearGradient id="dividerGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.6"/>
    <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.05"/>
  </linearGradient>
  <linearGradient id="accentBar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{CYAN}"/>
    <stop offset="60%" stop-color="{VIOLET}"/>
    <stop offset="100%" stop-color="{PINK}"/>
  </linearGradient>
  <linearGradient id="cardGlass" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#161c2a"/>
    <stop offset="100%" stop-color="#111622"/>
  </linearGradient>
  <linearGradient id="topSheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
    <stop offset="50%" stop-color="#ffffff" stop-opacity="0.12"/>
    <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="nebP" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#6366f1" stop-opacity="0.11"/>
    <stop offset="100%" stop-color="#6366f1" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="nebB" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.10"/>
    <stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sunCore" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#fffbeb"/>
    <stop offset="22%" stop-color="#fde68a"/>
    <stop offset="48%" stop-color="#f59e0b" stop-opacity="0.50"/>
    <stop offset="76%" stop-color="#a855f7" stop-opacity="0.12"/>
    <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="outerClip"><rect width="900" height="{h}" rx="16"/></clipPath>
  {extra_defs}
</defs>
<g clip-path="url(#outerClip)">
  <rect width="900" height="{h}" fill="url(#bgGrad)"/>
  {ambient}
  {"".join(stars)}
  {body}
</g>
<rect x="0.6" y="0.6" width="898.8" height="{h-1.2}" rx="15.5" fill="none" stroke="url(#frameBorder)" stroke-width="1"/>
</svg>'''
    with open(f"assets/{name}.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def tech_logo(name):
    logos = {
        "React": (
            '<circle cx="12" cy="12" r="2.2" fill="#61DAFB"/>'
            '<ellipse cx="12" cy="12" rx="10" ry="3.8" fill="none" stroke="#61DAFB" stroke-width="1.35"/>'
            '<ellipse cx="12" cy="12" rx="10" ry="3.8" fill="none" stroke="#61DAFB" stroke-width="1.35" transform="rotate(60 12 12)"/>'
            '<ellipse cx="12" cy="12" rx="10" ry="3.8" fill="none" stroke="#61DAFB" stroke-width="1.35" transform="rotate(120 12 12)"/>'
        ),
        "Next.js": (
            '<circle cx="12" cy="12" r="10.2" fill="#09090b" stroke="#ffffff" stroke-width="1.25" stroke-opacity="0.85"/>'
            '<path d="M8.2 16.5V7.8L17.2 19.3" fill="none" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            '<line x1="15.8" y1="7.8" x2="15.8" y2="13.8" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round"/>'
        ),
        "Vue": (
            '<polygon points="2,4.2 6,4.2 12,14.6 18,4.2 22,4.2 12,21.2" fill="#41B883"/>'
            '<polygon points="6,4.2 9.7,4.2 12,8.2 14.3,4.2 18,4.2 12,14.6" fill="#35495E"/>'
        ),
        "Nuxt": (
            '<path d="M13.6 19H2.4L9.5 6.8L13.8 14.2" fill="#00DC82" fill-opacity="0.16" stroke="#00DC82" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
            '<path d="M11.6 19H21.6L16.6 10.2L11.6 19Z" fill="#00DC82" fill-opacity="0.32" stroke="#00DC82" stroke-width="2" stroke-linejoin="round"/>'
        ),
        "JavaScript": (
            '<rect x="2" y="2" width="20" height="20" rx="4" fill="#F7DF1E"/>'
            '<text x="19.6" y="19" font-size="11.2" font-weight="800" fill="#18181b" text-anchor="end">JS</text>'
        ),
        "TypeScript": (
            '<rect x="2" y="2" width="20" height="20" rx="4" fill="#3178C6"/>'
            '<text x="19.6" y="19" font-size="11.2" font-weight="800" fill="#ffffff" text-anchor="end">TS</text>'
        ),
        "HTML": (
            '<path d="M3.5 2.5L5 19.2L12 21.5L19 19.2L20.5 2.5H3.5Z" fill="#E34F26"/>'
            '<path d="M12 4V19.9L17.6 18.1L18.8 4H12Z" fill="#EF652A"/>'
            '<path d="M12 8.2H8.4L8.6 10.6H12V12.8H6.6L6.1 6H12V8.2ZM12 16.5L9.5 15.8L9.3 14H7.1L7.4 17.5L12 18.8V16.5Z" fill="#EBEBEB"/>'
            '<path d="M12 8.2V6H17.8L17.6 8.2H12ZM12 10.6H17.3L16.7 17.5L12 18.8V16.5L14.5 15.8L14.8 12.8H12V10.6Z" fill="#FFFFFF"/>'
        ),
        "CSS": (
            '<path d="M3.5 2.5L5 19.2L12 21.5L19 19.2L20.5 2.5H3.5Z" fill="#1572B6"/>'
            '<path d="M12 4V19.9L17.6 18.1L18.8 4H12Z" fill="#33A9DC"/>'
            '<path d="M12 10.6H8.6L8.4 8.2H12V6H6.1L6.6 12.8H12V10.6ZM12 16.5L9.5 15.8L9.3 14H7.1L7.4 17.5L12 18.8V16.5Z" fill="#EBEBEB"/>'
            '<path d="M12 10.6V12.8H14.8L14.5 15.8L12 16.5V18.8L16.7 17.5L17.8 6H12V8.2H15.3L15.1 10.6H12Z" fill="#FFFFFF"/>'
        ),
        "PHP": (
            '<ellipse cx="12" cy="12" rx="10.6" ry="6.6" fill="#777BB4" stroke="#B4B8E8" stroke-width="0.9"/>'
            '<text x="12" y="15.2" font-size="9" font-weight="800" font-style="italic" fill="#ffffff" text-anchor="middle">php</text>'
        ),
        "Laravel": (
            '<g fill="none" stroke="#FF2D20" stroke-width="1.45" stroke-linejoin="round" stroke-linecap="round">'
            '<path d="M3.5 6.8L7.5 4.5L11.5 6.8V13.8L15.5 11.5L19.5 13.8V17.5L11.5 21.5L3.5 16.8V6.8Z"/>'
            '<path d="M3.5 6.8L7.5 9.1L11.5 6.8M7.5 9.1V16.8L11.5 19.1M11.5 13.8L15.5 16.1L19.5 13.8M15.5 16.1V19.4"/>'
            '</g>'
        ),
        "Java": (
            '<path d="M10.2 3.2C11.4 4.8 9.2 6.2 10.5 7.8M13.6 2.8C14.8 4.4 12.6 5.8 13.9 7.4" fill="none" stroke="#ED8B00" stroke-width="1.5" stroke-linecap="round"/>'
            '<path d="M6.2 9.5H16.2V14.2C16.2 16.4 14.3 18 11.2 18C8.1 18 6.2 16.4 6.2 14.2V9.5Z" fill="none" stroke="#5382A1" stroke-width="1.6" stroke-linejoin="round"/>'
            '<path d="M16.2 10.7H18C19.2 10.7 19.8 11.5 19.8 12.6C19.8 13.7 19.2 14.5 18 14.5H16.2" fill="none" stroke="#5382A1" stroke-width="1.5"/>'
            '<path d="M5 20.2C8.5 21.3 14.5 21.3 18.5 20.2" fill="none" stroke="#ED8B00" stroke-width="1.6" stroke-linecap="round"/>'
        ),
        "Python": (
            '<path d="M11.9 2.5C7.9 2.5 8.2 4.2 8.2 4.2V6.1H12.1V6.8H6.6C6.6 6.8 3.5 6.4 3.5 11.2C3.5 16 6.2 15.8 6.2 15.8H7.8V13.4C7.8 13.4 7.7 10.7 10.4 10.7H14.2C14.2 10.7 16.6 10.7 16.6 8.3V4.8C16.6 4.8 17 2.5 11.9 2.5ZM9.8 3.9C10.3 3.9 10.7 4.3 10.7 4.8C10.7 5.3 10.3 5.7 9.8 5.7C9.3 5.7 8.9 5.3 8.9 4.8C8.9 4.3 9.3 3.9 9.8 3.9Z" fill="#3776AB"/>'
            '<path d="M12.1 21.5C16.1 21.5 15.8 19.8 15.8 19.8V17.9H11.9V17.2H17.4C17.4 17.2 20.5 17.6 20.5 12.8C20.5 8 17.8 8.2 17.8 8.2H16.2V10.6C16.2 10.6 16.3 13.3 13.6 13.3H9.8C9.8 13.3 7.4 13.3 7.4 15.7V19.2C7.4 19.2 7 21.5 12.1 21.5ZM14.2 20.1C13.7 20.1 13.3 19.7 13.3 19.2C13.3 18.7 13.7 18.3 14.2 18.3C14.7 18.3 15.1 18.7 15.1 19.2C15.1 19.7 14.7 20.1 14.2 20.1Z" fill="#FFD43B"/>'
        ),
        "C": (
            '<polygon points="12,2.2 20.5,7.1 20.5,16.9 12,21.8 3.5,16.9 3.5,7.1" fill="#00599C"/>'
            '<polygon points="12,12 20.5,7.1 20.5,16.9 12,21.8" fill="#004482" opacity="0.55"/>'
            '<path d="M15.8 9.7A4.6 4.6 0 1 0 15.8 14.3" fill="none" stroke="#ffffff" stroke-width="2.7" stroke-linecap="round"/>'
        ),
        ".NET": (
            '<rect x="2" y="2" width="20" height="20" rx="5" fill="#512BD4"/>'
            '<text x="12" y="15.2" font-size="8.2" font-weight="800" fill="#ffffff" text-anchor="middle">.NET</text>'
        ),
        "Git": (
            '<rect x="4.5" y="4.5" width="15" height="15" rx="2.5" fill="#F05032" transform="rotate(45 12 12)"/>'
            '<path d="M10.2 6.8L12 8.6V15.5M12 8.6L15 11.6" stroke="#ffffff" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
            '<circle cx="12" cy="8.8" r="1.5" fill="#ffffff"/>'
            '<circle cx="12" cy="15.6" r="1.5" fill="#ffffff"/>'
            '<circle cx="15.2" cy="11.8" r="1.5" fill="#ffffff"/>'
        ),
        "GitHub": (
            '<path d="M12 2.2C6.5 2.2 2 6.7 2 12.2C2 16.6 4.9 20.4 8.8 21.7C9.3 21.8 9.5 21.5 9.5 21.2V19.4C6.7 20 6.1 18.1 6.1 18.1C5.7 16.9 5 16.6 5 16.6C4.1 16 5.1 16 5.1 16C6.1 16.1 6.6 17 6.6 17C7.5 18.5 8.9 18.1 9.5 17.8C9.6 17.2 9.9 16.7 10.2 16.5C8 16.2 5.6 15.4 5.6 11.5C5.6 10.4 6 9.5 6.7 8.8C6.6 8.5 6.2 7.5 6.8 6.1C6.8 6.1 7.6 5.8 9.5 7.1C10.3 6.9 11.2 6.8 12 6.8C12.8 6.8 13.7 6.9 14.5 7.1C16.4 5.8 17.2 6.1 17.2 6.1C17.8 7.5 17.4 8.5 17.3 8.8C18 9.5 18.4 10.4 18.4 11.5C18.4 15.4 16 16.2 13.8 16.5C14.1 16.8 14.5 17.4 14.5 18.3V21.2C14.5 21.5 14.7 21.8 15.2 21.7C19.1 20.4 22 16.6 22 12.2C22 6.7 17.5 2.2 12 2.2Z" fill="#ffffff"/>'
        ),
        "MySQL": (
            '<path d="M4.2 15.8C5.2 10.2 9.2 6.2 14.8 6.2C16.8 6.2 18.5 6.8 19.8 7.8C18.4 8.2 17.2 9 16.6 10.2C18 10.4 19.2 11.3 19.6 12.6C18.1 12.4 16.8 12.8 15.7 13.8C13.8 12.3 11.2 12.6 9.4 14.2C8 15.4 6.6 16.2 4.2 15.8Z" fill="#00758F" stroke="#5BC0EB" stroke-width="0.9" stroke-linejoin="round"/>'
            '<circle cx="15.3" cy="8.5" r="0.9" fill="#F29111"/>'
            '<path d="M5.5 18.8H18.5" stroke="#F29111" stroke-width="1.8" stroke-linecap="round"/>'
        ),
    }
    return logos.get(name, f'<circle cx="12" cy="12" r="8" fill="{CYAN}"/>')


def embed_image(rel_path):
    if not os.path.exists(rel_path):
        return None
    with open(rel_path, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("ascii")


def ascii_art(url):
    src = "photo.jpg" if os.path.exists("photo.jpg") else None
    if src is None and url:
        try:
            src = io.BytesIO(urllib.request.urlopen(url, timeout=15).read())
        except Exception:
            src = None
    if src is None:
        return None
    im = ImageOps.autocontrast(Image.open(src).convert("L")).resize((60, 34))
    ramp = " .:-=+*#%@"
    return ["".join(ramp[im.getpixel((x, y)) * 9 // 255] for x in range(60)) for y in range(34)]


def build_header(cal):
    h = 446
    bg_uri = embed_image("themes/galaxy_bg.jpg")

    # Compute last 12 weeks activity for the sleek bottom streak bar
    weeks = cal.get("weeks") or []
    recent_12 = weeks[-12:]
    wk_totals = [sum(d.get("contributionCount", 0) for d in w.get("contributionDays", [])) for w in recent_12]
    while len(wk_totals) < 12:
        wk_totals.insert(0, 0)
    max_wk = max(wk_totals) or 1
    active_wks = sum(1 for v in wk_totals if v > 0)

    extra_defs = f'''
    <linearGradient id="neonRim" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#f472b6"/>
      <stop offset="32%" stop-color="#a855f7"/>
      <stop offset="68%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#34d399"/>
    </linearGradient>
    <filter id="neonGlow" x="-8%" y="-12%" width="116%" height="124%">
      <feGaussianBlur stdDeviation="5.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="txtShadow" x="-10%" y="-20%" width="120%" height="140%">
      <feDropShadow dx="0" dy="3" stdDeviation="6" flood-color="#05070e" flood-opacity="0.85"/>
    </filter>
    <linearGradient id="heroName" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="68%" stop-color="#eef2ff"/>
      <stop offset="100%" stop-color="#7dd3fc"/>
    </linearGradient>
    <linearGradient id="leftScrim" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#060814" stop-opacity="0.78"/>
      <stop offset="48%" stop-color="#080b1a" stop-opacity="0.46"/>
      <stop offset="76%" stop-color="#080b1a" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#080b1a" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="vpBottomFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="75%" stop-color="#070a14" stop-opacity="0"/>
      <stop offset="100%" stop-color="#070a14" stop-opacity="0.58"/>
    </linearGradient>
    <clipPath id="vpClip"><rect x="28" y="60" width="844" height="302" rx="12"/></clipPath>
    '''

    # Ambient neon glow frame + dark macOS browser/README window
    body = f'''
    <rect x="14" y="14" width="872" height="418" rx="18" fill="none" stroke="url(#neonRim)" stroke-width="4.5" opacity="0.55" filter="url(#neonGlow)"/>
    <rect x="14" y="14" width="872" height="418" rx="18" fill="#0b0f1a" stroke="url(#neonRim)" stroke-width="1.8"/>

    <!-- macOS Window Chrome Header -->
    <circle cx="38" cy="37" r="5.2" fill="#ff5f56"/>
    <circle cx="55" cy="37" r="5.2" fill="#ffbd2e"/>
    <circle cx="72" cy="37" r="5.2" fill="#27c93f"/>
    <svg x="92" y="28" width="18" height="18" viewBox="0 0 24 24">
      <path d="M12 2.2C6.5 2.2 2 6.7 2 12.2C2 16.6 4.9 20.4 8.8 21.7C9.3 21.8 9.5 21.5 9.5 21.2V19.4C6.7 20 6.1 18.1 6.1 18.1C5.7 16.9 5 16.6 5 16.6C4.1 16 5.1 16 5.1 16C6.1 16.1 6.6 17 6.6 17C7.5 18.5 8.9 18.1 9.5 17.8C9.6 17.2 9.9 16.7 10.2 16.5C8 16.2 5.6 15.4 5.6 11.5C5.6 10.4 6 9.5 6.7 8.8C6.6 8.5 6.2 7.5 6.8 6.1C6.8 6.1 7.6 5.8 9.5 7.1C10.3 6.9 11.2 6.8 12 6.8C12.8 6.8 13.7 6.9 14.5 7.1C16.4 5.8 17.2 6.1 17.2 6.1C17.8 7.5 17.4 8.5 17.3 8.8C18 9.5 18.4 10.4 18.4 11.5C18.4 15.4 16 16.2 13.8 16.5C14.1 16.8 14.5 17.4 14.5 18.3V21.2C14.5 21.5 14.7 21.8 15.2 21.7C19.1 20.4 22 16.6 22 12.2C22 6.7 17.5 2.2 12 2.2Z" fill="#e2e8f0"/>
    </svg>
    <circle cx="126" cy="37" r="9.5" fill="#1e293b" stroke="url(#neonRim)" stroke-width="1.2"/>
    <text x="126" y="40.5" font-size="9.5" fill="#f8fafc" text-anchor="middle" font-weight="800">LS</text>
    '''
    body += t(144, 41, "LakshithaSankalpa", 12.5, "#f1f5f9", extra='font-weight="600"')
    body += t(266, 41, "/", 12.5, MUTED)
    body += t(278, 41, "README.md", 12.5, DIM, extra=f'font-family="{MONO}"')
    body += t(866, 41, "Preview", 12.5, DIM, "end", extra='font-weight="500"')

    # Galaxy Viewport inside Window
    vp_bg = (
        f'<image href="{bg_uri}" x="28" y="60" width="844" height="302" preserveAspectRatio="xMidYMid slice"/>'
        if bg_uri
        else '<rect x="28" y="60" width="844" height="302" fill="#0b0920"/>'
    )
    # Subtle animated twinkling star specks over the galaxy scene
    random.seed(99)
    vp_stars = "".join(
        f'<circle class="tw" style="animation-delay:{random.random()*4:.1f}s" cx="{random.randint(40,860)}" cy="{random.randint(72,350)}" r="{random.choice([0.6,0.9,1.2])}" fill="#ffffff" opacity="0.7"/>'
        for _ in range(28)
    )

    body += f'''
    <g clip-path="url(#vpClip)">
      {vp_bg}
      <rect x="28" y="60" width="844" height="302" fill="url(#leftScrim)"/>
      <rect x="28" y="60" width="844" height="302" fill="url(#vpBottomFade)"/>
      {vp_stars}
    </g>
    <rect x="28" y="60" width="844" height="302" rx="12" fill="none" stroke="#ffffff" stroke-opacity="0.14" stroke-width="1"/>
    '''

    # Top viewport corner tags (Image 3 layout)
    body += t(46, 85, "GALAXY  ·  @LAKSHITHASANKALPA", 10.5, "#cbd5e1", extra=f'font-family="{MONO}" font-weight="600" letter-spacing="1.6" opacity="0.88"')
    body += (
        f'<rect x="734" y="70" width="122" height="22" rx="11" fill="#10b981" fill-opacity="0.22" stroke="#34d399" stroke-opacity="0.7" stroke-width="1"/>'
        f'<circle cx="748" cy="81" r="3" fill="#34d399" class="pulse"/>'
        + t(758, 84.5, "COSMIC · LIVE", 9.5, "#a7f3d0", extra=f'font-family="{MONO}" font-weight="700" letter-spacing="0.9"')
    )

    # Merged Hero Content (Image 2 content over Image 4 galaxy inside Image 3 window)
    body += t(48, 134, "// HELLO UNIVERSE, I'M", 11.5, CYAN, extra=f'font-family="{MONO}" font-weight="700" letter-spacing="2.4"')
    body += t(46, 184, "Lakshitha Sankalpa", 42, "url(#heroName)", extra='font-weight="800" letter-spacing="-0.8" filter="url(#txtShadow)"')
    body += '<rect x="48" y="198" width="186" height="3.4" rx="1.7" fill="url(#neonRim)"/>'

    # Role Glass Pills
    roles = [
        ("Full Stack Developer", '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16" fill="none" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'),
        ("Freelancer", '<path d="M13 2L4 14h7l-1 8 9-12h-7l1-8z" fill="none" stroke="#c084fc" stroke-width="2" stroke-linejoin="round"/>'),
        ("Volunteer", '<path d="M12 21s-7-4.5-9-9a5.2 5.2 0 0 1 9-3.4A5.2 5.2 0 0 1 21 12c-2 4.5-9 9-9 9z" fill="none" stroke="#f472b6" stroke-width="1.9" stroke-linejoin="round"/>'),
    ]
    rx = 48
    for label, icon in roles:
        rw = len(label) * 7.5 + 42
        body += (
            f'<rect x="{rx:.0f}" y="220" width="{rw:.0f}" height="34" rx="10" fill="#0b1020" fill-opacity="0.72" stroke="#ffffff" stroke-opacity="0.18" stroke-width="1"/>'
            f'<svg x="{rx+11:.0f}" y="229" width="16" height="16" viewBox="0 0 24 24">{icon}</svg>'
            + t(rx + 33, 241, label, 12.5, "#f8fafc", extra='font-weight="600"')
        )
        rx += rw + 10

    # Location & company row
    body += (
        '<svg x="48" y="274" width="14" height="14" viewBox="0 0 24 24">'
        '<path d="M12 21s7-6.2 7-11.5a7 7 0 1 0-14 0C5 14.8 12 21 12 21z" fill="none" stroke="#cbd5e1" stroke-width="2"/>'
        '<circle cx="12" cy="9.5" r="2.2" fill="#38bdf8"/></svg>'
        + t(67, 285, "Negombo, Sri Lanka", 12.5, "#e2e8f0", extra='font-weight="500"')
        + t(196, 285, "•", 12.5, "#94a3b8")
        + '<svg x="210" y="274" width="14" height="14" viewBox="0 0 24 24">'
        '<rect x="3" y="7" width="18" height="13" rx="2" fill="none" stroke="#cbd5e1" stroke-width="2"/>'
        '<path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" fill="none" stroke="#cbd5e1" stroke-width="2"/></svg>'
        + t(230, 285, "Enrich Arcane (Pvt) Ltd", 12.5, "#e2e8f0", extra='font-weight="500"')
    )

    # Bottom Window Footer Bar (Image 3 style: contributions summary + 12-week glowing activity blocks)
    contribs_yr = cal.get("totalContributions", 0)
    body += (
        f'<text x="32" y="393" font-size="17" fill="#ffffff" font-weight="800" font-style="italic">{contribs_yr:,}'
        f'<tspan font-size="13.5" fill="#94a3b8" font-weight="500" font-style="normal">  contributions this year  ·  galaxy active</tspan></text>'
        + t(32, 414, "Crafting modern full-stack web applications & open-source software.", 11.5, MUTED)
    )

    # Right footer: 12-week activity blocks
    body += t(870, 383, f"ACTIVITY  {active_wks}/12 WEEKS", 9.8, "#94a3b8", "end", extra=f'font-family="{MONO}" font-weight="700" letter-spacing="1.2"')
    bx0 = 870 - (12 * 22 - 4)
    for wi, val in enumerate(wk_totals):
        ratio = val / max_wk if val > 0 else 0
        if val == 0:
            col, op = "#1e293b", "0.85"
        elif ratio < 0.25:
            col, op = "#1d4ed8", "0.9"
        elif ratio < 0.55:
            col, op = "#2563eb", "0.95"
        elif ratio < 0.8:
            col, op = "#38bdf8", "0.95"
        else:
            col, op = "#a855f7", "1"
        bx = bx0 + wi * 22
        body += f'<rect x="{bx}" y="392" width="18" height="14" rx="3.5" fill="{col}" opacity="{op}"/>'

    save("header", h, body, seed=11, extra_defs=extra_defs, cosmic=False)


def build_cards(repo_count, stars_count, followers_count, since_year):
    h = 172
    yrs = max(1, datetime.utcnow().year - int(since_year))
    cards = [
        (
            str(repo_count),
            "PUBLIC REPOS",
            "Open-source builds",
            CYAN,
            '<path d="M4 5a2 2 0 0 1 2-2h4l2 2h6a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5z" fill="none" stroke="#38bdf8" stroke-width="1.9" stroke-linejoin="round"/>',
            "01",
        ),
        (
            str(stars_count),
            "TOTAL STARS",
            "Community love",
            GOLD,
            '<path d="M12 2.8l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.6 6.2 20.7l1.1-6.5-4.7-4.6 6.5-.9L12 2.8z" fill="none" stroke="#fbbf24" stroke-width="1.9" stroke-linejoin="round"/>',
            "02",
        ),
        (
            str(followers_count),
            "FOLLOWERS",
            "Dev network",
            PINK,
            '<circle cx="9" cy="8.5" r="3.2" fill="none" stroke="#e879f9" stroke-width="1.9"/><path d="M3.5 19c.6-3.2 2.8-4.8 5.5-4.8s4.9 1.6 5.5 4.8" fill="none" stroke="#e879f9" stroke-width="1.9" stroke-linecap="round"/><circle cx="16.8" cy="9.5" r="2.3" fill="none" stroke="#e879f9" stroke-width="1.7"/><path d="M16.5 14.5c2 .3 3.5 1.5 4 4" fill="none" stroke="#e879f9" stroke-width="1.7" stroke-linecap="round"/>',
            "03",
        ),
        (
            str(since_year),
            "ON GITHUB SINCE",
            f"{yrs}+ yrs shipping",
            MINT,
            '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5" fill="none" stroke="#34d399" stroke-width="1.9"/><path d="M8 3v4M16 3v4M3.5 10h17" stroke="#34d399" stroke-width="1.9" stroke-linecap="round"/>',
            "04",
        ),
    ]

    extra_defs = ""
    for i, (_, _, _, col, _, _) in enumerate(cards):
        extra_defs += (
            f'<radialGradient id="cg{i}" cx="85%" cy="10%" r="75%">'
            f'<stop offset="0%" stop-color="{col}" stop-opacity="0.10"/>'
            f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/>'
            f'</radialGradient>'
        )

    body = ""
    cw, gap, start_x = 202, 14, 25
    for i, (val, label, sub, col, icon, idx) in enumerate(cards):
        x = start_x + i * (cw + gap)
        y = 20
        ch = 132
        body += (
            f'<g>'
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" fill="url(#cardGlass)" stroke="{LINE}" stroke-width="1"/>'
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" fill="url(#cg{i})"/>'
            f'<rect x="{x+16}" y="{y}" width="44" height="2" rx="1" fill="{col}" opacity="0.85"/>'
            # Icon pill top-left
            f'<rect x="{x+16}" y="{y+16}" width="34" height="34" rx="10" fill="#0d111a" stroke="{LINE}" stroke-width="1"/>'
            f'<svg x="{x+23}" y="{y+23}" width="20" height="20" viewBox="0 0 24 24">{icon}</svg>'
            # Subtle index badge top-right
            + t(x + cw - 16, y + 36, f"#{idx}", 11, MUTED, "end", extra=f'font-family="{MONO}" font-weight="700"')
            # Metric number
            + t(x + 18, y + 90, val, 34, TXT, "start", extra='font-weight="800" letter-spacing="-0.8"')
            # Label & sublabel
            + t(x + 18, y + 110, label, 10.5, col, "start", extra=f'font-family="{MONO}" font-weight="700" letter-spacing="1.2"')
            + t(x + 18, y + 123, sub, 10.5, MUTED, "start")
            # Mini decorative bar graphic bottom-right
            + f'<rect x="{x+cw-42}" y="{y+84}" width="4" height="10" rx="2" fill="{col}" opacity="0.25"/>'
            + f'<rect x="{x+cw-34}" y="{y+77}" width="4" height="17" rx="2" fill="{col}" opacity="0.45"/>'
            + f'<rect x="{x+cw-26}" y="{y+68}" width="4" height="26" rx="2" fill="{col}" opacity="0.75"/>'
            + f'<rect x="{x+cw-18}" y="{y+74}" width="4" height="20" rx="2" fill="{col}" opacity="0.5"/>'
            + '</g>'
        )
    save("cards", h, body, seed=12, extra_defs=extra_defs)


def build_contrib(cal):
    h = 258
    icon = '<rect x="3" y="3" width="7" height="7" rx="1.5" fill="#38bdf8" fill-opacity="0.3" stroke="#38bdf8" stroke-width="1.6"/><rect x="14" y="3" width="7" height="7" rx="1.5" fill="#8b5cf6" fill-opacity="0.3" stroke="#8b5cf6" stroke-width="1.6"/><rect x="3" y="14" width="7" height="7" rx="1.5" fill="#e879f9" fill-opacity="0.3" stroke="#e879f9" stroke-width="1.6"/><rect x="14" y="14" width="7" height="7" rx="1.5" fill="#fbbf24" fill-opacity="0.35" stroke="#fbbf24" stroke-width="1.6"/>'
    body = section_header(
        "// 01 · ACTIVITY MATRIX",
        "Contribution Heatmap",
        icon,
        accent=CYAN,
        right_pill=f'{cal["totalContributions"]:,} in the last year',
        y=20,
    )

    # Inner glass panel for heatmap
    body += f'<rect x="26" y="88" width="848" height="148" rx="14" fill="url(#cardGlass)" stroke="{LINE}" stroke-width="1"/>'

    col_map = {
        "NONE": "#161d2b",
        "FIRST_QUARTILE": "#1e3a5f",
        "SECOND_QUARTILE": "#2563eb",
        "THIRD_QUARTILE": "#8b5cf6",
        "FOURTH_QUARTILE": "#38bdf8",
    }

    weeks = cal["weeks"][-52:]
    gx = 42
    gy = 112
    # Month markers along top of heatmap (prevent crowding adjacent labels)
    seen_month = None
    last_month_wi = -10
    for wi, w in enumerate(weeks):
        days = w["contributionDays"]
        if days and days[0].get("date"):
            m_str = datetime.strptime(days[0]["date"][:10], "%Y-%m-%d").strftime("%b")
            if m_str != seen_month and wi - last_month_wi >= 3 and wi < len(weeks) - 1:
                body += t(gx + wi * 15.6, gy - 8, m_str, 10, MUTED, extra=f'font-family="{MONO}"')
                seen_month = m_str
                last_month_wi = wi
        for di, day in enumerate(days):
            lvl = day["contributionLevel"]
            body += f'<rect x="{gx + wi * 15.6:.1f}" y="{gy + di * 15}" width="12.2" height="12.2" rx="3" fill="{col_map.get(lvl, "#17183c")}"/>'

    # Legend bottom-right
    body += t(690, 227, "Less", 10, MUTED, "end", extra=f'font-family="{MONO}"')
    for idx, c_val in enumerate(["#161d2b", "#1e3a5f", "#2563eb", "#8b5cf6", "#38bdf8"]):
        body += f'<rect x="{700 + idx * 17}" y="217" width="12" height="12" rx="3" fill="{c_val}"/>'
    body += t(792, 227, "More", 10, MUTED, "start", extra=f'font-family="{MONO}"')
    body += t(42, 227, "Daily commit & contribution pulse · synced via GitHub GraphQL", 10.5, MUTED, extra=f'font-family="{MONO}"')

    save("contrib", h, body, seed=13)


def build_about(avatar_url):
    h = 512
    body = section_header(
        "// 02 · DEVELOPER PROFILE",
        "About Lakshitha",
        "",
        accent=VIOLET,
        right_pill="lakshitha@galaxy",
        y=20,
    )

    # Left panel: Full-height ASCII Avatar Card (NO top title bar — restored 60x34 height!)
    body += f'<rect x="26" y="88" width="372" height="400" rx="14" fill="url(#cardGlass)" stroke="{LINE}" stroke-width="1"/>'

    lines = ascii_art(avatar_url)
    if lines:
        for i, line in enumerate(lines):
            body += t(36, 108 + i * 11.2, line, 10, "#cbd5e1", extra=f'font-family="{MONO}" xml:space="preserve" textLength="352"')
    else:
        cx, cy = 212, 272
        body += (
            f'<circle cx="{cx}" cy="{cy}" r="78" fill="none" stroke="{LINE}" stroke-dasharray="5 5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="58" fill="#0d111a" stroke="{LINE}" stroke-width="1.4"/>'
            f'<circle cx="{cx}" cy="{cy-14}" r="18" fill="none" stroke="{CYAN}" stroke-width="2.2"/>'
            f'<path d="M{cx-30} {cy+32} C{cx-28} {cy+10} {cx+28} {cy+10} {cx+30} {cy+32}" fill="none" stroke="{CYAN}" stroke-width="2.2" stroke-linecap="round"/>'
            + t(cx, 396, "LakshithaSankalpa", 13, TXT, "middle", extra=f'font-family="{MONO}" font-weight="700"')
            + t(cx, 416, "Full 60×34 ASCII portrait renders on GitHub Actions", 10, MUTED, "middle", extra=f'font-family="{MONO}"')
        )

    # Right panel: Terminal Bio Card matching 400px height
    tx, tw = 412, 462
    body += (
        f'<rect x="{tx}" y="88" width="{tw}" height="400" rx="14" fill="url(#cardGlass)" stroke="{LINE}" stroke-width="1"/>'
        f'<rect x="{tx}" y="88" width="{tw}" height="34" rx="14" fill="#171e2e"/>'
        f'<rect x="{tx}" y="108" width="{tw}" height="14" fill="#171e2e"/>'
        f'<line x1="{tx}" y1="122" x2="{tx+tw}" y2="122" stroke="{LINE}" stroke-width="1"/>'
        f'<circle cx="{tx+18}" cy="105" r="4.5" fill="#fb7185"/><circle cx="{tx+33}" cy="105" r="4.5" fill="#fbbf24"/><circle cx="{tx+48}" cy="105" r="4.5" fill="#34d399"/>'
        + t(tx + 68, 109, "lakshitha@galaxy ~ % neofetch --profile", 11, CYAN, extra=f'font-family="{MONO}"')
    )

    info = [
        ("Role", "Full Stack Developer", CYAN),
        ("Work", "Enrich Arcane (Pvt) Ltd", VIOLET),
        ("Building", "Scalable full-stack web applications", TXT),
        ("Learning", "Next.js · Vue · Nuxt · React", TXT),
        ("Freelance", "Available for projects", MINT),
        ("Location", "Negombo, Sri Lanka", TXT),
        ("Also", "Competitive programmer & volunteer", TXT),
        ("Web", "lakshithasankalpa.com", CYAN),
        ("Email", "lakshithasankalpa356@gmail.com", PINK),
    ]
    for i, (k, v, vc) in enumerate(info):
        ry = 156 + i * 36
        if i > 0:
            body += f'<line x1="{tx+18}" y1="{ry-21}" x2="{tx+tw-18}" y2="{ry-21}" stroke="{LINE}" stroke-opacity="0.45" stroke-width="0.8"/>'
        body += t(tx + 20, ry, f"▸ {k}", 12.5, PINK, extra=f'font-family="{MONO}" font-weight="700"')
        if k == "Freelance":
            body += (
                f'<rect x="{tx+128}" y="{ry-14}" width="182" height="22" rx="11" fill="#0b2a22" stroke="{MINT}" stroke-opacity="0.55"/>'
                f'<circle cx="{tx+141}" cy="{ry-3}" r="3" fill="{MINT}"/>'
                + t(tx + 151, ry + 1, v, 11.5, "#a7f3d0", extra=f'font-family="{MONO}" font-weight="700"')
            )
        else:
            body += t(tx + 130, ry, v, 12.5, vc, extra=f'font-family="{MONO}"')

    save("about", h, body, seed=14)


def build_connect_header():
    h = 92
    icon = '<path d="M10 13a5 5 0 0 0 7.1 0l2.8-2.8a5 5 0 0 0-7.1-7.1L11.2 4.7M14 11a5 5 0 0 0-7.1 0L4.1 13.8a5 5 0 0 0 7.1 7.1l1.6-1.6" fill="none" stroke="#e879f9" stroke-width="2" stroke-linecap="round"/>'
    body = section_header(
        "// 03 · DIGITAL PRESENCE",
        "Connect With Me",
        icon,
        accent=PINK,
        right_pill="Let's build together",
        y=18,
    )
    save("connect", h, body, seed=15)


def build_tech():
    total_tech = sum(len(items) for _, _, items in TECH)
    icon = '<path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" fill="none" stroke="#fbbf24" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/>'

    # Calculate dynamic height cleanly
    y = 90
    blocks = []
    for group, accent, items in TECH:
        n = len(items)
        cols = 4 if n >= 8 else (3 if n in (3, 5, 6) else min(4, n))
        rows = math.ceil(n / cols)
        panel_h = 44 + rows * 68 + 8
        blocks.append((group, accent, items, cols, y, panel_h))
        y += panel_h + 16
    h = y + 10

    extra_defs = ""
    body = section_header(
        "// 04 · TECH ARSENAL",
        "Tech Stack & Tools",
        icon,
        accent=GOLD,
        right_pill=f"{total_tech} Technologies",
        y=20,
    )

    for gi, (group, accent, items, cols, py, ph) in enumerate(blocks):
        # Category outer clean slate container
        body += (
            f'<rect x="26" y="{py}" width="848" height="{ph}" rx="14" fill="url(#cardGlass)" stroke="{LINE}" stroke-width="1"/>'
            f'<circle cx="46" cy="{py+24}" r="3.5" fill="{accent}"/>'
            + t(58, py + 28, group.upper(), 11.5, DIM, extra=f'font-family="{MONO}" font-weight="700" letter-spacing="1.8"')
            + t(856, py + 28, f"{len(items)} items", 11, MUTED, "end", extra=f'font-family="{MONO}"')
        )

        # Tech item cards inside container
        inner_w = 816
        gap_x = 12
        card_w = (inner_w - gap_x * (cols - 1)) / cols
        card_h = 56
        for idx, (name, role, brand) in enumerate(items):
            r = idx // cols
            c = idx % cols
            cx = 42 + c * (card_w + gap_x)
            cy = py + 44 + r * 68
            gid = f"tg_{gi}_{idx}"
            extra_defs += (
                f'<radialGradient id="{gid}" cx="14%" cy="50%" r="55%">'
                f'<stop offset="0%" stop-color="{brand}" stop-opacity="0.11"/>'
                f'<stop offset="100%" stop-color="{brand}" stop-opacity="0"/>'
                f'</radialGradient>'
            )
            body += (
                f'<g>'
                f'<rect x="{cx:.1f}" y="{cy}" width="{card_w:.1f}" height="{card_h}" rx="11" fill="#0d111a" stroke="{LINE}" stroke-width="1"/>'
                f'<rect x="{cx:.1f}" y="{cy}" width="{card_w:.1f}" height="{card_h}" rx="11" fill="url(#{gid})"/>'
                # Icon well
                f'<rect x="{cx+10:.1f}" y="{cy+9}" width="38" height="38" rx="9" fill="#151b29" stroke="{brand}" stroke-opacity="0.28" stroke-width="1"/>'
                f'<svg x="{cx+17:.1f}" y="{cy+16}" width="24" height="24" viewBox="0 0 24 24">{tech_logo(name)}</svg>'
                # Name & role
                + t(cx + 58, cy + 26, name, 13.5, TXT, extra='font-weight="600"')
                + t(cx + 58, cy + 42, role, 10.5, MUTED)
                + '</g>'
            )

    save("tech", h, body, seed=16, extra_defs=extra_defs)


def build_stats(d, repos, stars_count):
    # Aggregate languages with GitHub official colors
    sizes = {}
    colors = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            lname = edge["node"]["name"]
            sizes[lname] = sizes.get(lname, 0) + edge["size"]
            if edge["node"].get("color"):
                colors[lname] = edge["node"]["color"]
    total_bytes = sum(sizes.values()) or 1
    top_langs = sorted(sizes.items(), key=lambda kv: -kv[1])[:12]

    # Aggregate all-time yearly contributions & streaks
    yearly = d.get("yearly") or {}
    day_map = {}
    total_contribs_all = 0
    total_commits_all = 0
    if yearly:
        for yr_data in yearly.values():
            total_commits_all += yr_data.get("totalCommitContributions", 0)
            cc = yr_data.get("contributionCalendar") or {}
            total_contribs_all += cc.get("totalContributions", 0)
            for w in cc.get("weeks", []):
                for day in w.get("contributionDays", []):
                    dt_s = day.get("date")
                    if dt_s:
                        day_map[dt_s] = max(day_map.get(dt_s, 0), day.get("contributionCount", 0))
    else:
        cc = d["contributionsCollection"]["contributionCalendar"]
        total_contribs_all = cc.get("totalContributions", 0)
        total_commits_all = d.get("totalCommitsOverride", total_contribs_all)
        for w in cc.get("weeks", []):
            for day in w.get("contributionDays", []):
                if day.get("date"):
                    day_map[day["date"]] = day.get("contributionCount", 0)

    if "totalContribsOverride" in d:
        total_contribs_all = d["totalContribsOverride"]
    if "totalCommitsOverride" in d:
        total_commits_all = d["totalCommitsOverride"]

    if "streakOverride" in d:
        cur_len, cur_range, long_len, long_range = d["streakOverride"]
    else:
        cur_len, cur_s, cur_e, long_len, long_s, long_e = compute_streaks(day_map)
        cur_range = f"{fmt_date(cur_s, False)} - {fmt_date(cur_e, False)}" if cur_len > 0 else "No active streak"
        long_range = f"{fmt_date(long_s, True)} - {fmt_date(long_e, True)}" if long_len > 0 else "—"

    prs = d.get("pullRequests", {}).get("totalCount", 0)
    issues = d.get("issues", {}).get("totalCount", 0)
    contributed_to = d.get("repositoriesContributedTo", {}).get("totalCount", 0)
    followers = d.get("followers", {}).get("totalCount", 0)
    created_label = f'{fmt_date(d["createdAt"], True)} - Present'

    grade, ring_ratio = compute_rank(total_commits_all, prs, issues, stars_count, followers)
    if "gradeOverride" in d:
        grade, ring_ratio = d["gradeOverride"]

    # Height for unified Image-2-inspired 3-card layout:
    # Header (20..76) + Most Used Languages Card (90..332) + Bottom 2 Cards (348..548) + bottom margin
    h = 572
    icon = '<path d="M4 19h16M7 16V9M12 16V5M17 16v-4" fill="none" stroke="#38bdf8" stroke-width="2.1" stroke-linecap="round"/>'

    extra_defs = f'''
    <linearGradient id="rankArc" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="60%" stop-color="{VIOLET}"/>
      <stop offset="100%" stop-color="{PINK}"/>
    </linearGradient>
    <linearGradient id="streakArc" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="100%" stop-color="{MINT}"/>
    </linearGradient>
    <linearGradient id="vDiv" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="langBarClip"><rect x="190" y="140" width="520" height="12" rx="6"/></clipPath>
    '''

    body = section_header(
        "// 05 · GITHUB ANALYTICS",
        "GitHub Stats & Languages",
        icon,
        accent=CYAN,
        right_pill=f"Rank {grade} · Live Metrics",
        y=20,
    )

    # ------------------------------------------------------------------
    # CARD 1 (TOP CENTER, matching Image 2): Most Used Languages
    # ------------------------------------------------------------------
    lx, ly, lw, lh = 160, 88, 580, 244
    body += (
        f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="14" fill="url(#cardGlass)" stroke="{LINE}" stroke-width="1"/>'
        + t(lx + 30, ly + 35, "Most Used Languages", 17.5, CYAN, extra='font-weight="700"')
        + t(lx + lw - 30, ly + 34, f"Top {len(top_langs)} across public repos", 11, MUTED, "end", extra=f'font-family="{MONO}"')
    )

    # Stacked horizontal bar
    bar_x, bar_y, bar_w, bar_h = 190, 140, 520, 12
    body += f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="#1b2233"/>'
    cur_x = bar_x
    segs = []
    for lname, sz in top_langs:
        w_seg = max(2.0, bar_w * (sz / total_bytes))
        c = colors.get(lname) or LANG_COLORS.get(lname, CYAN)
        segs.append(f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{w_seg:.2f}" height="{bar_h}" fill="{c}"/>')
        cur_x += w_seg
    body += f'<g clip-path="url(#langBarClip)">{"".join(segs)}</g>'

    # 2-column legend (6 left, 6 right — zero clipping!)
    left_langs = top_langs[:6]
    right_langs = top_langs[6:12]
    for col_idx, col_items in enumerate([left_langs, right_langs]):
        cx_dot = 198 + col_idx * 272
        for ri, (lname, sz) in enumerate(col_items):
            ry = 178 + ri * 24.5
            pct = (sz / total_bytes) * 100.0
            c = colors.get(lname) or LANG_COLORS.get(lname, CYAN)
            body += (
                f'<circle cx="{cx_dot}" cy="{ry-4}" r="5" fill="{c}"/>'
                + t(cx_dot + 14, ry, lname, 12.5, TXT, extra='font-weight="500"')
                + t(cx_dot + 240, ry, f"{pct:.2f}%", 12, DIM, "end", extra=f'font-family="{MONO}" font-weight="600"')
            )

    # ------------------------------------------------------------------
    # CARD 2 (BOTTOM LEFT, matching Image 2): My GitHub Statistics
    # ------------------------------------------------------------------
    sx, sy, sw, sh = 26, 348, 416, 200
    body += (
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="14" fill="url(#cardGlass)" stroke="{LINE}" stroke-width="1"/>'
        + t(sx + 24, sy + 34, "My GitHub Statistics", 17, CYAN, extra='font-weight="700"')
    )

    stat_rows = [
        ("Total Stars:", str(stars_count), '<path d="M12 3l2.7 5.5 6.1.9-4.4 4.3 1 6.1L12 16.9 6.6 19.8l1-6.1-4.4-4.3 6.1-.9L12 3z" fill="none" stroke="#34d399" stroke-width="1.8" stroke-linejoin="round"/>'),
        ("Total Commits:", fmt_k(total_commits_all), '<circle cx="12" cy="12" r="8.5" fill="none" stroke="#34d399" stroke-width="1.8"/><path d="M12 7.5v4.8l3.2 1.8" fill="none" stroke="#34d399" stroke-width="1.8" stroke-linecap="round"/>'),
        ("Total PRs:", str(prs), '<circle cx="6.5" cy="6" r="2.2" fill="none" stroke="#34d399" stroke-width="1.8"/><circle cx="6.5" cy="18" r="2.2" fill="none" stroke="#34d399" stroke-width="1.8"/><circle cx="17.5" cy="18" r="2.2" fill="none" stroke="#34d399" stroke-width="1.8"/><path d="M6.5 8.2v7.6M17.5 15.8V9.5A3.5 3.5 0 0 0 14 6h-2.5" fill="none" stroke="#34d399" stroke-width="1.8" stroke-linecap="round"/>'),
        ("Total Issues:", str(issues), '<circle cx="12" cy="12" r="8.5" fill="none" stroke="#34d399" stroke-width="1.8"/><line x1="12" y1="8" x2="12" y2="12.5" stroke="#34d399" stroke-width="2" stroke-linecap="round"/><circle cx="12" cy="15.8" r="1.1" fill="#34d399"/>'),
        ("Contributed to:", str(contributed_to), '<rect x="4" y="4" width="16" height="14" rx="2" fill="none" stroke="#34d399" stroke-width="1.8"/><path d="M8 21h8M12 18v3" stroke="#34d399" stroke-width="1.8" stroke-linecap="round"/>'),
    ]

    for i, (lbl, val, ic) in enumerate(stat_rows):
        ry = sy + 64 + i * 26
        body += (
            f'<svg x="{sx+22}" y="{ry-13}" width="16" height="16" viewBox="0 0 24 24">{ic}</svg>'
            + t(sx + 46, ry, lbl, 13, TXT, extra='font-weight="600"')
            + t(sx + 230, ry, val, 13.5, "#ffffff", "end", extra=f'font-family="{MONO}" font-weight="700"')
        )

    # Circular Rank Ring on right side of Statistics card
    rcx, rcy, rr = sx + 332, sy + 112, 42
    circ = 2 * math.pi * rr
    dash_fill = circ * ring_ratio
    body += (
        f'<circle cx="{rcx}" cy="{rcy}" r="{rr}" fill="#0d111a" stroke="#1e2738" stroke-width="7"/>'
        f'<circle cx="{rcx}" cy="{rcy}" r="{rr}" fill="none" stroke="url(#rankArc)" stroke-width="7" '
        f'stroke-linecap="round" stroke-dasharray="{dash_fill:.1f} {circ:.1f}" transform="rotate(-90 {rcx} {rcy})"/>'
        + t(rcx, rcy + 10, grade, 28, "#ffffff", "middle", extra='font-weight="800"')
        + t(rcx, rcy + 62, "GITHUB RANK", 9.5, DIM, "middle", extra=f'font-family="{MONO}" letter-spacing="1.4"')
    )

    # ------------------------------------------------------------------
    # CARD 3 (BOTTOM RIGHT, matching Image 2): GitHub Streak
    # ------------------------------------------------------------------
    kx, ky, kw, kh = 456, 348, 418, 200
    body += (
        f'<rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="14" fill="url(#cardGlass)" stroke="{LINE}" stroke-width="1"/>'
        # Two vertical dividers
        f'<line x1="{kx+142}" y1="{ky+28}" x2="{kx+142}" y2="{ky+kh-28}" stroke="{LINE}" stroke-width="1"/>'
        f'<line x1="{kx+276}" y1="{ky+28}" x2="{kx+276}" y2="{ky+kh-28}" stroke="{LINE}" stroke-width="1"/>'
    )

    # Col 1: Total Contributions
    c1x = kx + 71
    body += (
        t(c1x, ky + 90, f"{total_contribs_all:,}", 26, CYAN, "middle", extra='font-weight="800"')
        + t(c1x, ky + 124, "Total Contributions", 12, CYAN, "middle", extra='font-weight="600"')
        + t(c1x, ky + 150, created_label, 10.2, DIM, "middle")
    )

    # Col 2: Current Streak with glowing ring + flame icon at top
    c2x, c2y, cr = kx + 209, ky + 78, 36
    body += (
        f'<circle cx="{c2x}" cy="{c2y}" r="{cr}" fill="#0d111a" stroke="url(#streakArc)" stroke-width="4.5"/>'
        # Cutout pill behind flame at top of ring
        f'<circle cx="{c2x}" cy="{c2y-cr}" r="11" fill="#131824"/>'
        # Flame icon
        f'<svg x="{c2x-10}" y="{c2y-cr-11}" width="20" height="20" viewBox="0 0 24 24">'
        '<path d="M12.3 2.5c.8 3.2-1.8 5-1.8 7.5 0 1.4 1.1 2.4 2.4 2.4 1.6 0 2.5-1.4 2.4-3.2 2.4 1.9 3.7 4.4 3.7 7.1A7 7 0 0 1 5 16.3c0-3.4 2.1-6.5 4.8-8.9-.3 1.4.3 2.4 1.2 2.6-.9-2.2-.3-5.2 1.3-7.5z" fill="#38bdf8"/>'
        '<path d="M12 13.5c1.5 1.3 2.4 2.7 2.4 4.1a2.4 2.4 0 1 1-4.8 0c0-1.4.9-2.8 2.4-4.1z" fill="#34d399"/>'
        '</svg>'
        + t(c2x, c2y + 9, str(cur_len), 26, MINT, "middle", extra='font-weight="800"')
        + t(c2x, ky + 140, "Current Streak", 12.5, MINT, "middle", extra='font-weight="700"')
        + t(c2x, ky + 162, cur_range, 10.5, DIM, "middle")
    )

    # Col 3: Longest Streak
    c3x = kx + 347
    body += (
        t(c3x, ky + 90, str(long_len), 26, CYAN, "middle", extra='font-weight="800"')
        + t(c3x, ky + 124, "Longest Streak", 12, CYAN, "middle", extra='font-weight="600"')
        + t(c3x, ky + 150, long_range, 10.2, DIM, "middle")
    )

    save("stats", h, body, seed=17, extra_defs=extra_defs)


def build_orbit(repos):
    h = 520
    space_uri = embed_image("themes/space_bg.jpg")

    extra_defs = '''
    <linearGradient id="spaceTopFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#070a12" stop-opacity="0.92"/>
      <stop offset="18%" stop-color="#070a12" stop-opacity="0.62"/>
      <stop offset="32%" stop-color="#070a12" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="fieryCorona" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff7ed" stop-opacity="0.95"/>
      <stop offset="28%" stop-color="#fb923c" stop-opacity="0.85"/>
      <stop offset="52%" stop-color="#dc2626" stop-opacity="0.45"/>
      <stop offset="76%" stop-color="#991b1b" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#7f1d1d" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="fierySun" cx="42%" cy="38%" r="60%">
      <stop offset="0%" stop-color="#fef9c3"/>
      <stop offset="30%" stop-color="#facc15"/>
      <stop offset="62%" stop-color="#ea580c"/>
      <stop offset="88%" stop-color="#b91c1c"/>
      <stop offset="100%" stop-color="#7f1d1d"/>
    </radialGradient>
    <filter id="sunFlare" x="-30%" y="-30%" width="160%" height="160%">
      <feTurbulence type="fractalNoise" baseFrequency="0.16" numOctaves="3" seed="7" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="5" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <!-- 6 Realistic 3D-shaded Planet Gradients (lit side + night shadow crescent) -->
    <radialGradient id="pl0" cx="30%" cy="30%" r="72%">
      <stop offset="0%" stop-color="#f5e6d3"/>
      <stop offset="45%" stop-color="#94877c"/>
      <stop offset="78%" stop-color="#332e2c"/>
      <stop offset="100%" stop-color="#0c0b0e"/>
    </radialGradient>
    <radialGradient id="pl1" cx="30%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#7dd3fc"/>
      <stop offset="40%" stop-color="#2563eb"/>
      <stop offset="74%" stop-color="#172554"/>
      <stop offset="100%" stop-color="#050816"/>
    </radialGradient>
    <radialGradient id="pl2" cx="28%" cy="30%" r="72%">
      <stop offset="0%" stop-color="#fdba74"/>
      <stop offset="42%" stop-color="#ea580c"/>
      <stop offset="76%" stop-color="#7c2d12"/>
      <stop offset="100%" stop-color="#140705"/>
    </radialGradient>
    <radialGradient id="pl3" cx="32%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#fde68a"/>
      <stop offset="45%" stop-color="#d97706"/>
      <stop offset="78%" stop-color="#451a03"/>
      <stop offset="100%" stop-color="#0f0704"/>
    </radialGradient>
    <radialGradient id="pl4" cx="32%" cy="30%" r="72%">
      <stop offset="0%" stop-color="#a5b4fc"/>
      <stop offset="42%" stop-color="#4f46e5"/>
      <stop offset="76%" stop-color="#1e1b4b"/>
      <stop offset="100%" stop-color="#070517"/>
    </radialGradient>
    <radialGradient id="pl5" cx="35%" cy="32%" r="70%">
      <stop offset="0%" stop-color="#5eead4"/>
      <stop offset="35%" stop-color="#0f766e"/>
      <stop offset="72%" stop-color="#042f2e"/>
      <stop offset="100%" stop-color="#020a0d"/>
    </radialGradient>
    <linearGradient id="saturnRing" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#c084fc" stop-opacity="0.85"/>
      <stop offset="45%" stop-color="#38bdf8" stop-opacity="0.78"/>
      <stop offset="75%" stop-color="#a855f7" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="#60a5fa" stop-opacity="0.65"/>
    </linearGradient>
    '''

    # Full-bleed authentic Milky Way deep-space backdrop + subtle top header scrim
    body = ""
    if space_uri:
        body += f'<image href="{space_uri}" x="0" y="0" width="900" height="{h}" preserveAspectRatio="xMidYMid slice"/>'
    body += f'<rect x="0" y="0" width="900" height="{h}" fill="url(#spaceTopFade)"/>'

    body += section_header(
        "// 06 · PROJECT GALAXY",
        "Repositories in Orbit",
        "",
        accent=PINK,
        right_pill="Recently Updated",
        y=20,
    )

    cx, cy = 450, 304
    tilt_deg = -16.0
    tilt_rad = math.radians(tilt_deg)
    cos_t, sin_t = math.cos(tilt_rad), math.sin(tilt_rad)

    # First draw all 6 tilted elliptical orbital tracks (Image 5 crisp silver-white perspective orbits)
    orbit_specs = []
    for i, r in enumerate(repos[:6]):
        rx = 96 + i * 58
        ry = 30 + i * 24
        x1, y1 = cx - rx * cos_t, cy - rx * sin_t
        x2, y2 = cx + rx * cos_t, cy + rx * sin_t
        path = f"M{x1:.1f},{y1:.1f} A{rx},{ry} {tilt_deg:.0f} 1,0 {x2:.1f},{y2:.1f} A{rx},{ry} {tilt_deg:.0f} 1,0 {x1:.1f},{y1:.1f}"
        orbit_specs.append((i, r, rx, ry, path))
        body += f'<path d="{path}" fill="none" stroke="#e2e8f0" stroke-opacity="{0.36 - i*0.03:.2f}" stroke-width="1"/>'

    # Blazing Fiery Photorealistic Sun Core at center
    body += f'''
    <circle cx="{cx}" cy="{cy}" r="76" fill="url(#fieryCorona)"/>
    <circle cx="{cx}" cy="{cy}" r="33" fill="#ef4444" opacity="0.55" filter="url(#sunFlare)"/>
    <circle cx="{cx}" cy="{cy}" r="28" fill="url(#fierySun)"/>
    <circle cx="{cx-7}" cy="{cy-6}" r="9" fill="#fef08a" opacity="0.55" filter="url(#sunFlare)"/>
    <circle cx="{cx+6}" cy="{cy+5}" r="7" fill="#fb923c" opacity="0.6" filter="url(#sunFlare)"/>
    <circle cx="{cx-2}" cy="{cy+2}" r="4.5" fill="#ffffff" opacity="0.5"/>
    '''

    # Planet radii & rim halo colors matching Image 5 realistic solar system
    planet_radii = [9.5, 13.0, 11.5, 13.5, 16.5, 13.0]
    planet_rims = ["#cbd5e1", "#38bdf8", "#fb923c", "#c084fc", "#818cf8", "#2dd4bf"]
    # Spread initial orbital phase cleanly around all 4 quadrants so no labels collide
    phase_fracs = [0.12, 0.84, 0.34, 0.56, 0.96, 0.24]

    for i, r, rx, ry, path in orbit_specs:
        dur = 26 + i * 9
        begin = -dur * phase_fracs[i]
        pr = planet_radii[i]
        rim = planet_rims[i]
        rname = r["name"][:22]
        pw = len(rname) * 6.8 + 18

        planet_graphic = ""
        if i == 3:
            # Saturn-like ringed planet (back ring half -> planet body -> front ring half!)
            planet_graphic += (
                f'<ellipse cx="0" cy="0" rx="{pr*2.15:.1f}" ry="{pr*0.58:.1f}" fill="none" stroke="url(#saturnRing)" stroke-width="5.2" opacity="0.88" transform="rotate(-14)"/>'
                f'<circle r="{pr:.1f}" fill="url(#pl3)"/>'
                # Front lower arc of ring passing over the planet for real 3D overlap
                f'<path d="M {-pr*2.15:.1f} 0 A {pr*2.15:.1f} {pr*0.58:.1f} 0 0 0 {pr*2.15:.1f} 0" fill="none" stroke="url(#saturnRing)" stroke-width="4.5" opacity="0.92" transform="rotate(-14)"/>'
            )
        else:
            planet_graphic += (
                f'<circle r="{pr+3.5:.1f}" fill="{rim}" opacity="0.16"/>'
                f'<circle r="{pr:.1f}" fill="url(#pl{i})" stroke="{rim}" stroke-opacity="0.38" stroke-width="0.9"/>'
            )
            if i == 1:
                # Subtle cloud wisps on Earth-like blue planet
                planet_graphic += f'<path d="M{-pr*0.55:.1f},{-pr*0.2:.1f} Q0,{-pr*0.45:.1f} {pr*0.5:.1f},{-pr*0.1:.1f}" fill="none" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.6" stroke-linecap="round"/>'
            elif i == 5:
                # Crisp glowing teal rim eclipse look (bottom planet in Image 5)
                planet_graphic += f'<circle r="{pr:.1f}" fill="none" stroke="#2dd4bf" stroke-opacity="0.7" stroke-width="1.4"/>'

        body += (
            f'<g>'
            f'{planet_graphic}'
            f'<rect x="{-pw/2:.1f}" y="{pr+8:.1f}" width="{pw:.1f}" height="20" rx="10" fill="#070a14" fill-opacity="0.86" stroke="{rim}" stroke-opacity="0.45" stroke-width="0.9"/>'
            + t(0, pr + 21.5, rname, 10.5, "#f1f5f9", "middle", extra=f'font-family="{MONO}" font-weight="600"')
            + f'<animateMotion dur="{dur}s" begin="{begin:.1f}s" repeatCount="indefinite" path="{path}"/>'
            + '</g>'
        )

    save("orbit", h, body, seed=18, extra_defs=extra_defs, cosmic=False)


def main(d):
    os.makedirs("assets", exist_ok=True)
    repos = d["repositories"]["nodes"]
    cal = d["contributionsCollection"]["contributionCalendar"]
    stars = sum(r["stargazerCount"] for r in repos)
    since = d["createdAt"][:4]

    build_header(cal)
    build_cards(d["repositories"]["totalCount"], stars, d["followers"]["totalCount"], since)
    build_contrib(cal)
    build_about(d.get("avatarUrl"))
    build_connect_header()
    build_tech()
    build_stats(d, repos, stars)
    build_orbit(repos)


if __name__ == "__main__":
    if "--demo" in sys.argv:
        random.seed(42)
        lv = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
        start_d = date.today() - timedelta(days=364)
        weeks = []
        for w in range(52):
            days = []
            for d_i in range(7):
                dt = start_d + timedelta(days=w * 7 + d_i)
                lvl = random.choices(lv, weights=[30, 28, 20, 14, 8])[0]
                days.append({
                    "date": dt.isoformat(),
                    "contributionCount": 0 if lvl == "NONE" else random.randint(1, 14),
                    "contributionLevel": lvl,
                })
            weeks.append({"contributionDays": days})

        demo_langs = [
            ("JavaScript", 73860, "#f1e05a"),
            ("CSS", 17300, "#663399"),
            ("PHP", 3040, "#4F5D95"),
            ("Java", 2800, "#b07219"),
            ("HTML", 1540, "#e34c26"),
            ("Blade", 820, "#f7523f"),
            ("Visual Basic .NET", 400, "#945db7"),
            ("C", 130, "#555555"),
            ("TypeScript", 80, "#3178c6"),
            ("Python", 20, "#3572A5"),
            ("Batchfile", 20, "#C1F12E"),
            ("Shell", 10, "#89e051"),
        ]
        demo_repos = [
            {"name": "portfolio-v2", "stargazerCount": 14, "languages": {"edges": [{"size": demo_langs[0][1], "node": {"name": demo_langs[0][0], "color": demo_langs[0][2]}}, {"size": demo_langs[1][1], "node": {"name": demo_langs[1][0], "color": demo_langs[1][2]}}]}},
            {"name": "enrich-erp-suite", "stargazerCount": 12, "languages": {"edges": [{"size": demo_langs[2][1], "node": {"name": demo_langs[2][0], "color": demo_langs[2][2]}}, {"size": demo_langs[5][1], "node": {"name": demo_langs[5][0], "color": demo_langs[5][2]}}]}},
            {"name": "smart-campus-api", "stargazerCount": 9, "languages": {"edges": [{"size": demo_langs[3][1], "node": {"name": demo_langs[3][0], "color": demo_langs[3][2]}}, {"size": demo_langs[4][1], "node": {"name": demo_langs[4][0], "color": demo_langs[4][2]}}]}},
            {"name": "nuxt-commerce-ui", "stargazerCount": 8, "languages": {"edges": [{"size": demo_langs[6][1], "node": {"name": demo_langs[6][0], "color": demo_langs[6][2]}}, {"size": demo_langs[8][1], "node": {"name": demo_langs[8][0], "color": demo_langs[8][2]}}]}},
            {"name": "algo-arena-cli", "stargazerCount": 6, "languages": {"edges": [{"size": demo_langs[7][1], "node": {"name": demo_langs[7][0], "color": demo_langs[7][2]}}, {"size": demo_langs[9][1], "node": {"name": demo_langs[9][0], "color": demo_langs[9][2]}}]}},
            {"name": "dev-automation-kit", "stargazerCount": 5, "languages": {"edges": [{"size": demo_langs[10][1], "node": {"name": demo_langs[10][0], "color": demo_langs[10][2]}}, {"size": demo_langs[11][1], "node": {"name": demo_langs[11][0], "color": demo_langs[11][2]}}]}},
        ]
        main({
            "avatarUrl": None,
            "createdAt": "2021-07-28T00:00:00Z",
            "followers": {"totalCount": 43},
            "pullRequests": {"totalCount": 3},
            "issues": {"totalCount": 0},
            "repositoriesContributedTo": {"totalCount": 5},
            "totalContribsOverride": 12798,
            "totalCommitsOverride": 2800,
            "streakOverride": (2, "Dec 20 - Dec 21", 17, "Aug 13, 2023 - Aug 29, 2023"),
            "gradeOverride": ("A++", 0.80),
            "contributionsCollection": {
                "contributionCalendar": {"totalContributions": 1482, "weeks": weeks}
            },
            "repositories": {"totalCount": 26, "nodes": demo_repos},
        })
    else:
        main(fetch())
