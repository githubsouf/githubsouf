"""Generate self-hosted animated SVG banners for the githubsouf profile.

Pure SVG + SMIL (no JS, no external fonts) so GitHub renders the animation
inside <img>. Output: <repo>/assets/header.svg and <repo>/assets/footer.svg
"""
import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
random.seed(7)  # deterministic output: same sparks every regeneration

W = 1200
SANS = "'Segoe UI', Inter, -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"


def defs(h):
    return f"""
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b0f17"/>
      <stop offset="0.6" stop-color="#111827"/>
      <stop offset="1" stop-color="#1b1220"/>
    </linearGradient>
    <linearGradient id="ember" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ff6a00" stop-opacity="0"/>
      <stop offset="0.3" stop-color="#ff6a00"/>
      <stop offset="0.5" stop-color="#ffb347"/>
      <stop offset="0.7" stop-color="#ff3d00"/>
      <stop offset="1" stop-color="#ff3d00" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="title" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="1" stop-color="#ffd9b8"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.5" cy="1" r="0.6">
      <stop offset="0" stop-color="#ff6a00" stop-opacity="0.55"/>
      <stop offset="0.5" stop-color="#ff3d00" stop-opacity="0.12"/>
      <stop offset="1" stop-color="#ff3d00" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity="0.045" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="{W}" height="{h}" fill="url(#bg)"/>
  <rect width="{W}" height="{h}" fill="url(#grid)"/>
  <ellipse cx="{W/2}" cy="{h}" rx="{W*0.55}" ry="{h*0.75}" fill="url(#glow)">
    <animate attributeName="opacity" values="0.65;1;0.75;1;0.65" dur="6s" repeatCount="indefinite"/>
  </ellipse>"""


def sparks(n, h, top):
    out = []
    for _ in range(n):
        x = random.uniform(40, W - 40)
        drift = random.uniform(-40, 40)
        r = random.uniform(1.0, 2.8)
        dur = random.uniform(3.5, 7.5)
        delay = random.uniform(0, 6)
        rise = random.uniform(top, h * 0.6)
        color = random.choice(["#ffb347", "#ff8c1a", "#ff6a00", "#ffd27a"])
        out.append(
            f'  <circle cx="{x:.0f}" cy="{h + 5}" r="{r:.1f}" fill="{color}" opacity="0">\n'
            f'    <animate attributeName="cy" values="{h + 5};{rise:.0f}" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>\n'
            f'    <animate attributeName="cx" values="{x:.0f};{x + drift:.0f}" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>\n'
            f'    <animate attributeName="opacity" values="0;1;0.8;0" keyTimes="0;0.15;0.7;1" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>\n'
            f"  </circle>"
        )
    return "\n".join(out)


def shimmer_line(y, x1, x2, h=3):
    return f"""  <rect x="{x1}" y="{y}" width="{x2 - x1}" height="{h}" rx="1.5" fill="url(#ember)" opacity="0.9">
    <animate attributeName="opacity" values="0.55;1;0.55" dur="3s" repeatCount="indefinite"/>
  </rect>"""


# ---------------------------------------------------------------- header
H = 330
LINES = [
    "testing the tests",
    "engineering loops for AI coding agents",
    "building LLMs from first principles",
    "FORGE  /  Cupellum  /  SouL Flame",
    "coding since I was 14",
]
FS, CW = 24, 14.4           # font size, forced char width (textLength keeps it exact in every font)
X0, Y_T = 330, 262          # where typed text starts, baseline
TYPE, HOLD, ERASE = 0.055, 2.2, 0.025  # seconds per char typed / hold / seconds per char erased
GAP = 0.5

# build one global timeline so the cursor can follow every line
slots, t = [], 0.0
for line in LINES:
    n = len(line)
    start = t
    t += n * TYPE + HOLD + n * ERASE + GAP
    slots.append((start, n))
D = round(t, 3)  # full cycle


def kt(sec):
    return f"{min(sec / D, 1):.5f}"


typed, cur_times, cur_x = [], [0.0], [X0]
for i, ((start, n), line) in enumerate(zip(slots, LINES)):
    times, widths = [0.0], [0]
    for c in range(1, n + 1):                       # typing
        times.append(start + c * TYPE); widths.append(c * CW)
    hold_end = start + n * TYPE + HOLD
    for c in range(n - 1, -1, -1):                  # erasing
        times.append(hold_end + (n - c) * ERASE); widths.append(c * CW)
    cur_times += times[1:]; cur_x += [X0 + w + 2 for w in widths[1:]]
    base = n * CW if i == 0 else 0
    typed.append(f"""  <clipPath id="c{i}"><rect x="{X0}" y="{Y_T - 30}" height="40" width="{base:.1f}">
    <animate attributeName="width" calcMode="discrete" dur="{D}s" repeatCount="indefinite"
      keyTimes="{';'.join(kt(x) for x in times)}" values="{';'.join(f'{w:.1f}' for w in widths)}"/>
  </rect></clipPath>
  <text x="{X0}" y="{Y_T}" font-family="{MONO}" font-size="{FS}" fill="#e6edf3" textLength="{n * CW:.1f}" lengthAdjust="spacing" clip-path="url(#c{i})">{escape(line)}</text>""")

