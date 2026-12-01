#!/usr/bin/env python3
"""Generates the animated SVG assets used by README.md.

Run from the repository root:  python3 tools/build_assets.py

Everything is plain SVG + CSS animation: no scripts, no external requests, so it
renders inside GitHub's <img> sandbox. Animations switch off for visitors who
ask for reduced motion (prefers-reduced-motion).
"""
import html
import math
import pathlib
import random

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- palette
BG0, BG1, BG2 = "#070b14", "#0c1424", "#111c33"
TEAL, AMBER, PINK, VIOLET, GREEN, RED = "#5eead4", "#fbbf24", "#f472b6", "#a78bfa", "#86efac", "#fb7185"
TEXT, SOFT, MUTED = "#e6edf7", "#b4c2da", "#7d8fb0"
COLORS = {"teal": TEAL, "amber": AMBER, "pink": PINK, "violet": VIOLET, "green": GREEN, "red": RED}

MONO = "'JetBrains Mono','SFMono-Regular',ui-monospace,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Inter','Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"


def esc(s):
    return html.escape(s, quote=False)


GRADS = "".join(
    f'<radialGradient id="g-{n}"><stop offset="0" stop-color="{c}" stop-opacity=".85"/>'
    f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    for n, c in COLORS.items()
)

BASE_CSS = f"""
.mono{{font-family:{MONO}}}.sans{{font-family:{SANS}}}
@keyframes drift{{0%,100%{{transform:translate(0,0)}}25%{{transform:translate(var(--x1),var(--y1))}}50%{{transform:translate(var(--x2),var(--y2))}}75%{{transform:translate(var(--x3),var(--y3))}}}}
@keyframes pulse{{0%,100%{{opacity:.3;transform:scale(1)}}50%{{opacity:1;transform:scale(1.45)}}}}
@keyframes twinkle{{0%,100%{{opacity:.1}}50%{{opacity:.85}}}}
@keyframes chipglow{{0%,100%{{stroke-opacity:.25}}50%{{stroke-opacity:.85}}}}
.d{{animation:drift var(--t) ease-in-out infinite;animation-delay:var(--dl)}}
.p{{transform-box:fill-box;transform-origin:center;animation:pulse var(--pt) ease-in-out infinite;animation-delay:var(--pd)}}
.tw{{animation:twinkle var(--t) ease-in-out infinite;animation-delay:var(--dl)}}
.chip rect{{animation:chipglow 7s ease-in-out infinite;animation-delay:var(--cd)}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def svg(w, h, title, desc, body, css="", defs=""):
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
        f"<defs>{GRADS}{defs}</defs><style>{BASE_CSS}{css}</style>{body}</svg>\n"
    )


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"{name:18s} {len(content) / 1024:6.1f} KiB")


# ---------------------------------------------------------------- helpers
def creature(rng, x, y, r, color, amp, t=(14, 26)):
    """A glowing dot that wanders around (x, y). Equal rules for every creature."""
    pts = [(rng.uniform(-amp, amp), rng.uniform(-amp * 0.55, amp * 0.55)) for _ in range(3)]
    vars_ = "".join(f"--x{i + 1}:{px:.0f}px;--y{i + 1}:{py:.0f}px;" for i, (px, py) in enumerate(pts))
    dur = rng.uniform(*t)
    style = f"--t:{dur:.1f}s;--dl:-{rng.uniform(0, dur):.1f}s;{vars_}"
    pt = rng.uniform(2.5, 5)
    return (
        f'<g class="d" style="{style}">'
        f'<circle class="p" cx="{x:.1f}" cy="{y:.1f}" r="{r * 3.4:.1f}" fill="url(#g-{color})" '
        f'style="--pt:{pt:.1f}s;--pd:-{rng.uniform(0, pt):.1f}s"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{COLORS[color]}"/></g>'
    )


def colony(rng, cx, cy, n, color, spread, amp, rmin=2.2, rmax=3.8):
    out = []
    for _ in range(n):
        a, d = rng.uniform(0, math.tau), rng.uniform(0, spread)
        out.append(creature(rng, cx + math.cos(a) * d * 1.5, cy + math.sin(a) * d * 0.55, rng.uniform(rmin, rmax), color, amp))
    return "".join(out)


def food(rng, x0, x1, y0, y1, n):
    out = []
    for _ in range(n):
        d = rng.uniform(3, 7)
        out.append(
            f'<circle class="tw" cx="{rng.uniform(x0, x1):.0f}" cy="{rng.uniform(y0, y1):.0f}" r="{rng.uniform(.9, 1.5):.1f}" '
            f'fill="{GREEN}" style="--t:{d:.1f}s;--dl:-{rng.uniform(0, d):.1f}s"/>'
        )
    return "".join(out)


def chips(x, y, items, color=TEAL, h=22, gap=8, fs=12, cw=7.25, pad=20, start=0.0):
    out, cx = [], x
    for i, t in enumerate(items):
        w = len(t) * cw + pad
        out.append(
            f'<g class="chip" style="--cd:{start + i * 0.55:.2f}s">'
            f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{color}" fill-opacity=".08" '
            f'stroke="{color}" stroke-opacity=".3"/>'
            f'<text class="mono" x="{cx + w / 2:.1f}" y="{y + h / 2 + 4}" font-size="{fs}" text-anchor="middle" fill="{TEXT}">{esc(t)}</text></g>'
        )
        cx += w + gap
    return "".join(out), cx


def frame(w, h, rx=18):
    return (
        f'<linearGradient id="fr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG0}"/></linearGradient>'
        f'<linearGradient id="fb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TEAL}" stop-opacity=".5"/>'
        f'<stop offset=".5" stop-color="{VIOLET}" stop-opacity=".25"/><stop offset="1" stop-color="{PINK}" stop-opacity=".5"/></linearGradient>'
    ), (
        f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" fill="url(#fr)" stroke="url(#fb)" stroke-width="1.5"/>'
    )


# ---------------------------------------------------------------- hero
def hero():
    rng = random.Random(7)
    W, H = 880, 300
    lines = [
        "worlds that live even when nobody is looking",
        "the player is one creature among many",
        "rules are data, not walls",
        "the book reads the reader, and keeps the secret on the device",
    ]
    T = 16
    css = f"""
