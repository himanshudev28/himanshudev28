#!/usr/bin/env python3
"""Generate bespoke dual-theme (dark & light) animated SVG assets for himanshudev28's profile README.

Pure Python standard library — zero external dependencies.
All SVGs are self-contained (system fonts, inline CSS/SMIL animations, no scripts/external URLs)
so they render reliably inside GitHub's sanitized <img> camo proxy across Chrome, Safari, and Firefox.
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT_DIR = Path(__file__).resolve().parents[2] / "assets"

THEMES = {
    "dark": {
        "bg": "#0B0F1A",
        "bg2": "#0F1629",
        "surface": "#111827",
        "surface2": "#0F172A",
        "border": "#1F2937",
        "border_soft": "rgba(148,163,184,0.16)",
        "grid": "rgba(148,163,184,0.08)",
        "text": "#F8FAFC",
        "text_sub": "#CBD5E1",
        "muted": "#94A3B8",
        "dim": "#64748B",
        "cyan": "#22D3EE",
        "cyan_soft": "rgba(34,211,238,0.14)",
        "indigo": "#818CF8",
        "indigo_soft": "rgba(129,140,248,0.16)",
        "emerald": "#34D399",
        "emerald_soft": "rgba(52,211,153,0.14)",
        "amber": "#FBBF24",
        "amber_soft": "rgba(251,191,36,0.14)",
        "rose": "#FB7185",
        "pill_bg": "#151E31",
        "pill_border": "#26334D",
        "dot_r": "#FF5F56",
        "dot_y": "#FFBD2E",
        "dot_g": "#27C93F",
        "orb1": "#0891B2",
        "orb2": "#6366F1",
        "orb3": "#10B981",
        "orb_opacity": "0.24",
        "wave1": "#13203A",
        "wave2": "#0F1930",
        "wave3": "#0B1222",
    },
    "light": {
        "bg": "#FFFFFF",
        "bg2": "#F8FAFC",
        "surface": "#FFFFFF",
        "surface2": "#F1F5F9",
        "border": "#E2E8F0",
        "border_soft": "rgba(15,23,42,0.10)",
        "grid": "rgba(15,23,42,0.055)",
        "text": "#0F172A",
        "text_sub": "#334155",
        "muted": "#475569",
        "dim": "#64748B",
        "cyan": "#0284C7",
        "cyan_soft": "rgba(2,132,199,0.10)",
        "indigo": "#4F46E5",
        "indigo_soft": "rgba(79,70,229,0.10)",
        "emerald": "#059669",
        "emerald_soft": "rgba(5,150,105,0.10)",
        "amber": "#D97706",
        "amber_soft": "rgba(217,119,6,0.10)",
        "rose": "#E11D48",
        "pill_bg": "#F1F5F9",
        "pill_border": "#CBD5E1",
        "dot_r": "#FF5F56",
        "dot_y": "#FFBD2E",
        "dot_g": "#27C93F",
        "orb1": "#38BDF8",
        "orb2": "#818CF8",
        "orb3": "#34D399",
        "orb_opacity": "0.18",
        "wave1": "#E0F2FE",
        "wave2": "#E0E7FF",
        "wave3": "#F1F5F9",
    },
}

SANS = 'ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace'


def write_svg(name: str, content: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    path.write_text(content.strip() + "\n", encoding="utf-8")


def render_hero(t: dict, mode: str) -> str:
    # 900x280 rounded hero banner with ambient orbs, dot grid, live beacon, orbital emblem & kinetic prompt
    grad_name = f"heroGrad-{mode}"
    title_grad = f"titleGrad-{mode}"
    border_grad = f"borderGrad-{mode}"
    orb_blur = f"orbBlur-{mode}"
    clip_id = f"heroClip-{mode}"
    grid_id = f"heroGrid-{mode}"
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="270" viewBox="0 0 900 270" fill="none" role="img" aria-label="Himanshu Singh — Full-Stack, macOS and Android Developer">
  <defs>
    <clipPath id="{clip_id}">
      <rect x="1" y="1" width="898" height="268" rx="20"/>
    </clipPath>
    <linearGradient id="{grad_name}" x1="0" y1="0" x2="900" y2="270" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="55%" stop-color="{t['bg2']}"/>
      <stop offset="100%" stop-color="{t['bg']}"/>
    </linearGradient>
    <linearGradient id="{title_grad}" x1="48" y1="0" x2="520" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['text']}"/>
      <stop offset="55%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['indigo']}"/>
    </linearGradient>
    <linearGradient id="{border_grad}" x1="0" y1="0" x2="900" y2="270" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{t['indigo']}" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0.50"/>
    </linearGradient>
    <pattern id="{grid_id}" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1" fill="{t['grid']}"/>
    </pattern>
    <filter id="{orb_blur}" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="46"/>
    </filter>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .pulse {{ animation: pulse 2.2s ease-in-out infinite; transform-origin: 68px 46px; }}
      .ring {{ animation: pulseRing 2.2s ease-out infinite; transform-origin: 68px 46px; }}
      .spin-slow {{ animation: spin 28s linear infinite; transform-origin: 735px 135px; }}
      .spin-rev {{ animation: spinRev 20s linear infinite; transform-origin: 735px 135px; }}
      .float {{ animation: floatY 5.5s ease-in-out infinite; }}
      .blink {{ animation: blink 1.1s steps(1, end) infinite; }}
      .orb-a {{ animation: driftA 11s ease-in-out infinite; }}
      .orb-b {{ animation: driftB 13s ease-in-out infinite; }}
      .fade-1 {{ opacity: 1; }}
      .fade-2 {{ opacity: 1; }}
      .fade-3 {{ opacity: 1; }}
      @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
      @keyframes pulseRing {{ 0% {{ transform: scale(1); opacity: 0.85; }} 100% {{ transform: scale(2.8); opacity: 0; }} }}
      @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes spinRev {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes floatY {{ 0%,100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }} }}
      @keyframes blink {{ 0%,49% {{ opacity: 1; }} 50%,100% {{ opacity: 0; }} }}
      @keyframes driftA {{ 0%,100% {{ transform: translate(0px,0px); }} 50% {{ transform: translate(26px,18px); }} }}
      @keyframes driftB {{ 0%,100% {{ transform: translate(0px,0px); }} 50% {{ transform: translate(-24px,-16px); }} }}
      @media (prefers-reduced-motion: reduce) {{
        .pulse, .ring, .spin-slow, .spin-rev, .float, .blink, .orb-a, .orb-b {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#{clip_id})">
    <!-- Base gradient -->
    <rect x="0" y="0" width="900" height="270" fill="url(#{grad_name})"/>
    <!-- Ambient drifting orbs -->
    <g filter="url(#{orb_blur})" opacity="{t['orb_opacity']}">
      <circle class="orb-a" cx="170" cy="40" r="145" fill="{t['orb1']}"/>
      <circle class="orb-b" cx="760" cy="145" r="155" fill="{t['orb2']}"/>
      <circle cx="510" cy="260" r="120" fill="{t['orb3']}"/>
    </g>
    <!-- Crisp dot grid -->
    <rect x="0" y="0" width="900" height="270" fill="url(#{grid_id})"/>
    <!-- Subtle top sheen line -->
    <line x1="80" y1="1.5" x2="820" y2="1.5" stroke="{t['cyan']}" stroke-opacity="0.35" stroke-width="1.5"/>

    <!-- Live Status Pill -->
    <g class="fade-1">
      <rect x="48" y="31" width="242" height="30" rx="15" fill="{t['emerald_soft']}" stroke="{t['emerald']}" stroke-opacity="0.45" stroke-width="1"/>
      <circle class="ring" cx="68" cy="46" r="4" fill="{t['emerald']}"/>
      <circle class="pulse" cx="68" cy="46" r="4" fill="{t['emerald']}"/>
      <text x="82" y="50.5" class="mono" font-size="11.5" font-weight="600" letter-spacing="0.6" fill="{t['emerald']}">OPEN TO SWE ROLES · 2026</text>
    </g>

    <!-- Main Name -->
    <g class="fade-2">
      <text x="48" y="128" class="sans" font-size="56" font-weight="800" letter-spacing="-1.6" fill="url(#{title_grad})">Himanshu Singh</text>
      <text x="50" y="162" class="sans" font-size="19.5" font-weight="500" fill="{t['text_sub']}">Product-minded engineer shipping across Web, macOS &amp; Android</text>
    </g>

    <!-- Terminal prompt tagline + blinking cursor -->
    <g class="fade-3">
      <rect x="48" y="186" width="510" height="44" rx="10" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
      <text x="64" y="213" class="mono" font-size="13.5" xml:space="preserve"><tspan font-weight="600" fill="{t['cyan']}">~/himanshu</tspan><tspan fill="{t['dim']}"> ❯ </tspan><tspan fill="{t['text_sub']}">TypeScript · Next.js · Rust · Swift · Kotlin</tspan></text>
      <rect class="blink" x="534" y="200" width="8" height="17" rx="1.5" fill="{t['cyan']}"/>
    </g>

    <!-- Right-side animated orbital craft emblem (Web ↔ macOS ↔ Android) -->
    <g class="float">
      <circle cx="735" cy="135" r="88" stroke="{t['border_soft']}" stroke-width="1.2"/>
      <g class="spin-slow">
        <circle cx="735" cy="135" r="88" stroke="{t['cyan']}" stroke-opacity="0.45" stroke-width="1.5" stroke-dasharray="10 14 36 18" stroke-linecap="round"/>
        <circle cx="735" cy="47" r="5" fill="{t['cyan']}"/>
        <circle cx="823" cy="135" r="4" fill="{t['indigo']}"/>
      </g>
      <g class="spin-rev">
        <circle cx="735" cy="135" r="62" stroke="{t['indigo']}" stroke-opacity="0.50" stroke-width="1.5" stroke-dasharray="6 10 24 14" stroke-linecap="round"/>
        <circle cx="673" cy="135" r="4.5" fill="{t['emerald']}"/>
      </g>
      <!-- Center glass badge -->
      <circle cx="735" cy="135" r="38" fill="{t['surface']}" stroke="{t['pill_border']}" stroke-width="1.5"/>
      <text x="735" y="143" text-anchor="middle" class="mono" font-size="22" font-weight="800" fill="{t['cyan']}">&lt;/&gt;</text>

      <!-- Floating platform chips -->
      <g transform="translate(626, 200)">
        <rect width="62" height="24" rx="12" fill="{t['surface']}" stroke="{t['pill_border']}" stroke-width="1"/>
        <circle cx="14" cy="12" r="3.5" fill="{t['cyan']}"/>
        <text x="23" y="16" class="mono" font-size="10.5" font-weight="600" fill="{t['text_sub']}">Web</text>
      </g>
      <g transform="translate(768, 42)">
        <rect width="74" height="24" rx="12" fill="{t['surface']}" stroke="{t['pill_border']}" stroke-width="1"/>
        <circle cx="14" cy="12" r="3.5" fill="{t['indigo']}"/>
        <text x="23" y="16" class="mono" font-size="10.5" font-weight="600" fill="{t['text_sub']}">macOS</text>
      </g>
      <g transform="translate(762, 204)">
        <rect width="84" height="24" rx="12" fill="{t['surface']}" stroke="{t['pill_border']}" stroke-width="1"/>
        <circle cx="14" cy="12" r="3.5" fill="{t['emerald']}"/>
        <text x="23" y="16" class="mono" font-size="10.5" font-weight="600" fill="{t['text_sub']}">Android</text>
      </g>
    </g>

    <!-- Bottom signature meta strip -->
    <text x="48" y="253" class="mono" font-size="11" fill="{t['dim']}">@himanshudev28  ·  B.Tech CSE '26 (8.5 CGPA)  ·  Gorakhpur, India</text>
  </g>
  <rect x="1" y="1" width="898" height="268" rx="20" stroke="url(#{border_grad})" stroke-width="1.2"/>
</svg>
"""