# de-duplicate cursor keyframes that share a time (keep the latest value)
merged = {}
for tm, x in zip(cur_times, cur_x):
    merged[round(tm, 4)] = x
ct = sorted(merged)
cursor = f"""  <rect y="{Y_T - 22}" width="12" height="26" fill="#ff8c1a" x="{X0 + 2}">
    <animate attributeName="x" calcMode="discrete" dur="{D}s" repeatCount="indefinite"
      keyTimes="{';'.join(kt(x) for x in ct)}" values="{';'.join(f'{merged[x]:.1f}' for x in ct)}"/>
    <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/>
  </rect>"""

header = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Soufiane Abdelouahab - Software Engineer and QA at AXA France">
  <title>Soufiane Abdelouahab - Software Engineer &amp; QA - AXA France</title>
{defs(H)}
{sparks(34, H, 30)}
  <g>
    <animate attributeName="opacity" values="0;1" dur="1.1s" fill="freeze"/>
    <animateTransform attributeName="transform" type="translate" values="0 14;0 0" dur="1.1s" fill="freeze"/>
    <text x="{W/2}" y="128" text-anchor="middle" font-family="{SANS}" font-size="66" font-weight="800" letter-spacing="1" fill="url(#title)">Soufiane Abdelouahab</text>
  </g>
  <g>
    <animate attributeName="opacity" values="0;0;1" keyTimes="0;0.4;1" dur="1.6s" fill="freeze"/>
    <text x="{W/2}" y="178" text-anchor="middle" font-family="{SANS}" font-size="26" font-weight="600" letter-spacing="3" fill="#c9d1d9">SOFTWARE ENGINEER &amp; QA  <tspan fill="#ff8c1a">/</tspan>  AXA FRANCE</text>
  </g>
  <rect x="{W/2 - 230}" y="200" width="460" height="3" rx="1.5" fill="url(#ember)">
    <animate attributeName="x" values="{W/2};{W/2};{W/2 - 230}" keyTimes="0;0.4;1" dur="2s" fill="freeze"/>
    <animate attributeName="width" values="0;0;460" keyTimes="0;0.4;1" dur="2s" fill="freeze"/>
  </rect>
  <text x="{X0 - 34}" y="{Y_T}" font-family="{MONO}" font-size="{FS}" font-weight="700" fill="#ff8c1a">&gt;</text>
{chr(10).join(typed)}
{cursor}
{shimmer_line(H - 4, 0, W)}
</svg>
"""
(OUT / "header.svg").write_text(header, encoding="utf-8")

# ---------------------------------------------------------------- footer
FH = 150
footer = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {FH}" width="{W}" height="{FH}" role="img" aria-label="Build the tools that build everything else">
{defs(FH)}
{sparks(18, FH, 10)}
{shimmer_line(0, 0, W)}
  <text x="{W/2}" y="{FH/2 + 8}" text-anchor="middle" font-family="{MONO}" font-size="22" fill="#c9d1d9" letter-spacing="2">build the tools that build everything else</text>
  <text x="{W/2}" y="{FH/2 + 40}" text-anchor="middle" font-family="{SANS}" font-size="14" fill="#8b949e" letter-spacing="4">PROJECT HEPHAESTUS</text>
</svg>
"""
(OUT / "footer.svg").write_text(footer, encoding="utf-8")
print(f"header cycle {D}s, {len(LINES)} lines; wrote {OUT/'header.svg'} and {OUT/'footer.svg'}")


# ---------------------------------------------------------------- section titles
def section(slug, title, sub):
    h = 90
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{escape(title)}">
{defs(h)}
{sparks(8, h, 5)}
  <text x="40" y="50" font-family="{SANS}" font-size="30" font-weight="800" letter-spacing="4" fill="url(#title)">{escape(title)}</text>
  <text x="40" y="75" font-family="{MONO}" font-size="15" fill="#8b949e">{escape(sub)}</text>
  <rect x="40" y="{h - 4}" width="{W - 80}" height="2" fill="url(#ember)" opacity="0.9">
    <animate attributeName="opacity" values="0.5;1;0.5" dur="3s" repeatCount="indefinite"/>
  </rect>
</svg>
"""
    (OUT / f"section-{slug}.svg").write_text(svg, encoding="utf-8")


section("about", "ABOUT", "class Soufiane  # software engineer & QA")
section("hephaestus", "PROJECT HEPHAESTUS", "build the tools that build everything else")
section("forge-log", "FROM THE FORGE", "latest commits across Project Hephaestus, refreshed daily")
section("stack", "TECH STACK", "what I build and test with")
section("activity", "GITHUB ACTIVITY", "commits, streaks and a hungry snake")
print("wrote 5 section titles")