@keyframes ln{{0%{{opacity:0}}1.5%{{opacity:1}}23.5%{{opacity:1}}25%{{opacity:0}}100%{{opacity:0}}}}
@keyframes ch{{0%{{opacity:0}}.3%{{opacity:1}}24%{{opacity:1}}25%{{opacity:0}}100%{{opacity:0}}}}
@keyframes mist{{0%,100%{{transform:translateX(-50px)}}50%{{transform:translateX(50px)}}}}
@keyframes glow{{0%,100%{{opacity:.25}}50%{{opacity:.6}}}}
.ln{{animation:ln {T}s linear infinite both}}
.c{{animation:ch {T}s linear infinite both}}
.mist{{animation:mist 22s ease-in-out infinite}}
.tg{{animation:glow 5s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{.ln:not(.first){{display:none}}}}
"""
    defs = (
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG0}"/><stop offset=".6" stop-color="#0b1626"/><stop offset="1" stop-color="#0d2030"/></linearGradient>'
        f'<radialGradient id="core" cx=".5" cy=".55" r=".55"><stop offset="0" stop-color="{TEAL}" stop-opacity=".22"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="ttl" gradientUnits="userSpaceOnUse" x1="250" y1="0" x2="630" y2="0"><stop offset="0" stop-color="{TEAL}"/><stop offset=".55" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
        '<filter id="b8" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>'
        '<filter id="b20" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="18"/></filter>'
    )
    b = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/><rect width="{W}" height="{H}" fill="url(#core)"/>']
    # stars
    for _ in range(46):
        d = rng.uniform(3, 9)
        b.append(
            f'<circle class="tw" cx="{rng.uniform(8, W - 8):.0f}" cy="{rng.uniform(6, 120):.0f}" r="{rng.uniform(.5, 1.3):.1f}" fill="#cfe3ff" '
            f'style="--t:{d:.1f}s;--dl:-{rng.uniform(0, d):.1f}s"/>'
        )
    # mist
    b.append(f'<g class="mist" filter="url(#b20)"><ellipse cx="300" cy="238" rx="190" ry="20" fill="{TEAL}" opacity=".16"/><ellipse cx="620" cy="250" rx="200" ry="18" fill="{VIOLET}" opacity=".16"/></g>')
    # far cliffs
    b.append('<path d="M0,0 L190,0 C165,40 190,78 150,120 C118,152 160,196 112,240 C90,262 100,282 74,300 L0,300 Z" fill="#0e1a2e"/>')
    b.append('<path d="M880,0 L690,0 C716,46 684,82 728,124 C760,158 718,204 770,244 C792,266 776,284 804,300 L880,300 Z" fill="#0e1a2e"/>')
    # life
    b.append(food(rng, 130, 750, 195, 262, 34))
    b.append(colony(rng, 215, 238, 8, "teal", 44, 34))
    b.append(colony(rng, 440, 244, 8, "amber", 44, 34))
    b.append(colony(rng, 670, 236, 8, "pink", 44, 34))
    b.append(colony(rng, 330, 215, 4, "violet", 90, 48, 1.6, 2.4))
    b.append(colony(rng, 560, 214, 4, "violet", 90, 48, 1.6, 2.4))
    for x, y in ((70, 70), (105, 150), (800, 90), (770, 160), (150, 60), (735, 55)):
        b.append(creature(rng, x, y, rng.uniform(1.6, 2.6), rng.choice(["violet", "teal", "pink"]), 22, (10, 20)))
    # near cliffs + ground
    b.append('<path d="M0,0 L100,0 C84,52 110,92 74,142 C52,172 78,218 46,300 L0,300 Z" fill="#09111f"/>')
    b.append('<path d="M880,0 L782,0 C798,54 772,98 808,148 C830,178 804,224 834,300 L880,300 Z" fill="#09111f"/>')
    b.append(f'<path d="M0,300 L0,268 C90,256 170,278 290,272 C410,266 490,282 610,274 C730,266 810,280 880,264 L880,300 Z" fill="{BG0}"/>')
    # title
    b.append(f'<text class="sans tg" x="440" y="128" font-size="64" font-weight="800" letter-spacing="8" text-anchor="middle" fill="{TEAL}" filter="url(#b8)">PELMENAP</text>')
    b.append(f'<text class="sans" x="440" y="128" font-size="64" font-weight="800" letter-spacing="8" text-anchor="middle" fill="url(#ttl)">PELMENAP</text>')
    b.append(f'<text class="sans" x="440" y="162" font-size="15" letter-spacing="1.2" text-anchor="middle" fill="{SOFT}">Unity · .NET · TypeScript — building worlds, engines and tools</text>')
    # typed, rotating philosophy lines
    for i, ln in enumerate(lines):
        chars = "".join(
            f'<tspan class="c" style="animation-delay:{i * 4 + c * 0.055:.3f}s">{esc(ch) if ch != " " else "&#160;"}</tspan>'
            for c, ch in enumerate(ln)
        )
        b.append(
            f'<text class="mono ln{" first" if i == 0 else ""}" style="animation-delay:{i * 4}s" x="440" y="206" font-size="18" text-anchor="middle" fill="{TEXT}">'
            f'<tspan fill="{AMBER}">$&#160;</tspan>{chars}</text>'
        )
    write("hero.svg", svg(W, H, "PELMENAP", "Animated banner: colonies of glowing creatures wander a dark ravine while philosophy lines are typed out.", "".join(b), css, defs))


# ---------------------------------------------------------------- divider / footer
def divider():
    W, H = 880, 28
    b = [
        f'<linearGradient id="dl" x1="0" x2="1"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset=".5" stop-color="{VIOLET}" stop-opacity=".6"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>'
    ]
    css = "@keyframes run{0%{transform:translateX(-30px);opacity:0}10%,90%{opacity:1}100%{transform:translateX(880px);opacity:0}}.r{animation:run var(--t) linear infinite;animation-delay:var(--dl)}"
    body = [f'<rect x="0" y="13.5" width="{W}" height="1.5" fill="url(#dl)"/>']
    for i, (c, t) in enumerate(((TEAL, 7), (PINK, 9), (AMBER, 11))):
        body.append(
            f'<g class="r" style="--t:{t}s;--dl:-{i * 3.1:.1f}s"><circle cx="0" cy="14" r="7" fill="url(#g-{[k for k, v in COLORS.items() if v == c][0]})"/><circle cx="0" cy="14" r="2.2" fill="{c}"/></g>'
        )
    body.append(f'<rect x="436" y="10" width="8" height="8" rx="1.5" transform="rotate(45 440 14)" fill="{BG0}" stroke="{VIOLET}" stroke-opacity=".8"/>')
    write("divider.svg", svg(W, H, "", "Decorative divider with light pulses travelling along a line.", "".join(body), css, b[0]))


def footer():
    rng = random.Random(21)
    W, H = 880, 170
    css = "@keyframes glow{0%,100%{opacity:.55}50%{opacity:1}}.tg{animation:glow 6s ease-in-out infinite}"
    b = [f'<rect width="{W}" height="{H}" rx="18" fill="url(#sky)"/>']
    defs = f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG0}"/></linearGradient><clipPath id="cp"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
    inner = [food(rng, 20, 860, 20, 130, 30)]
    inner.append(colony(rng, 160, 108, 6, "teal", 60, 34))
    inner.append(colony(rng, 440, 112, 6, "amber", 80, 34))
    inner.append(colony(rng, 720, 108, 6, "pink", 60, 34))
    inner.append(f'<path d="M0,170 L0,138 C120,126 220,148 360,142 C500,136 600,152 740,142 C800,138 850,140 880,132 L880,170 Z" fill="{BG0}"/>')
    inner.append(f'<text class="mono tg" x="440" y="82" font-size="16" text-anchor="middle" fill="{SOFT}">the world lives even when nobody is looking</text>')
    inner.append(f'<text class="mono" x="440" y="158" font-size="11" letter-spacing="3" text-anchor="middle" fill="{MUTED}">NOBODY IS IN CHARGE</text>')
    b.append(f'<g clip-path="url(#cp)">{"".join(inner)}</g>')
    b.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{TEAL}" stroke-opacity=".18"/>')
    write("footer.svg", svg(W, H, "The world lives even when nobody is looking", "Footer: colonies of creatures keep living under a closing line.", "".join(b), css, defs))


# ---------------------------------------------------------------- project cards
def card_ravine():
    rng = random.Random(3)
    W, H = 880, 270
    d, f = frame(W, H)
    b = [f]
    b.append(f'<text class="mono" x="36" y="48" font-size="12" letter-spacing="2" fill="{TEAL}">FLAGSHIP · UNITY 6 · C#</text>')
    b.append(f'<text class="sans" x="36" y="90" font-size="36" font-weight="800" fill="{TEXT}">The Ravine</text>')
    for i, t in enumerate(("An open-source artificial-life sandbox where humans and", "AI agents live in one world under the same rules.")):
        b.append(f'<text class="sans" x="36" y="{118 + i * 21}" font-size="15" fill="{SOFT}">{esc(t)}</text>')
    for i, t in enumerate((
        "one shared neural brain per colony (LSTM + online RL)",
        "infinite streamed world on Burst jobs, zero-alloc hot paths",
        "the player is one creature among many, no hidden powers",
    )):
        y = 172 + i * 24
        b.append(f'<text class="sans" x="36" y="{y}" font-size="13.5" fill="{SOFT}"><tspan fill="{AMBER}">◆&#160;&#160;</tspan>{esc(t)}</text>')
    c, _ = chips(36, 232, ["Unity 6", "Netcode", "Burst", "R3", "Apache-2.0"])
    b.append(c)
    # mini world
    X, Y, MW, MH = 520, 26, 324, 218
    d += (
        f'<clipPath id="mw"><rect x="{X}" y="{Y}" width="{MW}" height="{MH}" rx="14"/></clipPath>'
        f'<radialGradient id="mwg" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#12304a"/><stop offset="1" stop-color="{BG0}"/></radialGradient>'
    )
    w = [f'<rect x="{X}" y="{Y}" width="{MW}" height="{MH}" fill="url(#mwg)"/>']
    w.append(food(rng, X + 12, X + MW - 12, Y + 12, Y + MH - 12, 38))
    w.append(colony(rng, X + 90, Y + 70, 8, "teal", 40, 28, 2.6, 4))
    w.append(colony(rng, X + 230, Y + 80, 8, "amber", 40, 28, 2.6, 4))
    w.append(colony(rng, X + 150, Y + 160, 8, "pink", 50, 30, 2.6, 4))
    # the player: same size, same rules, just a ring and a label
    px, py = X + 170, Y + 110
    w.append(
        f'<g class="d" style="--t:18s;--dl:-4s;--x1:30px;--y1:-18px;--x2:-26px;--y2:22px;--x3:-40px;--y3:-10px">'
        f'<circle class="p" cx="{px}" cy="{py}" r="12" fill="none" stroke="{TEXT}" stroke-opacity=".8" stroke-dasharray="3 3" style="--pt:3s;--pd:0s"/>'
        f'<circle cx="{px}" cy="{py}" r="3.4" fill="{TEXT}"/>'
        f'<text class="mono" x="{px + 16}" y="{py - 12}" font-size="11" fill="{TEXT}" fill-opacity=".9">you</text></g>'
    )
    b.append(f'<g clip-path="url(#mw)">{"".join(w)}</g>')
    b.append(f'<rect x="{X}" y="{Y}" width="{MW}" height="{MH}" rx="14" fill="none" stroke="{TEAL}" stroke-opacity=".3"/>')
    write("card-ravine.svg", svg(W, H, "The Ravine", "Card for The Ravine, an open-source artificial-life sandbox in Unity. Colonies of creatures wander; the player is one creature among them.", "".join(b), "", d))


def _half_card(name, title, label, lines, chip_items, strip, desc):
    W, H = 436, 250
    d, f = frame(W, H, 16)
    b = [f]
    b.append(f'<text class="mono" x="28" y="40" font-size="12" letter-spacing="2" fill="{TEAL}">{esc(label)}</text>')
    b.append(f'<text class="sans" x="28" y="78" font-size="27" font-weight="800" fill="{TEXT}">{esc(title)}</text>')
    for i, t in enumerate(lines):
        b.append(f'<text class="sans" x="28" y="{104 + i * 20}" font-size="13.5" fill="{SOFT}">{esc(t)}</text>')
    s_body, s_css, s_defs = strip
    b.append(s_body)
    c, _ = chips(28, 214, chip_items, fs=11.5, cw=6.9, pad=18)
    b.append(c)
    write(name, svg(W, H, title, desc, "".join(b), s_css, d + s_defs))


def card_book():
    rng = random.Random(11)
    x0, y0 = 28, 146
    words, idx = [], 0
    for row in range(3):
        x = x0
        while True:
            w = rng.choice((22, 30, 38, 46, 56))
            if x + w > 288:
                break
            words.append((x, y0 + row * 17, w, idx))
            x += w + 8
            idx += 1
    T = 12
    css = f"""
@keyframes lit{{0%{{fill:#22304a}}1.2%{{fill:{AMBER}}}4%{{fill:{AMBER}}}7%{{fill:#586b90}}95%{{fill:#586b90}}100%{{fill:#22304a}}}}
@keyframes flip{{0%,100%{{transform:rotate(-8deg)}}50%{{transform:rotate(-2deg) translateY(-3px)}}}}
@keyframes lock{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
.w{{fill:#22304a;animation:lit {T}s ease-in-out infinite both}}
.card{{transform-box:fill-box;transform-origin:center;animation:flip 5s ease-in-out infinite}}
.lk{{animation:lock 4s ease-in-out infinite}}
"""
    parts = [f'<rect class="w" x="{x}" y="{y}" width="{w}" height="8" rx="4" style="animation-delay:{i * 0.42:.2f}s"/>' for x, y, w, i in words]
    # a card that changes how the story is understood
    parts.append(
        f'<g class="card"><rect x="316" y="148" width="26" height="36" rx="5" fill="{AMBER}" fill-opacity=".1" stroke="{AMBER}" stroke-opacity=".8"/>'
        f'<text class="sans" x="329" y="172" font-size="16" text-anchor="middle" fill="{AMBER}">✦</text></g>'
    )
    # the device keeps the secret
    parts.append(
        f'<g class="lk"><rect x="358" y="142" width="40" height="56" rx="7" fill="none" stroke="{TEAL}" stroke-opacity=".8" stroke-width="1.5"/>'
        f'<rect x="368" y="165" width="20" height="14" rx="2.5" fill="{TEAL}"/>'
        f'<path d="M372,165 v-5 a6,6 0 0 1 12,0 v5" fill="none" stroke="{TEAL}" stroke-width="1.8"/></g>'
    )
    _half_card(
        "card-book.svg", "Gamified Book Engine", "ENGINE · PWA · EPUB · PRINT",
        ["A book that quietly notices how it is read,", "and keeps that secret on the reader's device."],
        ["TypeScript", "Capacitor", "Typst", "pnpm"], ("".join(parts), css, ""),
        "Card for Gamified Book Engine. Words of a paragraph light up one by one as if being read; a card glyph and a locked phone stand for cards and on-device privacy.",
    )


def card_siem():
    xs = [46, 132, 218, 304, 390]
    labels = ["event", "normalize", "store", "detect", "alert"]
    y = 164
    dx = xs[-1] - xs[0]
    css = f"""
@keyframes flow{{0%{{transform:translateX(0);opacity:0}}8%{{opacity:1}}92%{{opacity:1}}100%{{transform:translateX({dx}px);opacity:0}}}}
@keyframes alert{{0%,86%{{opacity:0;transform:scale(1)}}90%{{opacity:.95}}100%{{opacity:0;transform:scale(3)}}}}
.pk{{animation:flow var(--t) linear infinite;animation-delay:var(--dl)}}
.al{{transform-box:fill-box;transform-origin:center;animation:alert 6s ease-out infinite;animation-delay:-1.5s}}
"""
    p = [f'<linearGradient id="pl" x1="0" x2="1"><stop offset="0" stop-color="{TEAL}"/><stop offset=".75" stop-color="{VIOLET}"/><stop offset="1" stop-color="{RED}"/></linearGradient>']
    p.append(f'<rect x="{xs[0]}" y="{y - 1}" width="{dx}" height="2" fill="url(#pl)" opacity=".5"/>')
    for i, (x, l) in enumerate(zip(xs, labels)):
        col = RED if i == 4 else TEAL
        p.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{BG0}" stroke="{col}" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="3" fill="{col}"/>')
        p.append(f'<text class="mono" x="{x}" y="{y + 28}" font-size="11" text-anchor="middle" fill="{MUTED}">{l}</text>')
    p.append(f'<circle class="al" cx="{xs[-1]}" cy="{y}" r="10" fill="none" stroke="{RED}" stroke-width="2"/>')
    for i in range(4):
        p.append(f'<rect class="pk" x="{xs[0] - 4}" y="{y - 4}" width="8" height="8" rx="2" fill="{TEAL}" style="--t:3.2s;--dl:-{i * 0.8:.1f}s"/>')
    p.append(f'<rect class="pk" x="{xs[0] - 5}" y="{y - 5}" width="10" height="10" rx="2" fill="{RED}" style="--t:6s;--dl:-1.5s"/>')
    _half_card(
        "card-siem.svg", "LocalSIEM", "SECURITY · .NET 10 · REACT",
        ["Educational SIEM that runs on a single PC:", "event → detection → alert → incident → analytics."],
        ["ASP.NET Core", "PostgreSQL", "SignalR", "React"], ("".join(p), css, ""),
        "Card for LocalSIEM, an educational SIEM. Event packets flow through normalize, store and detect stages; one red packet ends in an alert pulse.",
    )


# ---------------------------------------------------------------- pillars
def pillars():
    rng = random.Random(5)
    W, H = 880, 232
    pw, gap = 205, 20
    items = [
        ("Absolute freedom", ["Rules are part of the world,", "so they may change too."], TEAL),
        ("Equality", ["No hidden powers: not for", "players, creatures or AI."], AMBER),
        ("Emergence", ["Don't script what can", "emerge by itself."], PINK),
        ("Honesty", ["Reader data stays on the", "device. No fake security."], VIOLET),
    ]
    css = """
@keyframes esc{0%{transform:translate(0,0);opacity:0}12%{opacity:1}70%{opacity:1}100%{transform:translate(var(--ex),var(--ey));opacity:0}}
@keyframes eq{0%,100%{transform:scale(1);opacity:.45}50%{transform:scale(1.35);opacity:1}}
@keyframes form{0%,100%{transform:translate(var(--sx),var(--sy))}50%{transform:translate(0,0)}}
@keyframes orb{to{transform:rotate(360deg)}}
.es{animation:esc 5.5s ease-out infinite;animation-delay:var(--dl)}
.eq{transform-box:fill-box;transform-origin:center;animation:eq 3.6s ease-in-out infinite;animation-delay:var(--dl)}
.fm{animation:form 9s ease-in-out infinite;animation-delay:var(--dl)}
.or{animation:orb 9s linear infinite}
"""
    b = []
    for i, (title, cap, col) in enumerate(items):
        x = i * (pw + gap)
        cx, cy = x + pw / 2, 70
        b.append(f'<rect x="{x + .75}" y=".75" width="{pw - 1.5}" height="{H - 1.5}" rx="16" fill="url(#fr)" stroke="{col}" stroke-opacity=".35" stroke-width="1.5"/>')
        if i == 0:  # freedom: dots leave the box
            b.append(f'<rect x="{cx - 34}" y="{cy - 34}" width="68" height="68" rx="6" fill="none" stroke="{col}" stroke-opacity=".6" stroke-dasharray="4 4"/>')
            for k in range(7):
                a = k / 7 * math.tau + .4
                ex, ey = math.cos(a) * 62, math.sin(a) * 52
                b.append(
                    f'<circle class="es" cx="{cx + math.cos(a) * 12:.1f}" cy="{cy + math.sin(a) * 12:.1f}" r="3" fill="{col}" '
                    f'style="--ex:{ex:.0f}px;--ey:{ey:.0f}px;--dl:-{k * 0.8:.1f}s"/>'
                )
        elif i == 1:  # equality: same circles, one ring, a wave passes through all
            for k in range(5):
                px = cx - 60 + k * 30
                b.append(f'<circle class="eq" cx="{px}" cy="{cy}" r="9" fill="{col}" style="--dl:{k * 0.35:.2f}s"/>')
            b.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="none" stroke="{TEXT}" stroke-opacity=".75" stroke-dasharray="3 3"/>')
        elif i == 2:  # emergence: noise condenses into a ring
            for k in range(16):
                a = k / 16 * math.tau
                sx, sy = rng.uniform(-60, 60), rng.uniform(-40, 40)
                b.append(
                    f'<circle class="fm" cx="{cx + math.cos(a) * 30:.1f}" cy="{cy + math.sin(a) * 30:.1f}" r="3" fill="{col}" '
                    f'style="--sx:{sx:.0f}px;--sy:{sy:.0f}px;--dl:-{rng.uniform(0, 1):.2f}s"/>'
                )
        else:  # honesty: data orbits inside a device that holds the lock
            b.append(f'<rect x="{cx - 24}" y="{cy - 40}" width="48" height="80" rx="9" fill="none" stroke="{col}" stroke-opacity=".8" stroke-width="1.5"/>')
            b.append(f'<g class="or" style="transform-origin:{cx}px {cy}px">' + "".join(
                f'<circle cx="{cx + math.cos(k * 2.094) * 17:.1f}" cy="{cy + math.sin(k * 2.094) * 17:.1f}" r="2.4" fill="{col}"/>' for k in range(3)
            ) + "</g>")
            b.append(f'<rect x="{cx - 7}" y="{cy - 2}" width="14" height="11" rx="2" fill="{col}"/><path d="M{cx - 4},{cy - 2} v-4 a4,4 0 0 1 8,0 v4" fill="none" stroke="{col}" stroke-width="1.8"/>')
        b.append(f'<text class="sans" x="{cx}" y="146" font-size="17" font-weight="700" text-anchor="middle" fill="{TEXT}">{esc(title)}</text>')
        for j, t in enumerate(cap):
            b.append(f'<text class="sans" x="{cx}" y="{172 + j * 19}" font-size="12.5" text-anchor="middle" fill="{SOFT}">{esc(t)}</text>')
    d, _ = frame(W, H)
    write("pillars.svg", svg(W, H, "Four pillars", "Four animated pillars: absolute freedom, equality, emergence and honesty.", "".join(b), css, d))


# ---------------------------------------------------------------- stack
def stack():
    groups = [
        ("GAMES & SIM", TEAL, ["Unity 6", "C#", "URP", "Netcode", "Burst", "Jobs", "UniTask", "R3", "LitMotion", "MemoryPack"]),
        ("AI & WORLDS", PINK, ["LSTM", "Online RL", "Wave Function Collapse", "Local LLM", "Procedural audio", "Rive script"]),
        ("BACKEND", AMBER, [".NET 10", "ASP.NET Core", "EF Core", "PostgreSQL", "SignalR", "Docker", "Testcontainers"]),
        ("WEB & MOBILE", VIOLET, ["TypeScript", "React", "Vite", "Tailwind", "PWA", "Capacitor", "ECharts", "Node.js", "pnpm"]),
        ("TOOLING", GREEN, ["Python", "Typst", "EPUB", "Git", "Markdown"]),
    ]
    W, left, rowh, top = 880, 150, 40, 24
    rows, ycur = [], top
    for gi, (name, col, items) in enumerate(groups):
        # wrap chips
        lines, cur, cx = [], [], left
        for t in items:
            w = len(t) * 7.25 + 20
            if cx + w > W - 24:
                lines.append(cur)
                cur, cx = [], left
            cur.append(t)
            cx += w + 8
        lines.append(cur)
        rows.append((name, col, lines, ycur))
        ycur += len(lines) * rowh + 8
    H = ycur + 8
    d, f = frame(W, H)
    b = [f]
    for gi, (name, col, lines, y) in enumerate(rows):
        b.append(f'<text class="mono" x="28" y="{y + 19}" font-size="12" letter-spacing="2" fill="{col}">{esc(name)}</text>')
        k = 0
        for li, line in enumerate(lines):
            c, _ = chips(left, y + li * rowh + 4, line, col, start=gi * 0.7 + k * 0.1)
            b.append(c)
            k += len(line)
        if gi < len(rows) - 1:
            sy = y + len(lines) * rowh + 3
            b.append(f'<line x1="28" y1="{sy}" x2="{W - 28}" y2="{sy}" stroke="{TEXT}" stroke-opacity=".06"/>')
    write("stack.svg", svg(W, H, "Tech stack", "Technologies grouped by area: games and simulation, AI, backend, web and mobile, tooling.", "".join(b), "", d))


if __name__ == "__main__":
    hero()
    divider()
    footer()
    card_ravine()
    card_book()
    card_siem()
    pillars()
    stack()