def render_divider(t: dict, mode: str) -> str:
    gid = f"divGrad-{mode}"
    pid = f"divPulse-{mode}"
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="18" viewBox="0 0 900 18" fill="none" role="presentation">
  <defs>
    <linearGradient id="{gid}" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['border']}" stop-opacity="0"/>
      <stop offset="20%" stop-color="{t['cyan']}" stop-opacity="0.35"/>
      <stop offset="50%" stop-color="{t['indigo']}" stop-opacity="0.50"/>
      <stop offset="80%" stop-color="{t['emerald']}" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="{t['border']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="{pid}" x1="0" y1="0" x2="180" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['cyan']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['indigo']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sweep {{ animation: sweep 5.5s ease-in-out infinite; }}
      @keyframes sweep {{
        0% {{ transform: translateX(-200px); opacity: 0; }}
        15% {{ opacity: 1; }}
        85% {{ opacity: 1; }}
        100% {{ transform: translateX(920px); opacity: 0; }}
      }}
      @media (prefers-reduced-motion: reduce) {{ .sweep {{ animation: none; opacity: 0; }} }}
    </style>
  </defs>
  <rect x="0" y="8.5" width="900" height="1" fill="url(#{gid})"/>
  <rect class="sweep" x="0" y="7.5" width="180" height="3" rx="1.5" fill="url(#{pid})"/>
