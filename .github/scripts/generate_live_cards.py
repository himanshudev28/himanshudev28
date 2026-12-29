#!/usr/bin/env python3
"""Generate live, self-hosted GitHub telemetry SVGs (dark & light) and update the RECENT block in README.md.

Uses only the Python standard library and GitHub's GraphQL API (authenticated via GITHUB_TOKEN or GH_TOKEN).
Falls back cleanly to `gh api` when run locally without an explicit token environment variable.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = os.environ.get("PROFILE_USER", "himanshudev28")
ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "assets"
README_PATH = ROOT / "README.md"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, privacy: PUBLIC, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        url
        homepageUrl
        stargazerCount
        forkCount
        pushedAt
        primaryLanguage { name color }
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
  }
}
"""

THEMES = {
    "dark": {
        "surface": "#111827",
        "surface2": "#0F172A",
        "tile": "#0B1120",
        "border": "#1F2937",
        "text": "#F8FAFC",
        "text_sub": "#CBD5E1",
        "muted": "#94A3B8",
        "dim": "#64748B",
        "cyan": "#22D3EE",
        "indigo": "#818CF8",
        "emerald": "#34D399",
        "amber": "#FBBF24",
        "grid": "#1E293B",
        "bar_bg": "#1E293B",
        "heat": ["#161F33", "#0E4A5E", "#0E7490", "#22D3EE", "#A5F3FC"],
    },
    "light": {
        "surface": "#FFFFFF",
        "surface2": "#F8FAFC",
        "tile": "#F8FAFC",
        "border": "#E2E8F0",
        "text": "#0F172A",
        "text_sub": "#334155",
        "muted": "#475569",
        "dim": "#64748B",
        "cyan": "#0284C7",
        "indigo": "#4F46E5",
        "emerald": "#059669",
        "amber": "#D97706",
        "grid": "#E2E8F0",
        "bar_bg": "#E2E8F0",
        "heat": ["#EBEDF0", "#BAE6FD", "#38BDF8", "#0284C7", "#0C4A6E"],
    },
}

SANS = 'ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace'


def fetch_data() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": f"{USERNAME}-profile-generator",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"GitHub GraphQL HTTP {exc.code}: {exc.read().decode('utf-8', 'ignore')}") from exc
        if "errors" in body:
            raise RuntimeError(f"GitHub GraphQL errors: {body['errors']}")
        return body["data"]["user"]

    # Local fallback using authenticated gh CLI
    res = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={GRAPHQL_QUERY}", "-F", f"login={USERNAME}"],
        capture_output=True,
        text=True,
        check=True,
    )
    body = json.loads(res.stdout)
    if "errors" in body:
        raise RuntimeError(f"gh GraphQL errors: {body['errors']}")
    return body["data"]["user"]


