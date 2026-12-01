#!/usr/bin/env python3
"""Generates the SVG assets used by README.md.

Run from the repository root:  python3 tools/build_assets.py

The look follows the UI style of The Ravine (docs/UI_STYLE.md there): thin 1 px
contours, viewfinder corner brackets, a 4 px grid, square corners, monospaced
telemetry, an earthy neutral base and muted pigments of one brightness. No glow,
gradients, blur or shadows. The only things that move are the ones that are
alive: creatures in the world, and the signal in the pipeline.

No scripts and no external requests, so the files render inside GitHub's <img>
sandbox. Motion switches off for visitors who ask for reduced motion.
"""
import html
import pathlib
import random

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- tokens
# Mirrors the naming of Assets/Resources/UI/DesignTokens.uss (--ravine-*).
# Accents share one CIE L* (64) so no pigment shouts; text pairs reach 4.5:1.
BG_BACKDROP = "#0e0d0a"
SURFACE_CANVAS = "#100f0b"
SURFACE_PANEL = "#15140f"
SURFACE_SLOT = "#1b1913"
SURFACE_ELEVATED = "#22201a"
BORDER_SUBTLE = "#2f2c23"
BORDER_FRAME = "#4a463a"
RETICLE_BRACKET = "#8a8472"
RETICLE_ACTIVE = "#e0dbc9"
INK_PRIMARY = "#e0dbc9"
INK_SECONDARY = "#aaa491"
INK_MUTED = "#8a8573"
ZONE_EQUIP = "#b7965f"  # ochre   (web)
ZONE_POUCH = "#7da584"  # moss    (world, games, AI)
ZONE_CRAFT = "#859eb9"  # lapis   (backend)
ZONE_BAG = "#8a8472"  # stone   (tooling)
SIGNAL_REFUSAL = "#d58773"  # cinnabar, reserved for the alert

MONO = "'JetBrains Mono','IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Inter','IBM Plex Sans','Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"