</svg>
"""


def render_terminal(t: dict, mode: str) -> str:
    # Interactive-feeling macOS terminal bio card (860x262)
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="860" height="252" viewBox="0 0 860 252" fill="none" role="img" aria-label="Interactive terminal profile of Himanshu Singh">
  <defs>
    <style>
      .mono {{ font-family: {MONO}; }}
      .term-glow {{ animation: glowShift 6s ease-in-out infinite; }}
      .cursor {{ animation: blink 1.05s steps(1, end) infinite; }}
      @keyframes glowShift {{ 0%,100% {{ opacity: 0.14; }} 50% {{ opacity: 0.34; }} }}
      @keyframes blink {{ 0%,49% {{ opacity: 1; }} 50%,100% {{ opacity: 0; }} }}
      @media (prefers-reduced-motion: reduce) {{
        .term-glow, .cursor {{ animation: none; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="858" height="250" rx="16" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <line class="term-glow" x1="22" y1="1.5" x2="838" y2="1.5" stroke="{t['cyan']}" stroke-width="2"/>
  <!-- Window chrome bar -->
  <path d="M1 17C1 8.163 8.163 1 17 1H843C851.837 1 859 8.163 859 17V39H1V17Z" fill="{t['surface2']}"/>
  <line x1="1" y1="39" x2="859" y2="39" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="24" cy="20" r="5.5" fill="{t['dot_r']}"/>
  <circle cx="42" cy="20" r="5.5" fill="{t['dot_y']}"/>
  <circle cx="60" cy="20" r="5.5" fill="{t['dot_g']}"/>
  <text x="430" y="24" text-anchor="middle" class="mono" font-size="11.5" font-weight="600" fill="{t['dim']}">himanshu@mac — zsh — 86×12</text>

  <!-- Terminal Lines (single <text> + <tspan> per line for exact monospace spacing) -->
  <g class="mono" font-size="12.8">
    <text x="26" y="68" xml:space="preserve"><tspan fill="{t['emerald']}" font-weight="700">➜</tspan>  <tspan fill="{t['cyan']}" font-weight="600">~</tspan>  <tspan fill="{t['text']}">cat profile.json</tspan></text>
    <text x="26" y="94" xml:space="preserve"><tspan fill="{t['dim']}">{{ </tspan><tspan fill="{t['indigo']}">"role"</tspan><tspan fill="{t['dim']}">: </tspan><tspan fill="{t['text_sub']}">"Full-Stack, macOS &amp; Android Developer"</tspan><tspan fill="{t['dim']}">, </tspan><tspan fill="{t['indigo']}">"edu"</tspan><tspan fill="{t['dim']}">: </tspan><tspan fill="{t['text_sub']}">"B.Tech CSE '26 · Invertis (8.5 CGPA)"</tspan><tspan fill="{t['dim']}">,</tspan></text>
    <text x="42" y="119" xml:space="preserve"><tspan fill="{t['indigo']}">"shipping"</tspan><tspan fill="{t['dim']}">: </tspan><tspan fill="{t['emerald']}">["DroidDock", "OneBuds", "Dayfold", "PlayCircle", "FastDrop", "Kharcha"]</tspan><tspan fill="{t['dim']}">,</tspan></text>
    <text x="42" y="144" xml:space="preserve"><tspan fill="{t['indigo']}">"principles"</tspan><tspan fill="{t['dim']}">: </tspan><tspan fill="{t['text_sub']}">["Local-first", "Zero bloat", "Native feel", "End-to-end ownership"]</tspan><tspan fill="{t['dim']}">,</tspan></text>
    <text x="42" y="169" xml:space="preserve"><tspan fill="{t['indigo']}">"learning"</tspan><tspan fill="{t['dim']}">: </tspan><tspan fill="{t['amber']}">["System Design", "Distributed Backends", "Cloud Architecture"]</tspan><tspan fill="{t['dim']}">,</tspan></text>
    <text x="42" y="194" xml:space="preserve"><tspan fill="{t['indigo']}">"motto"</tspan><tspan fill="{t['dim']}">: </tspan><tspan fill="{t['text_sub']}">"First solve the problem, then write the code."</tspan><tspan fill="{t['dim']}"> }}</tspan></text>
    <text x="26" y="225" xml:space="preserve"><tspan fill="{t['emerald']}" font-weight="700">➜</tspan>  <tspan fill="{t['cyan']}" font-weight="600">~</tspan>  <tspan fill="{t['muted']}">ready to build something memorable</tspan></text>
    <rect class="cursor" x="342" y="212" width="8.5" height="16" rx="1.5" fill="{t['cyan']}"/>
  </g>
</svg>
"""