def compute_metrics(user: dict) -> dict:
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]

    longest = cur = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur += 1
            if cur > longest:
                longest = cur
        else:
            cur = 0

    # Current streak allowing today to be 0 if not yet committed
    current_streak = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            current_streak += 1
        elif i == 0:
            continue
        else:
            break

    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    best_day = max(days, key=lambda d: d["contributionCount"]) if days else {"date": "", "contributionCount": 0}
    weekly_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]

    repos = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    forks = sum(r["forkCount"] for r in repos)

    lang_map: dict[str, list] = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            color = edge["node"]["color"] or "#64748B"
            if name not in lang_map:
                lang_map[name] = [0, color]
            lang_map[name][0] += edge["size"]

    total_bytes = sum(v[0] for v in lang_map.values())
    top_langs = sorted(
        [(name, val[0], val[1], (val[0] / total_bytes * 100.0) if total_bytes else 0.0) for name, val in lang_map.items()],
        key=lambda x: -x[1],
    )[:6]

    # Pick top 6 recently pushed public repos (skipping the profile README repo itself)
    recent_repos = [r for r in repos if r["name"].lower() != USERNAME.lower()][:6]

    # Use strictly public contributions sum so GitHub Actions matches local output cleanly
    total_contrib = cal["totalContributions"]
    public_sum = sum(d["contributionCount"] for d in days)

    return {
        "total_contributions": max(total_contrib, public_sum),
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "repos_created": cc["totalRepositoryContributions"],
        "public_repos": user["repositories"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "stars": stars,
        "forks": forks,
        "longest_streak": longest,
        "current_streak": current_streak,
        "active_days": active_days,
        "total_days": len(days) or 365,
        "best_day": best_day,
        "weeks": weeks,
        "weekly_totals": weekly_totals,
        "top_langs": top_langs,
        "recent_repos": recent_repos,
        "updated_str": dt.datetime.now(dt.timezone.utc).strftime("%b %d, %Y"),
    }


def fmt_short_date(iso_date: str) -> str:
    if not iso_date:
        return "—"
    try:
        d = dt.date.fromisoformat(iso_date[:10])
        return d.strftime("%b %d")
    except ValueError:
        return iso_date[:10]


def write_svg(name: str, content: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / name).write_text(content.strip() + "\n", encoding="utf-8")


def render_stats(m: dict, t: dict, mode: str) -> str:
    # 424x238 card matching half-width of the flagship 2-col grid
    r = 44
    circ = 2 * math.pi * r
    # Momentum ring: active days scaled against a 180-day target, capped nicely between 12% and 100%
    ratio = min(1.0, max(0.10, m["active_days"] / 180.0))
    dash = circ * ratio

    kpis = [
        ("Commits (1Y)", str(m["commits"]), t["cyan"]),
        ("Public Repos", str(m["public_repos"]), t["indigo"]),
        ("Stars · Forks", f"{m['stars']} · {m['forks']}", t["amber"]),
        ("Longest Streak", f"{m['longest_streak']}d", t["emerald"]),
        ("Active Days", f"{m['active_days']}", t["cyan"]),
        ("Best Day", f"{m['best_day']['contributionCount']} ({fmt_short_date(m['best_day']['date'])})", t["indigo"]),
    ]

    tiles = []
    for idx, (label, val, col) in enumerate(kpis):
        col_i = idx % 2
        row_i = idx // 2
        x = 166 + col_i * 121
        y = 58 + row_i * 51
        tiles.append(
            f'<rect x="{x}" y="{y}" width="113" height="43" rx="10" fill="{t["tile"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="{x}" y="{y + 10}" width="2.5" height="23" rx="1.25" fill="{col}"/>'
            f'<text x="{x + 11}" y="{y + 16}" class="mono" font-size="9.5" fill="{t["dim"]}">{escape(label)}</text>'
            f'<text x="{x + 11}" y="{y + 33}" class="sans" font-size="14" font-weight="700" fill="{t["text"]}">{escape(val)}</text>'
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="424" height="238" viewBox="0 0 424 238" fill="none" role="img" aria-label="GitHub Overview for {USERNAME}">
  <defs>
    <linearGradient id="ringGrad-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['cyan']}"/>
      <stop offset="55%" stop-color="{t['indigo']}"/>
      <stop offset="100%" stop-color="{t['emerald']}"/>
    </linearGradient>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .arc {{
        stroke-dasharray: {dash:.2f} {circ:.2f};
        stroke-dashoffset: 0;
        animation: ringGlow 3.2s ease-in-out infinite;
      }}
      .live {{ animation: livePulse 2s ease-in-out infinite; }}
      @keyframes ringGlow {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.72; }} }}
      @keyframes livePulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      @media (prefers-reduced-motion: reduce) {{ .arc, .live {{ animation: none; }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="422" height="236" rx="16" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <line x1="22" y1="1.5" x2="402" y2="1.5" stroke="{t['cyan']}" stroke-opacity="0.55" stroke-width="2"/>

  <!-- Header -->
  <text x="22" y="34" class="sans" font-size="14.5" font-weight="700" fill="{t['text']}">GitHub Telemetry</text>
  <circle class="live" cx="348" cy="29" r="3.5" fill="{t['emerald']}"/>
  <text x="357" y="33" class="mono" font-size="10" font-weight="600" fill="{t['emerald']}">LIVE</text>
  <line x1="22" y1="45" x2="402" y2="45" stroke="{t['border']}" stroke-width="1"/>

  <!-- Animated Contribution Ring -->
  <g transform="translate(88, 128)">
    <circle cx="0" cy="0" r="{r}" stroke="{t['bar_bg']}" stroke-width="9"/>
    <circle class="arc" cx="0" cy="0" r="{r}" stroke="url(#ringGrad-{mode})" stroke-width="9" stroke-linecap="round" transform="rotate(-90)"/>
    <text x="0" y="3" text-anchor="middle" class="sans" font-size="22" font-weight="800" fill="{t['text']}">{m['total_contributions']}</text>
    <text x="0" y="20" text-anchor="middle" class="mono" font-size="9" font-weight="600" fill="{t['dim']}">1Y CONTRIBS</text>
  </g>
  <text x="88" y="196" text-anchor="middle" class="mono" font-size="10" fill="{t['muted']}">{m['prs']} PRs · {m['repos_created']} new repos</text>

  <!-- KPI Tiles -->
  {"".join(tiles)}

  <!-- Footer stamp -->
  <text x="22" y="223" class="mono" font-size="9.5" fill="{t['dim']}">@{USERNAME} · public activity · updated {escape(m['updated_str'])}</text>
</svg>
"""


def render_languages(m: dict, t: dict, mode: str) -> str:
    # 424x238 card showing top 6 languages (stacked bar + animated fill bars)
    langs = m["top_langs"]
    total_pct = sum(x[3] for x in langs) or 100.0
    bar_x, bar_y, bar_w, bar_h = 22, 60, 380, 10
    clip_id = f"langBar-{mode}"

    segments = []
    sx = float(bar_x)
    for name, _bytes, color, pct in langs:
        seg_w = (pct / total_pct) * bar_w
        segments.append(f'<rect x="{sx:.1f}" y="{bar_y}" width="{seg_w + 0.6:.1f}" height="{bar_h}" fill="{color}"/>')
        sx += seg_w

    rows = []
    for idx, (name, _bytes, color, pct) in enumerate(langs):
        ry = 90 + idx * 23.5
        track_x = 132
        track_w = 216
        fill_w = max(3.0, (pct / max(langs[0][3], 1.0)) * track_w)
        delay = 0.08 + idx * 0.08
        rows.append(
            f'<circle cx="28" cy="{ry + 5:.1f}" r="4.2" fill="{color}"/>'
            f'<text x="40" y="{ry + 9:.1f}" class="sans" font-size="12" font-weight="600" fill="{t["text_sub"]}">{escape(name)}</text>'
            f'<rect x="{track_x}" y="{ry + 2:.1f}" width="{track_w}" height="6" rx="3" fill="{t["bar_bg"]}"/>'
            f'<rect class="bar" style="animation-delay:{delay:.2f}s" x="{track_x}" y="{ry + 2:.1f}" width="{fill_w:.1f}" height="6" rx="3" fill="{color}"/>'
            f'<text x="402" y="{ry + 9:.1f}" text-anchor="end" class="mono" font-size="11" font-weight="600" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="424" height="238" viewBox="0 0 424 238" fill="none" role="img" aria-label="Most Used Languages for {USERNAME}">
  <defs>
    <clipPath id="{clip_id}">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5"/>
    </clipPath>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .bar {{
        animation: barPulse 4s ease-in-out infinite;
      }}
      @keyframes barPulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.76; }} }}
      @media (prefers-reduced-motion: reduce) {{ .bar {{ animation: none; }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="422" height="236" rx="16" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <line x1="22" y1="1.5" x2="402" y2="1.5" stroke="{t['indigo']}" stroke-opacity="0.55" stroke-width="2"/>

  <text x="22" y="34" class="sans" font-size="14.5" font-weight="700" fill="{t['text']}">Language Footprint</text>
  <text x="402" y="33" text-anchor="end" class="mono" font-size="10" font-weight="600" fill="{t['dim']}">{m['public_repos']} PUBLIC REPOS</text>
  <line x1="22" y1="45" x2="402" y2="45" stroke="{t['border']}" stroke-width="1"/>

  <!-- Stacked composition bar -->
  <g clip-path="url(#{clip_id})">
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{t['bar_bg']}"/>
    {"".join(segments)}
  </g>

  <!-- Detailed rows -->
  {"".join(rows)}
</svg>
"""


def _smooth_path(pts: list[tuple[float, float]]) -> str:
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    d = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        d.append(f"C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}")
    return " ".join(d)


def _heat_level(count: int) -> int:
    if count == 0:
        return 0
    if count <= 2:
        return 1
    if count <= 6:
        return 2
    if count <= 14:
        return 3
    return 4


def render_activity(m: dict, t: dict, mode: str) -> str:
    # 860x268 full-width contribution heatmap + glowing weekly velocity spline
    weeks = m["weeks"][-52:]
    num_w = len(weeks)
    cell = 12.2
    gap = 3.2
    step = cell + gap
    grid_x = 30
    grid_y = 66

    heat_cells = []
    month_labels = []
    prev_month = None
    for wi, w in enumerate(weeks):
        days = w["contributionDays"]
        if days:
            try:
                first_d = dt.date.fromisoformat(days[0]["date"])
                mo = first_d.strftime("%b")
                if mo != prev_month and wi < num_w - 2:
                    month_labels.append(
                        f'<text x="{grid_x + wi * step:.1f}" y="58" class="mono" font-size="9.5" fill="{t["dim"]}">{mo}</text>'
                    )
                    prev_month = mo
            except ValueError:
                pass
        for di, d in enumerate(days):
            lv = _heat_level(d["contributionCount"])
            cx = grid_x + wi * step
            cy = grid_y + di * step
            fill = t["heat"][lv]
            cls = ""
            extra = ""
            if lv >= 3:
                delay = ((wi * 0.11 + di * 0.17) % 3.2)
                cls = ' class="twinkle"'
                extra = f' style="animation-delay:{delay:.2f}s"'
            heat_cells.append(
                f'<rect{cls}{extra} x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.8" fill="{fill}"/>'
            )

    # Weekly spline chart below heatmap (y: 196 -> 244)
    totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    max_t = max(totals) if totals and max(totals) > 0 else 1
    chart_x = grid_x
    chart_w = (num_w - 1) * step + cell
    chart_top = 196.0
    chart_bot = 240.0
    chart_h = chart_bot - chart_top

    pts = []
    for wi, val in enumerate(totals):
        px = chart_x + wi * step + cell / 2.0
        norm = (val / max_t) ** 0.68 if max_t > 0 else 0.0
        py = chart_bot - norm * chart_h
        pts.append((px, py))

    line_d = _smooth_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {chart_bot:.1f} L {pts[0][0]:.1f} {chart_bot:.1f} Z" if pts else ""

    peak_i = totals.index(max(totals)) if totals else 0
    peak_x, peak_y = pts[peak_i] if pts else (chart_x, chart_bot)
    peak_val = totals[peak_i] if totals else 0
    label_anchor = "end" if peak_x > 700 else "start"
    label_dx = -10 if peak_x > 700 else 10

    # Legend squares
    leg_x = 738
    legend = [f'<text x="{leg_x - 8}" y="261" text-anchor="end" class="mono" font-size="9.5" fill="{t["dim"]}">Less</text>']
    for i, col in enumerate(t["heat"]):
        legend.append(f'<rect x="{leg_x + i * 14}" y="253" width="10" height="10" rx="2" fill="{col}"/>')
    legend.append(f'<text x="{leg_x + 76}" y="261" class="mono" font-size="9.5" fill="{t["dim"]}">More</text>')

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="860" height="278" viewBox="0 0 860 278" fill="none" role="img" aria-label="52-week contribution heatmap and velocity graph">
  <defs>
    <linearGradient id="lineGrad-{mode}" x1="{chart_x}" y1="0" x2="{chart_x + chart_w}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['indigo']}"/>
      <stop offset="50%" stop-color="{t['cyan']}"/>
      <stop offset="100%" stop-color="{t['emerald']}"/>
    </linearGradient>
    <linearGradient id="areaGrad-{mode}" x1="0" y1="{chart_top}" x2="0" y2="{chart_bot}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="scanGrad-{mode}" x1="0" y1="0" x2="64" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['cyan']}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="heatClip-{mode}">
      <rect x="{grid_x}" y="{grid_y}" width="{chart_w:.1f}" height="{7 * step:.1f}" rx="4"/>
    </clipPath>
    <style>
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .twinkle {{ animation: twinkle 3.6s ease-in-out infinite; }}
      .spline {{ animation: splineBreath 4s ease-in-out infinite; }}
      .scan {{ animation: scan 7s linear infinite; }}
      .peakRing {{ animation: peakPulse 2.4s ease-out infinite; transform-origin: {peak_x:.1f}px {peak_y:.1f}px; }}
      @keyframes twinkle {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.62; }} }}
      @keyframes splineBreath {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.78; }} }}
      @keyframes scan {{ 0% {{ transform: translateX(-80px); }} 100% {{ transform: translateX(880px); }} }}
      @keyframes peakPulse {{ 0% {{ transform: scale(1); opacity: 0.85; }} 100% {{ transform: scale(3); opacity: 0; }} }}
      @media (prefers-reduced-motion: reduce) {{
        .twinkle,.spline,.scan,.peakRing {{ animation: none; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="858" height="276" rx="16" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2"/>
  <line x1="22" y1="1.5" x2="838" y2="1.5" stroke="{t['emerald']}" stroke-opacity="0.50" stroke-width="2"/>

  <!-- Header -->
  <text x="30" y="32" class="sans" font-size="14.5" font-weight="700" fill="{t['text']}">Contribution Activity &amp; Weekly Velocity</text>
  <text x="830" y="31" text-anchor="end" class="mono" font-size="11" font-weight="600" fill="{t['cyan']}">{m['total_contributions']} contributions · last 52 weeks</text>
  <line x1="30" y1="43" x2="830" y2="43" stroke="{t['border']}" stroke-width="1"/>

  <!-- Month labels + Heatmap -->
  {"".join(month_labels)}
  <g clip-path="url(#heatClip-{mode})">
    {"".join(heat_cells)}
    <rect class="scan" x="0" y="{grid_y}" width="64" height="{7 * step:.1f}" fill="url(#scanGrad-{mode})"/>
  </g>

  <!-- Baseline grid for velocity spline -->
  <line x1="{chart_x}" y1="{chart_bot:.1f}" x2="{chart_x + chart_w:.1f}" y2="{chart_bot:.1f}" stroke="{t['grid']}" stroke-width="1"/>
  <text x="{chart_x}" y="191" class="mono" font-size="9.5" fill="{t['dim']}">WEEKLY CADENCE</text>

  <!-- Spline Area & Line -->
  <path d="{area_d}" fill="url(#areaGrad-{mode})"/>
  <path class="spline" d="{line_d}" stroke="url(#lineGrad-{mode})" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>

  <!-- Peak Highlight -->
  <circle class="peakRing" cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4" fill="{t['emerald']}"/>
  <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4" fill="{t['emerald']}" stroke="{t['surface']}" stroke-width="1.5"/>
  <text x="{peak_x + label_dx:.1f}" y="{max(chart_top + 6, peak_y - 2):.1f}" text-anchor="{label_anchor}" class="mono" font-size="10" font-weight="700" fill="{t['emerald']}">Peak: {peak_val}/wk</text>

  <!-- Footer legend -->
  <text x="30" y="261" class="mono" font-size="9.5" fill="{t['dim']}">Auto-refreshed daily via GitHub Actions · updated {escape(m['updated_str'])}</text>
  {"".join(legend)}
</svg>
"""


def update_readme_recent(m: dict) -> None:
    if not README_PATH.exists():
        return
    content = README_PATH.read_text(encoding="utf-8")
    start_marker = "<!-- RECENT:START -->"
    end_marker = "<!-- RECENT:END -->"
    if start_marker not in content or end_marker not in content:
        return

    rows = [
        "| Repo | Language | Summary | Updated |",
        "| :--- | :--- | :--- | :---: |",
    ]
    for r in m["recent_repos"]:
        name = r["name"]
        url = r["url"]
        lang = (r.get("primaryLanguage") or {}).get("name") or "—"
        desc = (r.get("description") or "Active repository — open to explore code and README.").replace("|", "·").strip()
        if len(desc) > 84:
            desc = desc[:81].rstrip() + "…"
        pushed = fmt_short_date(r.get("pushedAt") or "")
        rows.append(f"| [**{name}**]({url}) | `{lang}` | {desc} | {pushed} |")

    block = f"{start_marker}\n" + "\n".join(rows) + f"\n{end_marker}"
    new_content = re.sub(
        rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}",
        block,
        content,
        flags=re.DOTALL,
    )
    if new_content != content:
        README_PATH.write_text(new_content, encoding="utf-8")


def main() -> None:
    user = fetch_data()
    metrics = compute_metrics(user)
    for mode, theme in THEMES.items():
        write_svg(f"stats-{mode}.svg", render_stats(metrics, theme, mode))
        write_svg(f"languages-{mode}.svg", render_languages(metrics, theme, mode))
        write_svg(f"activity-{mode}.svg", render_activity(metrics, theme, mode))
    update_readme_recent(metrics)
    print(
        f"Updated live telemetry for @{USERNAME}: "
        f"{metrics['total_contributions']} contribs, {metrics['public_repos']} public repos, "
        f"{len(metrics['top_langs'])} langs"
    )


if __name__ == "__main__":
    main()