BASE_CSS = f"""
.mono{{font-family:{MONO};font-variant-numeric:tabular-nums}}.sans{{font-family:{SANS}}}
@keyframes drift{{0%,100%{{transform:translate(0,0)}}25%{{transform:translate(var(--x1),var(--y1))}}50%{{transform:translate(var(--x2),var(--y2))}}75%{{transform:translate(var(--x3),var(--y3))}}}}
.d{{animation:drift var(--t) ease-in-out infinite;animation-delay:var(--dl)}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def esc(s):
    return html.escape(s, quote=False)


def svg(w, h, title, desc, body, css=""):
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
        f"<style>{BASE_CSS}{css}</style>{body}</svg>\n"
    )


def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"{name:18s} {len(content) / 1024:6.1f} KiB")


# ---------------------------------------------------------------- primitives
def text(x, y, s, size, fill, family="sans", anchor="start", weight=None, ls=None):
    extra = (f' font-weight="{weight}"' if weight else "") + (f' letter-spacing="{ls}"' if ls else "")
    return f'<text class="{family}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{extra}>{esc(s)}</text>'


def title(x, y, s):
    """Window or section title: monospace, bold, upper case, 1 px spacing."""
    return text(x, y, s.upper(), 14, INK_PRIMARY, "mono", weight=700, ls=1)


def brackets(x, y, w, h, arm, color, sw=1):
    """Viewfinder corner brackets: the signature mark of slots and windows."""
    o = sw / 2
    x0, y0, x1, y1 = x + o, y + o, x + w - o, y + h - o
    d = (
        f"M{x0},{y0 + arm}V{y0}H{x0 + arm}M{x1 - arm},{y0}H{x1}V{y0 + arm}"
        f"M{x1},{y1 - arm}V{y1}H{x1 - arm}M{x0 + arm},{y1}H{x0}V{y1 - arm}"
    )
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="square" shape-rendering="crispEdges"/>'


def window(x, y, w, h, zone, fill=SURFACE_PANEL):
    """A window: 1 px frame, 10 px brackets in the colour of its zone."""
    return (
        f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" fill="{fill}" stroke="{BORDER_SUBTLE}" shape-rendering="crispEdges"/>'
        + brackets(x, y, w, h, 10, zone)
    )


def slots(x, y, items, zone, h=24, gap=8, cw=7.2, pad=24):
    """Tags as inventory slots: surface step plus 6 px brackets."""
    out, cx = [], x
    for t in items:
        w = int((len(t) * cw + pad) // 4 + 1) * 4
        out.append(
            f'<rect x="{cx}" y="{y}" width="{w}" height="{h}" fill="{SURFACE_SLOT}"/>'
            + brackets(cx, y, w, h, 6, zone)
            + text(cx + w / 2, y + h / 2 + 4, t, 12, INK_PRIMARY, "mono", "middle")
        )
        cx += w + gap
    return "".join(out), cx


def dot(rng, x, y, r, color, amp, t=(16, 28)):
    """A creature: flat, no halo. It wanders because the world is alive."""
    pts = [(rng.uniform(-amp, amp), rng.uniform(-amp * 0.55, amp * 0.55)) for _ in range(3)]
    vars_ = "".join(f"--x{i + 1}:{px:.0f}px;--y{i + 1}:{py:.0f}px;" for i, (px, py) in enumerate(pts))
    dur = rng.uniform(*t)
    return (
        f'<g class="d" style="--t:{dur:.1f}s;--dl:-{rng.uniform(0, dur):.1f}s;{vars_}">'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}"/></g>'
    )


def colony(rng, cx, cy, n, color, spread, amp, rmin=2.5, rmax=3.5):
    import math

    out = []
    for _ in range(n):
        a, d = rng.uniform(0, math.tau), rng.uniform(0, spread)
        out.append(dot(rng, cx + math.cos(a) * d * 1.5, cy + math.sin(a) * d * 0.5, rng.uniform(rmin, rmax), color, amp))
    return "".join(out)


def forage(rng, x0, x1, y0, y1, n):
    """Food: still, small, neutral."""
    return "".join(
        f'<rect x="{rng.randrange(x0, x1, 4)}" y="{rng.randrange(y0, y1, 4)}" width="2" height="2" fill="{INK_MUTED}"/>' for _ in range(n)
    )


def grid(x, y, w, h, step=32):
    d = "".join(f"M{x + i},{y}V{y + h}" for i in range(step, w, step)) + "".join(f"M{x},{y + j}H{x + w}" for j in range(step, h, step))
    return f'<path d="{d}" stroke="{BORDER_SUBTLE}" stroke-width="1" fill="none" shape-rendering="crispEdges"/>'


# ---------------------------------------------------------------- hero
def hero():
    rng = random.Random(7)
    W, H = 880, 300
    b = [f'<rect width="{W}" height="{H}" fill="{SURFACE_CANVAS}"/>']
    # stone walls of the ravine: flat, two tints
    b.append(f'<path d="M0,0H184C160,44,184,80,148,120C116,152,156,196,108,240C88,260,100,280,76,300H0Z" fill="{SURFACE_PANEL}"/>')
    b.append(f'<path d="M880,0H696C720,48,688,84,732,124C764,158,722,204,772,244C792,264,776,284,804,300H880Z" fill="{SURFACE_PANEL}"/>')
    b.append(f'<path d="M0,0H100C84,52,110,92,74,142C52,172,78,218,46,300H0Z" fill="{SURFACE_ELEVATED}"/>')
    b.append(f'<path d="M880,0H780C796,54,770,98,806,148C828,178,802,224,832,300H880Z" fill="{SURFACE_ELEVATED}"/>')
    # life stays below the title and in the side passages
    b.append(forage(rng, 144, 736, 212, 264, 36))
    b.append(colony(rng, 224, 240, 9, ZONE_EQUIP, 40, 32))
    b.append(colony(rng, 440, 244, 9, ZONE_POUCH, 44, 32))
    b.append(colony(rng, 668, 238, 9, ZONE_CRAFT, 40, 32))
    for x, y, c in ((124, 84, ZONE_POUCH), (148, 168, ZONE_EQUIP), (756, 96, ZONE_CRAFT), (736, 172, ZONE_POUCH)):
        b.append(dot(rng, x, y, 2.5, c, 20, (12, 20)))
    b.append(f'<path d="M0,300V272C96,262,176,280,296,276C416,272,496,284,616,278C736,272,812,282,880,268V300Z" fill="{BG_BACKDROP}"/>')
    # window brackets, 16 px from the edge
    b.append(brackets(16, 16, 848, 268, 10, RETICLE_BRACKET))
    # title on the calm part of the scene
    b.append(text(440, 124, "PELMENAP", 36, INK_PRIMARY, "mono", "middle", ls=8))
    b.append(text(440, 156, "Unity · .NET · TypeScript — worlds, engines, tools", 14, INK_SECONDARY, "sans", "middle"))
    b.append(text(440, 188, "the world lives even when nobody is looking", 13, INK_SECONDARY, "mono", "middle"))
    write("hero.svg", svg(W, H, "PELMENAP", "Banner: a ravine with stone walls and colonies of creatures that wander on their own.", "".join(b)))


# ---------------------------------------------------------------- cards
def card_ravine():
    import math

    rng = random.Random(3)
    W, H = 880, 272
    b = [window(0, 0, W, H, ZONE_POUCH)]
    b.append(title(24, 44, "The Ravine"))
    b.append(text(24, 64, "Unity 6 · C# · Apache-2.0", 12, INK_SECONDARY, "mono"))
    for i, t in enumerate(("An open-source artificial-life sandbox where humans and", "AI agents live in one world under the same rules")):
        b.append(text(24, 96 + i * 20, t, 14, INK_PRIMARY))
    for i, t in enumerate((
        "One shared neural brain per colony (LSTM, online RL)",
        "Infinite streamed world on Burst jobs, zero-allocation hot paths",
        "The player is one creature among many, with no hidden powers",
    )):
        y = 148 + i * 20
        b.append(f'<rect x="24" y="{y - 8}" width="4" height="4" fill="{BORDER_FRAME}"/>' + text(36, y, t, 14, INK_SECONDARY))
    s, _ = slots(24, 224, ["Unity 6", "Netcode", "Burst", "R3", "MemoryPack"], ZONE_POUCH)
    b.append(s)
    # the world, as seen through the instrument
    X, Y, MW, MH = 520, 24, 336, 224
    w = [f'<rect x="{X}" y="{Y}" width="{MW}" height="{MH}" fill="{SURFACE_CANVAS}"/>', grid(X, Y, MW, MH)]
    w.append(forage(rng, X + 8, X + MW - 8, Y + 112, Y + MH - 8, 40))
    w.append(colony(rng, X + 72, Y + 168, 7, ZONE_EQUIP, 32, 20))
    w.append(colony(rng, X + 256, Y + 172, 7, ZONE_CRAFT, 32, 20))
    w.append(colony(rng, X + 164, Y + 156, 7, ZONE_POUCH, 32, 20))
    # the inspector: one creature picked out, read the same way whoever it is
    px, py = X + 76, Y + 72
    w.append(
        f'<g class="d" style="--t:20s;--dl:-6s;--x1:12px;--y1:-8px;--x2:-8px;--y2:12px;--x3:-12px;--y3:-4px">'
        f'<circle cx="{px}" cy="{py}" r="3" fill="{ZONE_POUCH}"/>'
        + brackets(px - 8, py - 8, 16, 16, 6, RETICLE_ACTIVE, 2)
        + f'<path d="M{px + 12},{py}H{px + 28}" stroke="{RETICLE_BRACKET}" stroke-dasharray="2 2" shape-rendering="crispEdges"/>'
        + text(px + 32, py - 4, "inspector", 11, INK_PRIMARY, "mono")
        + text(px + 32, py + 10, "player or wild, same readout", 11, INK_SECONDARY, "mono")
        + "</g>"
    )
    b.append(f'<clipPath id="mw"><rect x="{X}" y="{Y}" width="{MW}" height="{MH}"/></clipPath><g clip-path="url(#mw)">{"".join(w)}</g>')
    b.append(f'<rect x="{X + .5}" y="{Y + .5}" width="{MW - 1}" height="{MH - 1}" fill="none" stroke="{BORDER_SUBTLE}" shape-rendering="crispEdges"/>')
    b.append(brackets(X, Y, MW, MH, 10, RETICLE_BRACKET))
    write("card-ravine.svg", svg(W, H, "The Ravine", "Card for The Ravine, an open-source artificial-life sandbox in Unity 6. A grid shows colonies of creatures; an inspector marks one creature and reads it the same way whether it is the player or a wild one.", "".join(b)))


def _half(name, zone, ttl, meta, lines, tags, visual, desc, css=""):
    W, H = 436, 248
    b = [window(0, 0, W, H, zone), title(20, 40, ttl), text(20, 60, meta, 12, INK_SECONDARY, "mono")]
    for i, t in enumerate(lines):
        b.append(text(20, 88 + i * 20, t, 14, INK_PRIMARY))
    b.append(visual)
    s, _ = slots(20, 200, tags, zone)
    b.append(s)
    write(name, svg(W, H, ttl, desc, "".join(b), css))


def card_book():
    rng = random.Random(11)
    rows, bars = (128, 144, 160), []
    for r, y in enumerate(rows):
        x = 20
        while True:
            w = rng.choice((20, 28, 36, 44, 52))
            if x + w > 244:
                break
            bars.append((x, y, w))
            x += w + 8
    mark = bars[len(bars) // 2 + 1]  # the one word the reader is on
    v = [f'<rect x="{x}" y="{y}" width="{w}" height="6" fill="{ZONE_EQUIP if (x, y, w) == mark else SURFACE_ELEVATED}"/>' for x, y, w in bars]
    # card and device: two flat glyphs, label under each
    v.append(brackets(288, 124, 24, 32, 6, ZONE_EQUIP) + text(300, 176, "card", 11, INK_SECONDARY, "mono", "middle"))
    v.append(
        f'<rect x="356.5" y="124.5" width="23" height="31" fill="none" stroke="{INK_SECONDARY}" shape-rendering="crispEdges"/>'
        f'<rect x="364" y="140" width="8" height="6" fill="{INK_SECONDARY}"/>'
        f'<path d="M366,140V137H370V140" fill="none" stroke="{INK_SECONDARY}"/>'
        + text(368, 176, "on device", 11, INK_SECONDARY, "mono", "middle")
    )
    _half(
        "card-book.svg", ZONE_EQUIP, "Gamified Book Engine", "One source: PWA, apps, EPUB, print",
        ["A book that notices how it is read", "and keeps that on the reader's device"],
        ["TypeScript", "Capacitor", "Typst", "pnpm"], "".join(v),
        "Card for Gamified Book Engine. A paragraph is drawn as bars with one word marked; a card glyph and a device glyph stand for cards that change how the story is read and for reading data that stays on the device.",
    )


def card_siem():
    xs, y = [32, 124, 216, 308, 400], 148
    labels = ["event", "normalize", "store", "detect", "alert"]
    dx = xs[-1] - xs[0]
    css = f"""