def _card_shell(
    t: dict,
    mode: str,
    cid: str,
    badge: str,
    badge_color_key: str,
    title: str,
    subtitle: str,
    desc_line1: str,
    desc_line2: str,
    tags: list[str],
    meta_right: str,
    accent_key: str,
    illustration: str,
) -> str:
    accent = t[accent_key]
    badge_col = t[badge_color_key]
    badge_bg = t[f"{badge_color_key}_soft"]
    tag_els = []
    tx = 22
    for tag in tags:
        w = max(54, int(len(tag) * 7.2 + 18))
        tag_els.append(
            f'<rect x="{tx}" y="160" width="{w}" height="24" rx="7" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            f'<text x="{tx + w / 2}" y="176" text-anchor="middle" class="mono" font-size="11" font-weight="600" fill="{t["text_sub"]}">{escape(tag)}</text>'
        )
        tx += w + 8

    badge_w = max(68, int(len(badge) * 7.4 + 22))
    glow_id = f"glow-{cid}-{mode}"
    clip_id = f"clip-{cid}-{mode}"

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="424" height="206" viewBox="0 0 424 206" fill="none" role="img" aria-label="{escape(title)} — {escape(subtitle)}">
  <defs>
    <clipPath id="{clip_id}"><rect x="1" y="1" width="422" height="204" rx="16"/></clipPath>
    <radialGradient id="{glow_id}" cx="85%" cy="18%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .pkt {{ animation: pkt 2.2s linear infinite; }}
      .pkt2 {{ animation: pkt 2.2s linear infinite 1.1s; }}
      .wave1 {{ animation: wave 2.8s ease-out infinite; transform-origin: 356px 56px; }}
      .wave2 {{ animation: wave 2.8s ease-out infinite 1.0s; transform-origin: 356px 56px; }}
      .eq1 {{ animation: eq 1.1s ease-in-out infinite; transform-origin: center bottom; transform-box: fill-box; }}
      .eq2 {{ animation: eq 0.9s ease-in-out infinite 0.2s; transform-origin: center bottom; transform-box: fill-box; }}
      .eq3 {{ animation: eq 1.3s ease-in-out infinite 0.4s; transform-origin: center bottom; transform-box: fill-box; }}
      .eq4 {{ animation: eq 1.0s ease-in-out infinite 0.1s; transform-origin: center bottom; transform-box: fill-box; }}
      .eq5 {{ animation: eq 1.2s ease-in-out infinite 0.3s; transform-origin: center bottom; transform-box: fill-box; }}
      .playhead {{ animation: playhead 4.2s linear infinite; }}
      .dial {{ animation: dial 9s linear infinite; transform-origin: 360px 58px; }}
      @keyframes pkt {{ 0% {{ opacity: 0; transform: translateX(0px); }} 20% {{ opacity: 1; }} 80% {{ opacity: 1; }} 100% {{ opacity: 0; transform: translateX(30px); }} }}
      @keyframes wave {{ 0% {{ transform: scale(0.75); opacity: 0.75; }} 100% {{ transform: scale(1.65); opacity: 0; }} }}
      @keyframes eq {{ 0%,100% {{ transform: scaleY(0.35); }} 50% {{ transform: scaleY(1); }} }}
      @keyframes playhead {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(62px); }} }}
      @keyframes dial {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @media (prefers-reduced-motion: reduce) {{
        .pkt,.pkt2,.wave1,.wave2,.eq1,.eq2,.eq3,.eq4,.eq5,.playhead,.dial {{ animation: none; }}
      }}
    </style>
  </defs>
  <g clip-path="url(#{clip_id})">
    <rect x="0" y="0" width="424" height="206" fill="{t['surface']}"/>
    <rect x="0" y="0" width="424" height="206" fill="url(#{glow_id})"/>
    <line x1="22" y1="1.5" x2="402" y2="1.5" stroke="{accent}" stroke-opacity="0.55" stroke-width="2"/>

    <!-- Badge -->
    <rect x="22" y="20" width="{badge_w}" height="22" rx="11" fill="{badge_bg}" stroke="{badge_col}" stroke-opacity="0.40" stroke-width="1"/>
    <circle cx="33" cy="31" r="3" fill="{badge_col}"/>
    <text x="42" y="34.8" class="mono" font-size="10" font-weight="700" letter-spacing="0.4" fill="{badge_col}">{escape(badge)}</text>

    <!-- Bespoke mini animated illustration -->
    {illustration}

    <!-- Title & copy -->
    <text x="22" y="76" class="sans" font-size="22" font-weight="800" letter-spacing="-0.4" fill="{t['text']}">{escape(title)}</text>
    <text x="22" y="96" class="mono" font-size="11.5" font-weight="600" fill="{accent}">{escape(subtitle)}</text>
    <text x="22" y="122" class="sans" font-size="13" fill="{t['muted']}">{escape(desc_line1)}</text>
    <text x="22" y="140" class="sans" font-size="13" fill="{t['muted']}">{escape(desc_line2)}</text>

    <!-- Tech pills -->
    {"".join(tag_els)}

    <!-- Bottom-right arrow / meta -->
    <text x="402" y="176" text-anchor="end" class="mono" font-size="11" font-weight="600" fill="{t['muted']}">{escape(meta_right)}</text>
  </g>
  <rect x="1" y="1" width="422" height="204" rx="16" stroke="{t['border']}" stroke-width="1.2"/>
</svg>
"""


def render_flagship_cards(t: dict, mode: str) -> None:
    # 1. DroidDock / MacDroid
    ill_droiddock = f"""
      <g transform="translate(310, 26)">
        <!-- Android phone -->
        <rect x="0" y="6" width="22" height="38" rx="4" fill="{t['pill_bg']}" stroke="{t['emerald']}" stroke-width="1.6"/>
        <line x1="8" y1="39" x2="14" y2="39" stroke="{t['emerald']}" stroke-width="1.5" stroke-linecap="round"/>
        <!-- Wireless bridge + animated packets -->
        <line x1="25" y1="25" x2="55" y2="25" stroke="{t['cyan']}" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="3 3"/>
        <circle class="pkt" cx="25" cy="25" r="2.8" fill="{t['cyan']}"/>
        <circle class="pkt2" cx="25" cy="25" r="2.4" fill="{t['emerald']}"/>
        <!-- MacBook -->
        <rect x="57" y="10" width="38" height="26" rx="3.5" fill="{t['pill_bg']}" stroke="{t['cyan']}" stroke-width="1.6"/>
        <line x1="51" y1="40" x2="101" y2="40" stroke="{t['cyan']}" stroke-width="2" stroke-linecap="round"/>
      </g>
    """
    write_svg(
        f"card-droiddock-{mode}.svg",
        _card_shell(
            t, mode, "droiddock", "MACOS + ANDROID", "cyan",
            "DroidDock", "Native Android ↔ Mac bridge · LAN",
            "Clipboard, notifications, files, SMS, calls,",
            "screen mirror & camera — no ADB or cloud.",
            ["SwiftUI", "Rust", "Kotlin"], "★ 4 · .dmg/.apk ↗", "cyan", ill_droiddock,
        ),
    )

    # 2. OneBuds
    ill_onebuds = f"""
      <g>
        <circle class="wave1" cx="356" cy="56" r="18" stroke="{t['indigo']}" stroke-opacity="0.65" stroke-width="1.5"/>
        <circle class="wave2" cx="356" cy="56" r="18" stroke="{t['cyan']}" stroke-opacity="0.55" stroke-width="1.5"/>
        <circle cx="356" cy="56" r="21" fill="{t['pill_bg']}" stroke="{t['indigo']}" stroke-width="1.6"/>
        <!-- Minimalist earbuds silhouette -->
        <circle cx="348" cy="52" r="4.5" fill="{t['indigo']}"/>
        <rect x="346.5" y="55" width="3" height="11" rx="1.5" fill="{t['indigo']}"/>
        <circle cx="364" cy="52" r="4.5" fill="{t['cyan']}"/>
        <rect x="362.5" y="55" width="3" height="11" rx="1.5" fill="{t['cyan']}"/>
      </g>
    """
    write_svg(
        f"card-onebuds-{mode}.svg",
        _card_shell(
            t, mode, "onebuds", "MENU BAR APP", "indigo",
            "OneBuds", "Bluetooth earbuds controller · 0 deps",
            "Native macOS controls for OnePlus, OPPO &",
            "realme buds — ~2.2 MB, read-back verified.",
            ["Swift 6", "SwiftUI", "BLE"], "Source ↗", "indigo", ill_onebuds,
        ),
    )

    # 3. PlayCircle
    ill_playcircle = f"""
      <g transform="translate(318, 28)">
        <rect x="0" y="0" width="84" height="48" rx="8" fill="{t['pill_bg']}" stroke="{t['emerald']}" stroke-width="1.4"/>
        <!-- Animated equalizer -->
        <rect class="eq1" x="18" y="16" width="5" height="16" rx="2.5" fill="{t['emerald']}"/>
        <rect class="eq2" x="28" y="11" width="5" height="21" rx="2.5" fill="{t['cyan']}"/>
        <rect class="eq3" x="38" y="14" width="5" height="18" rx="2.5" fill="{t['indigo']}"/>
        <rect class="eq4" x="48" y="9" width="5" height="23" rx="2.5" fill="{t['emerald']}"/>
        <rect class="eq5" x="58" y="15" width="5" height="17" rx="2.5" fill="{t['cyan']}"/>
        <!-- Synced playhead bar -->
        <rect x="11" y="39" width="62" height="3" rx="1.5" fill="{t['border']}"/>
        <circle class="playhead" cx="11" cy="40.5" r="3.2" fill="{t['emerald']}"/>
      </g>
    """
    write_svg(
        f"card-playcircle-{mode}.svg",
        _card_shell(
            t, mode, "playcircle", "REAL-TIME WEB", "emerald",
            "PlayCircle", "Watch videos together, frame-synced",
            "Server-owned playhead, chat timecodes, polls,",
            "WebRTC calls, screen share & watch queue.",
            ["Next.js 16", "Socket.IO", "WebRTC"], "Source ↗", "emerald", ill_playcircle,
        ),
    )

    # 4. Dayfold
    ill_dayfold = f"""
      <g>
        <circle cx="360" cy="58" r="24" fill="{t['pill_bg']}" stroke="{t['border']}" stroke-width="4"/>
        <circle cx="360" cy="58" r="24" stroke="{t['amber']}" stroke-width="4" stroke-dasharray="96 60" stroke-linecap="round" transform="rotate(-90 360 58)"/>
        <g class="dial">
          <circle cx="360" cy="34" r="3.6" fill="{t['cyan']}"/>
        </g>
        <circle cx="360" cy="58" r="3.5" fill="{t['amber']}"/>
        <line x1="360" y1="58" x2="360" y2="45" stroke="{t['text']}" stroke-width="2" stroke-linecap="round"/>
        <line x1="360" y1="58" x2="371" y2="62" stroke="{t['amber']}" stroke-width="2" stroke-linecap="round"/>
      </g>
    """
    write_svg(
        f"card-dayfold-{mode}.svg",
        _card_shell(
            t, mode, "dayfold", "PRODUCTIVITY", "amber",
            "Dayfold", "Calm 8-view daily planner · live demo",
            "60fps drag-and-drop timeline, calendar, plans,",
            "habits, money & illustrated animated views.",
            ["Next.js 15", "Framer", "TS"], "Live Demo ↗", "amber", ill_dayfold,
        ),
    )


def render_footer(t: dict, mode: str) -> str:
    gid = f"footLine-{mode}"
    clip = f"footClip-{mode}"
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="108" viewBox="0 0 900 108" fill="none" role="img" aria-label="Footer — thanks for visiting">
  <defs>
    <clipPath id="{clip}"><rect x="0" y="0" width="900" height="108" rx="16"/></clipPath>
    <linearGradient id="{gid}" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0"/>
      <stop offset="35%" stop-color="{t['cyan']}" stop-opacity="0.7"/>
      <stop offset="65%" stop-color="{t['indigo']}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .drift {{ animation: drift 10s ease-in-out infinite; }}
      .drift2 {{ animation: drift2 13s ease-in-out infinite; }}
      @keyframes drift {{ 0%,100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(-28px); }} }}
      @keyframes drift2 {{ 0%,100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(24px); }} }}
      @media (prefers-reduced-motion: reduce) {{ .drift,.drift2 {{ animation: none; }} }}
    </style>
  </defs>
  <g clip-path="url(#{clip})">
    <rect x="0" y="0" width="900" height="108" fill="{t['bg']}"/>
    <path class="drift" d="M-40 60 Q 140 20 340 58 T 740 52 T 980 56 L 980 120 L -40 120 Z" fill="{t['wave1']}" opacity="0.8"/>
    <path class="drift2" d="M-40 72 Q 180 38 400 72 T 820 62 T 980 70 L 980 120 L -40 120 Z" fill="{t['wave2']}" opacity="0.9"/>
    <path d="M0 86 Q 225 66 450 86 T 900 84 L 900 108 L 0 108 Z" fill="{t['wave3']}"/>
    <line x1="0" y1="1.5" x2="900" y2="1.5" stroke="url(#{gid})" stroke-width="1.5"/>
    <text x="450" y="42" text-anchor="middle" class="sans" font-size="14" font-weight="600" fill="{t['text_sub']}">Thanks for stopping by — let's build something fast, thoughtful &amp; reliable.</text>
    <text x="450" y="68" text-anchor="middle" class="mono" font-size="11.5" fill="{t['dim']}">crafted with pure SVG + GitHub Actions  ·  adapts automatically to Light &amp; Dark mode</text>
  </g>
</svg>
"""


def main() -> None:
    for mode, theme in THEMES.items():
        write_svg(f"hero-{mode}.svg", render_hero(theme, mode))
        write_svg(f"divider-{mode}.svg", render_divider(theme, mode))
        write_svg(f"terminal-{mode}.svg", render_terminal(theme, mode))
        render_flagship_cards(theme, mode)
        write_svg(f"footer-{mode}.svg", render_footer(theme, mode))
    print(f"Generated static SVG assets in {OUT_DIR}")


if __name__ == "__main__":
    main()