@keyframes flow{{0%{{transform:translateX(0);opacity:0}}6%{{opacity:1}}94%{{opacity:1}}100%{{transform:translateX({dx}px);opacity:0}}}}
@keyframes alert{{0%,88%{{opacity:0}}92%,100%{{opacity:1}}}}
.pk{{animation:flow var(--t) linear infinite;animation-delay:var(--dl)}}
.al{{animation:alert 8s steps(1,end) infinite;animation-delay:-2s}}
"""
    v = [f'<rect x="{xs[0]}" y="{y}" width="{dx}" height="1" fill="{BORDER_FRAME}"/>']
    for i, (x, l) in enumerate(zip(xs, labels)):
        stroke = SIGNAL_REFUSAL if i == 4 else BORDER_FRAME
        v.append(f'<rect x="{x - 5.5}" y="{y - 5.5}" width="11" height="11" fill="{SURFACE_SLOT}" stroke="{stroke}" shape-rendering="crispEdges"/>')
        v.append(text(x, y + 28, l, 11, INK_SECONDARY, "mono", "middle"))
    v.append(f'<rect class="al" x="{xs[-1] - 4}" y="{y - 4}" width="8" height="8" fill="{SIGNAL_REFUSAL}"/>')
    for i in range(4):
        v.append(f'<rect class="pk" x="{xs[0] - 3}" y="{y - 3}" width="6" height="6" fill="{INK_SECONDARY}" style="--t:4s;--dl:-{i}s"/>')
    # the one packet that matters: it arrives exactly when the alert lights
    v.append(f'<rect class="pk" x="{xs[0] - 3}" y="{y - 3}" width="6" height="6" fill="{SIGNAL_REFUSAL}" style="--t:8s;--dl:-2s"/>')
    _half(
        "card-siem.svg", ZONE_CRAFT, "LocalSIEM", "Security · .NET 10",
        ["Educational SIEM that runs on a single PC:", "event → detection → alert → incident → analytics"],
        ["ASP.NET Core", "PostgreSQL", "SignalR", "React"], "".join(v),
        "Card for LocalSIEM, an educational SIEM. Event packets move through normalize, store and detect stages; the one marked packet ends in the alert stage lighting up.", css,
    )


# ---------------------------------------------------------------- stack
def stack():
    groups = [
        ("World", ZONE_POUCH, ["Unity 6", "C#", "URP", "Netcode", "Burst", "Jobs", "UniTask", "R3", "MemoryPack", "LSTM", "Online RL", "Wave Function Collapse", "Local LLM"]),
        ("Backend", ZONE_CRAFT, [".NET 10", "ASP.NET Core", "EF Core", "PostgreSQL", "SignalR", "Docker", "Testcontainers"]),
        ("Web", ZONE_EQUIP, ["TypeScript", "React", "Vite", "Tailwind", "PWA", "Capacitor", "Node.js", "pnpm"]),
        ("Tooling", ZONE_BAG, ["Python", "Typst", "EPUB", "Git", "Markdown"]),
    ]
    W, left, pitch = 880, 160, 32
    plan, y = [], 24
    for name, col, items in groups:
        lines, cur, cx = [], [], left
        for t in items:
            w = int((len(t) * 7.2 + 24) // 4 + 1) * 4
            if cx + w > W - 24:
                lines.append(cur)
                cur, cx = [], left
            cur.append(t)
            cx += w + 8
        lines.append(cur)
        plan.append((name, col, lines, y))
        y += len(lines) * pitch + 16
    H = y
    b = [window(0, 0, W, H, RETICLE_BRACKET)]
    for gi, (name, col, lines, y0) in enumerate(plan):
        b.append(title(24, y0 + 17, name))
        for li, line in enumerate(lines):
            s, _ = slots(left, y0 + li * pitch, line, col)
            b.append(s)
        if gi < len(plan) - 1:
            sy = y0 + len(lines) * pitch + 4
            b.append(f'<rect x="24" y="{sy}" width="{W - 48}" height="1" fill="{BORDER_SUBTLE}"/>')
    write("stack.svg", svg(W, H, "Stack", "Technologies in four zones, each slot bracketed in its zone's colour: world, backend, web, tooling.", "".join(b)))


if __name__ == "__main__":
    hero()
    card_ravine()
    card_book()
    card_siem()
    stack()
