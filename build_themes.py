#!/usr/bin/env python3
"""Generate all 6 themed GitHub profile kits (v2 - THE WIRED).

Runs update_profile.py's live GitHub renderer if a token is passed via
GH_STATS_TOKEN or GITHUB_TOKEN (never saved to disk), so all 6 themes get
fresh real stats baked in immediately.
"""

from __future__ import annotations

import json
import math
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import update_profile as up  # noqa: E402

FONT_STACK = up.FONT_STACK

# Identity shown in the SVG panels. Override any field in ./profile.json,
# then run `python build_themes.py` to regenerate every theme.
DEFAULT_PROFILE: dict[str, object] = {
    "username": "Kuusetsu",
    "github_username": "Kuusetsu23",
    "display_name": "Kuusetsu",
    "alias": "Kuusetsu23",
    "tagline": "Informatics Engineering Student · IoT & Homelab Tinkerer · Practicum Assistant",
    "role": "Informatics Engineering Student · IoT & Homelab Tinkerer · Practicum Assistant",
    "mode": "Homelab & IoT",
    "status": "BUILDING & LEARNING",
    "contact": "Discord DMs",
    "contact_url": "https://discord.com/users/781402802919309314",
    "since": "N/A",
    "about": [
        "I study Informatics Engineering at Universitas Tadulako and serve as a practicum assistant.",
        "I self-host on an HP EliteDesk with CasaOS, Home Assistant, and Docker.",
        "I build IoT projects with ESP32 and ESPHome.",
        "I enjoy tinkering with reliable, self-hosted systems and connected devices.",
    ],
    "featured_projects": [
        {
            "name": "Kuusetsu23/Homelab",
            "url": "https://github.com/Kuusetsu23/Homelab",
            "description": "Homelab, self-hosted services, and IoT projects",
        }
    ],
}


def load_profile() -> dict[str, object]:
    profile = dict(DEFAULT_PROFILE)
    path = ROOT / "profile.json"
    if path.exists():
        profile.update(json.loads(path.read_text(encoding="utf-8")))
    return profile


PROFILE = load_profile()


def P(key: str) -> str:
    return str(PROFILE[key])

# Carefully tuned high-contrast palettes matching the original 6 themes + richer depth
THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "name": "dark",
        "bg0": "#050506",
        "bg1": "#111114",
        "card_bg": "#0a0a0c",
        "bar_bg": "#121318",
        "track": "#191b22",
        "border": "#4a4e58",
        "grid": "#5a5f6b",
        "accent": "#e6e8ee",
        "accent2": "#b9bdc7",
        "glow": "#ffffff",
        "glitch_a": "#6e7688",
        "glitch_b": "#d5d9e2",
        "text": "#d5d9e2",
        "text_hi": "#f6f7fa",
        "muted": "#727785",
        "sun_opacity": "0.11",
        "snake_color": "#ffffff",
        "snake_dots": "#1b1b21,#2c2e35,#4b4f5a,#8b909c,#e6e8ee",
        "badge1": "e6e8ee",
        "badge2": "8b909c",
        "views": "b9bdc7",
        "label_bg": "0a0a0c",
    },
    "matrix": {
        "name": "matrix",
        "bg0": "#010a04",
        "bg1": "#041c0d",
        "card_bg": "#030d06",
        "bar_bg": "#06190d",
        "track": "#0a2414",
        "border": "#0f7a3a",
        "grid": "#00c24e",
        "accent": "#00ff66",
        "accent2": "#b6ffd3",
        "glow": "#00ff66",
        "glitch_a": "#007d32",
        "glitch_b": "#b6ffd3",
        "text": "#d6f5e3",
        "text_hi": "#eafff1",
        "muted": "#589c72",
        "sun_opacity": "0.26",
        "snake_color": "#b6ffd3",
        "snake_dots": "#0b1c11,#0a3d1f,#0f7a3a,#00c24e,#00ff66",
        "badge1": "00ff66",
        "badge2": "b6ffd3",
        "views": "00c24e",
        "label_bg": "030d06",
    },
    "emerald": {
        "name": "emerald",
        "bg0": "#040907",
        "bg1": "#0b1b15",
        "card_bg": "#07100c",
        "bar_bg": "#0b1913",
        "track": "#10271e",
        "border": "#15803d",
        "grid": "#22c55e",
        "accent": "#4ade80",
        "accent2": "#5eead4",
        "glow": "#22c55e",
        "glitch_a": "#15803d",
        "glitch_b": "#5eead4",
        "text": "#dcefe4",
        "text_hi": "#f0fff6",
        "muted": "#64947e",
        "sun_opacity": "0.24",
        "snake_color": "#5eead4",
        "snake_dots": "#14211a,#14532d,#15803d,#22c55e,#86efac",
        "badge1": "22c55e",
        "badge2": "5eead4",
        "views": "15803d",
        "label_bg": "07100c",
    },
    "crimson": {
        "name": "crimson",
        "bg0": "#05050a",
        "bg1": "#1a0611",
        "card_bg": "#0b0b14",
        "bar_bg": "#150a14",
        "track": "#1f1220",
        "border": "#ff1f4b",
        "grid": "#ff1f4b",
        "accent": "#ff1f4b",
        "accent2": "#00e5ff",
        "glow": "#ff1f4b",
        "glitch_a": "#ff1f4b",
        "glitch_b": "#00e5ff",
        "text": "#dfe3f0",
        "text_hi": "#f4f6ff",
        "muted": "#757e9d",
        "sun_opacity": "0.30",
        "snake_color": "#00e5ff",
        "snake_dots": "#1c1620,#3b0d1e,#7a1230,#c4163f,#ff1f4b",
        "badge1": "ff1f4b",
        "badge2": "00e5ff",
        "views": "ff1f4b",
        "label_bg": "0b0b14",
    },
    "violet": {
        "name": "violet",
        "bg0": "#07040d",
        "bg1": "#19092b",
        "card_bg": "#0c0716",
        "bar_bg": "#150b24",
        "track": "#211238",
        "border": "#7a1fff",
        "grid": "#9a3cff",
        "accent": "#b44cff",
        "accent2": "#ff4fd8",
        "glow": "#b44cff",
        "glitch_a": "#7a1fff",
        "glitch_b": "#ff4fd8",
        "text": "#e9e1f5",
        "text_hi": "#f8f2ff",
        "muted": "#8679a3",
        "sun_opacity": "0.28",
        "snake_color": "#e9e1f5",
        "snake_dots": "#1a1428,#2e1a52,#5b2bb0,#9a3cff,#ff4fd8",
        "badge1": "b44cff",
        "badge2": "ff4fd8",
        "views": "9a3cff",
        "label_bg": "0c0716",
    },
    "amber": {
        "name": "amber",
        "bg0": "#080500",
        "bg1": "#1c1100",
        "card_bg": "#0d0900",
        "bar_bg": "#170f02",
        "track": "#261a05",
        "border": "#c77700",
        "grid": "#c77700",
        "accent": "#ffb000",
        "accent2": "#ffe08a",
        "glow": "#ffb000",
        "glitch_a": "#c77700",
        "glitch_b": "#fff0b3",
        "text": "#ffe9b8",
        "text_hi": "#fff6df",
        "muted": "#9c8248",
        "sun_opacity": "0.26",
        "snake_color": "#fff0b3",
        "snake_dots": "#1f180a,#3d2a00,#7a5400,#c78a00,#ffb000",
        "badge1": "ffb000",
        "badge2": "ffe08a",
        "views": "c78a00",
        "label_bg": "0d0900",
    },
}

WORKFLOW_YML = """name: Update profile

on:
  schedule:
    - cron: "0 */12 * * *"
  workflow_dispatch:
  push:
    branches:
      - main
      - master
    paths:
      - "theme.json"
      - "profile.json"
      - "scripts/update_profile.py"

permissions:
  contents: write

jobs:
  update:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Read theme colors from theme.json
        id: theme
        run: |
          python3 - <<'PY' >> "$GITHUB_OUTPUT"
          import json
          t = json.load(open("theme.json", encoding="utf-8"))
          print(f"snake_color={t['snake_color']}")
          print(f"snake_dots={t['snake_dots']}")
          PY

      - name: Generate contribution snake
        uses: Platane/snk/svg-only@v3
        with:
          github_user_name: ${{ github.repository_owner }}
          outputs: |
            assets/snake.svg?color_snake=${{ steps.theme.outputs.snake_color }}&color_dots=${{ steps.theme.outputs.snake_dots }}

      - name: Update language matrix, telemetry & OSS cards
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          GH_STATS_TOKEN: ${{ secrets.GH_STATS_TOKEN }}
          GITHUB_USERNAME: ${{ github.repository_owner }}
          PROFILE_ROOT: ${{ github.workspace }}
          LANG_MODE: commit-weighted
        run: python3 scripts/update_profile.py

      - name: Commit updated assets
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add assets/snake.svg assets/languages.svg assets/telemetry.svg assets/oss.svg
          git diff --cached --quiet || (git commit -m "chore: update wired telemetry & snake" && git push)
"""


def typing_clip(clip_id: str, x: float, y: float, h: float, text: str, char_w: float, dur: float, start: float, end: float) -> str:
    n = max(1, len(text))
    kt = ["0.0"]
    vals = ["0"]
    for i in range(1, n + 1):
        t = start + (end - start) * (i / n)
        w = round(i * char_w + (6 if i == n else 0), 1)
        kt.append(f"{t / dur:.5f}")
        vals.append(f"{w}")
    return (
        f'<clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="0" height="{h}">'
        f'<animate attributeName="width" calcMode="discrete" dur="{dur}s" repeatCount="indefinite" '
        f'keyTimes="{";".join(kt)}" values="{";".join(vals)}"/></rect></clipPath>'
    )


def render_header(t: dict[str, str]) -> str:
    name = up.esc(P("display_name"))
    name_fs = min(88, max(28, int(470 / max(1, len(P("display_name"))) / 0.61)))
    name_w = min(470, int(len(P("display_name")) * 0.61 * name_fs))
    # Subtle animated scrolling horizontal perspective lines (horizon y=268, bottom y=336)
    h_lines = []
    for k in range(6):
        begin = f"{-k * 0.55:.2f}s"
        h_lines.append(
            f'<line x1="0" y1="268" x2="1000" y2="268" stroke="{t["grid"]}" stroke-opacity="0">'
            f'<animate attributeName="y1" values="268;271;279;294;316;338" dur="3.3s" begin="{begin}" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="268;271;279;294;316;338" dur="3.3s" begin="{begin}" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="0.08;0.34;0.42;0.38;0.24;0" dur="3.3s" begin="{begin}" repeatCount="indefinite"/>'
            f'</line>'
        )
    # Perspective radial lines
    v_lines = []
    for vx in range(220, 790, 20):
        bx = 500 + (vx - 500) * 5.8
        v_lines.append(
            f'<line x1="{vx}" y1="268" x2="{bx:.0f}" y2="338" stroke="{t["grid"]}" stroke-opacity=".26"/>'
        )

    # Iconic Serial Experiments Lain power-line poles & overhead wires on silhouette horizon
    poles = (
        f'<g stroke="{t["accent2"]}" stroke-opacity=".14" fill="none">'
        # Left distant pole
        f'<path d="M118 268V158M94 172h48M100 186h36" stroke-width="2"/>'
        # Right near pole (framed behind reticle)
        f'<path d="M936 268V96M902 114h68M908 134h56M916 154h40" stroke-width="2.2"/>'
        # Far center-left pole
        f'<path d="M640 268V204M626 214h28" stroke-width="1.4"/>'
        # Sweeping catenary wires connecting the wired sky
        f'<path d="M-20 156 Q50 180 118 172 Q380 232 640 214 Q790 198 936 114 Q975 104 1020 118" stroke-width="1"/>'
        f'<path d="M-20 170 Q50 196 118 186 Q380 244 640 214 Q790 216 936 134 Q975 122 1020 140" stroke-width="0.9"/>'
        f'<path d="M118 172 Q520 202 936 154" stroke-width="0.7" stroke-opacity=".1"/>'
        f'</g>'
    )

    # Floating subtle signal particles / digital rain specks
    particles = []
    specs = [
        (46, 52, 2.2, "6s", "0s"),
        (174, 88, 1.8, "7.5s", "1.2s"),
        (312, 40, 1.6, "5.8s", "0.7s"),
        (468, 72, 2.0, "8.2s", "2.1s"),
        (590, 56, 1.5, "6.4s", "3.0s"),
        (686, 108, 1.9, "7.1s", "0.4s"),
        (742, 64, 1.6, "5.4s", "1.8s"),
        (960, 74, 2.2, "6.9s", "2.5s"),
        (256, 228, 1.6, "7.8s", "0.9s"),
        (612, 232, 1.8, "6.2s", "1.6s"),
    ]
    for px, py, pr, dur, beg in specs:
        particles.append(
            f'<circle cx="{px}" cy="{py}" r="{pr}" fill="{t["accent"]}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.55;0" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{py};{py - 28};{py - 56}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Reticle degree tick marks
    ticks = []
    for deg in range(0, 360, 15):
        r1 = 104 if deg % 45 == 0 else 108
        r2 = 114
        rad = math.radians(deg)
        x1, y1 = r1 * math.cos(rad), r1 * math.sin(rad)
        x2, y2 = r2 * math.cos(rad), r2 * math.sin(rad)
        ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{t["accent"]}" stroke-opacity="{"0.75" if deg % 45 == 0 else "0.28"}" stroke-width="{"1.5" if deg % 45 == 0 else "1"}"/>'
        )

    ticker = "CLOSE THE WORLD  //  txEn eht nepO  //  NO MATTER WHERE YOU GO, EVERYONE IS CONNECTED  //  PRESENT DAY. PRESENT TIME.  //  "
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 370" width="1000" height="370" role="img" aria-label="{name} - the wired">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{t["bg0"]}"/>
    <stop offset="0.72" stop-color="{t["bg1"]}"/>
    <stop offset="1" stop-color="{t["bg0"]}"/>
  </linearGradient>
  <radialGradient id="sun" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{t["glow"]}" stop-opacity="{t["sun_opacity"]}"/>
    <stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="band" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".075"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".36"/></pattern>
  <clipPath id="frame"><rect width="1000" height="370" rx="10"/></clipPath>
  <filter id="glow" x="-25%" y="-40%" width="150%" height="180%">
    <feGaussianBlur stdDeviation="3.6" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<style>
  text{{font-family:{FONT_STACK}}}
  .t{{animation-duration:5s;animation-iteration-count:infinite;animation-timing-function:steps(1,end)}}
  .r{{animation-name:gr}}.c{{animation-name:gc}}.m{{animation-name:gm}}.s{{animation-name:gs}}
  @keyframes gr{{0%,88%,100%{{transform:translate(-3px,0)}}89%{{transform:translate(-16px,3px)}}91%{{transform:translate(9px,-3px)}}93%{{transform:translate(-7px,1px)}}95%{{transform:translate(-3px,0)}}}}
  @keyframes gc{{0%,88%,100%{{transform:translate(3px,0)}}89%{{transform:translate(16px,-3px)}}91%{{transform:translate(-9px,3px)}}93%{{transform:translate(7px,-1px)}}95%{{transform:translate(3px,0)}}}}
  @keyframes gm{{0%,88%,100%{{transform:translate(0,0)}}90%{{transform:translate(4px,0)}}92%{{transform:translate(-4px,0)}}}}
  @keyframes gs{{0%,88%,94%,100%{{opacity:0}}89%{{opacity:0.8;transform:translate(-18px,0)}}91%{{opacity:0.6;transform:translate(22px,0)}}93%{{opacity:0.35;transform:translate(-8px,0)}}}}
</style>

<g clip-path="url(#frame)">
  <rect width="1000" height="370" fill="url(#bg)"/>
  <circle cx="818" cy="158" r="225" fill="url(#sun)"/>
  {poles}
  {''.join(particles)}

  <!-- Scrolling perspective synthwave floor -->
  <g>{''.join(h_lines)}{''.join(v_lines)}</g>
  <line x1="0" y1="268" x2="1000" y2="268" stroke="{t["accent"]}" stroke-width="1.6" filter="url(#glow)"/>

  <!-- Layer 07 rotating telemetry reticle -->
  <g transform="translate(818 158)">
    <g>{''.join(ticks)}<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="90s" repeatCount="indefinite"/></g>
    <circle r="96" fill="none" stroke="{t["accent"]}" stroke-opacity=".5" stroke-dasharray="2 8">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="55s" repeatCount="indefinite"/>
    </circle>
    <circle r="76" fill="none" stroke="{t["accent2"]}" stroke-opacity=".8" stroke-width="2" stroke-dasharray="36 12 4 12">
      <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="24s" repeatCount="indefinite"/>
    </circle>
    <circle r="54" fill="none" stroke="{t["accent"]}" stroke-opacity=".42" stroke-width="1.5"/>
    <g>
      <circle cx="76" cy="0" r="3.6" fill="{t["accent2"]}" filter="url(#glow)"/>
      <circle cx="-96" cy="0" r="2.6" fill="{t["accent"]}"/>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="12s" repeatCount="indefinite"/>
    </g>
    <line x1="-118" y1="0" x2="118" y2="0" stroke="{t["accent"]}" stroke-opacity=".2"/>
    <line x1="0" y1="-118" x2="0" y2="118" stroke="{t["accent"]}" stroke-opacity=".2"/>
    <text y="-16" text-anchor="middle" font-size="10" letter-spacing="4" fill="{t["muted"]}">LAYER</text>
    <text y="22" text-anchor="middle" font-size="40" font-weight="800" fill="#ffffff" fill-opacity=".95">07</text>
    <text y="39" text-anchor="middle" font-size="8.5" letter-spacing="2.5" fill="{t["accent2"]}" fill-opacity=".8">NODE:0x22</text>
  </g>

  <!-- Top HUD bar -->
  <text x="28" y="34" font-size="11.5" letter-spacing="2" fill="{t["muted"]}">NAVI://{up.esc(P("username").upper())}  <tspan fill="{t["accent2"]}" fill-opacity=".6">::  COPLAND OS v7.4</tspan></text>
  <text x="774" y="34" font-size="11.5" letter-spacing="2" fill="{t["muted"]}">LAYER 07</text>
  <circle cx="866" cy="30" r="4" fill="{t["glow"]}" filter="url(#glow)">
    <animate attributeName="opacity" values="1;0.15;1" dur="1.4s" repeatCount="indefinite"/>
  </circle>
  <text x="878" y="34" font-size="11.5" letter-spacing="2" fill="{t["accent"]}">ONLINE</text>

  <!-- Eyebrow + Glitch hero name -->
  <text x="60" y="96" font-size="14" letter-spacing="7" fill="{t["accent2"]}">// THE WIRED</text>

  <g font-size="{name_fs}" font-weight="800" letter-spacing="1">
    <text class="t r" x="56" y="180" fill="{t["glitch_a"]}" fill-opacity=".9">{name}</text>
    <text class="t c" x="56" y="180" fill="{t["glitch_b"]}" fill-opacity=".88" filter="url(#glow)">{name}</text>
    <text class="t m" x="56" y="180" fill="{t["text_hi"]}">{name}</text>
  </g>
  <!-- Horizontal slice glitch artifacts -->
  <rect class="t s" x="56" y="132" width="{name_w}" height="5" fill="{t["accent2"]}"/>
  <rect class="t s" x="88" y="160" width="{int(name_w * 0.8)}" height="3" fill="{t["accent"]}"/>

  <!-- Subtitle + blinking cursor (always legible on frame 0) -->
  <text x="60" y="218" font-size="22" fill="{t["accent"]}" xml:space="preserve">&gt; present day. present time.</text>
  <rect x="436" y="199" width="11" height="22" fill="{t["accent"]}">
    <animate attributeName="opacity" calcMode="discrete" dur="1.1s" repeatCount="indefinite"
      keyTimes="0;0.5" values="1;0"/>
  </rect>
  <text x="60" y="246" font-size="13.5" fill="{t["muted"]}" letter-spacing="1">{up.esc(P("tagline"))}  ·  {up.esc(P("contact").lower())} open</text>

  <!-- CRT scanlines + sweep band -->
  <rect width="1000" height="370" fill="url(#scan)"/>
  <rect width="1000" height="72" y="-72" fill="url(#band)">
    <animate attributeName="y" from="-72" to="370" dur="5.2s" repeatCount="indefinite"/>
  </rect>

  <!-- Scrolling ticker -->
  <rect y="338" width="1000" height="32" fill="{t["bg0"]}"/>
  <line x1="0" y1="338.5" x2="1000" y2="338.5" stroke="{t["border"]}" stroke-opacity=".75"/>
  <g font-size="11" letter-spacing="1" fill="{t["muted"]}">
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-1100 0" dur="34s" repeatCount="indefinite"/>
    <text x="0" y="358" textLength="1100" lengthAdjust="spacing" xml:space="preserve">{ticker}</text>
    <text x="1100" y="358" textLength="1100" lengthAdjust="spacing" xml:space="preserve">{ticker}</text>
  </g>
</g>
<rect x=".75" y=".75" width="998.5" height="368.5" rx="10" fill="none" stroke="{t["border"]}" stroke-opacity=".9" stroke-width="1.5"/>
<path d="M16 40V16h24M984 40V16H960" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-opacity=".85"/>
</svg>'''


def render_terminal(t: dict[str, str], stats: dict | None = None) -> str:
    dur = 18.0
    lines = [
        ("l0", 92, "$ ", "whoami", 0.005, 0.035),
        ("l1", 124, "", f"{P('alias')} // {P('tagline')}", 0.04, 0.10),
        ("l2", 156, "$ ", "cat availability.txt", 0.11, 0.15),
        ("l3", 188, f"{P('contact').lower()} ........ ", P("status"), 0.16, 0.21),
        ("l4", 220, "$ ", "./connect --layer 07", 0.22, 0.265),
        ("l5", 252, "&gt; establishing link ........... ", "[ OK ]", 0.275, 0.33),
        ("l6", 284, "&gt; identity .................... ", "verified", 0.34, 0.39),
        ("l7", 316, "&gt; telemetry sync .............. ", "auto (12h)", 0.40, 0.45),
        ("l8", 348, "", "present day. present time.", 0.46, 0.51),
        ("l9", 380, "$ ", "", 0.52, 0.535),
    ]
    clips = []
    for cid, y, p1, p2, s, e in lines[2:]:
        plain_len = len(p1.replace("&gt;", ">")) + len(p2)
        clips.append(typing_clip(cid, 44, y - 18, 26, "x" * max(1, plain_len), 10.2, dur, s * dur, e * dur))

    abbr = {"TypeScript": "TS", "JavaScript": "JS", "PowerShell": "PS", "GDScript": "GDS", "Objective-C++": "ObjC++"}
    top_langs = " · ".join(abbr.get(l["name"], l["name"]) for l in (stats or {}).get("languages", [])[:3]) or "NO LANGUAGE DATA"
    contribs_txt = str((stats or {}).get("total_contribs", 0))
    # Crisp symmetrical Ghost/Wired node ASCII emblem inside right pane
    neofetch = (
        f'<g transform="translate(648 76)">'
        f'<rect width="316" height="308" rx="8" fill="{t["track"]}" fill-opacity="0.38" stroke="{t["border"]}" stroke-opacity="0.45"/>'
        f'<text x="16" y="26" font-size="11" letter-spacing="2" fill="{t["accent2"]}">// NAVI NEOFETCH</text>'
        f'<line x1="16" y1="36" x2="300" y2="36" stroke="{t["muted"]}" stroke-opacity=".28"/>'
        f'<g font-size="12.5" fill="{t["accent"]}" xml:space="preserve">'
        f'<text x="158" y="68" text-anchor="middle">  .--------.  </text>'
        f'<text x="158" y="84" text-anchor="middle"> /  ^    ^  \\ </text>'
        f'<text x="158" y="100" text-anchor="middle">|   o    o   |</text>'
        f'<text x="158" y="116" text-anchor="middle">|     __     |</text>'
        f'<text x="158" y="132" text-anchor="middle">|  /\\/\\/\\/\\  |</text>'
        f'<text x="158" y="148" text-anchor="middle"> \'-\' \'--\' \'-\' </text>'
        f'</g>'
        f'<line x1="16" y1="166" x2="300" y2="166" stroke="{t["muted"]}" stroke-opacity=".25"/>'
        f'<g font-size="12">'
        f'<text x="20" y="192" fill="{t["muted"]}">os</text><text x="116" y="192" fill="{t["text_hi"]}" font-weight="700">wired-os 7.4</text>'
        f'<text x="20" y="216" fill="{t["muted"]}">host</text><text x="116" y="216" fill="{t["text_hi"]}" font-weight="700">{up.esc(P("display_name"))}</text>'
        f'<text x="20" y="240" fill="{t["muted"]}">uptime</text><text x="116" y="240" fill="{t["accent2"]}" font-weight="700">since {up.esc(P("since"))}</text>'
        f'<text x="20" y="264" fill="{t["muted"]}">contribs</text><text x="116" y="264" fill="{t["accent"]}" font-weight="700">{contribs_txt} (1y)</text>'
        f'<text x="20" y="288" fill="{t["muted"]}">core</text><text x="116" y="288" fill="{t["text"]}">{up.esc(up.truncate(top_langs, 22))}</text>'
        f'</g>'
        f'</g>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 442" width="1000" height="442" role="img" aria-label="terminal - {up.esc(P("alias"))}, {up.esc(P("tagline"))}, {up.esc(P("contact"))} open for work">
<defs>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".28"/></pattern>
  {''.join(clips)}
</defs>
<style>text{{font-family:{FONT_STACK}}}</style>

<rect x=".75" y=".75" width="998.5" height="440.5" rx="10" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-opacity=".9" stroke-width="1.5"/>
<path d="M.75 44V11.5Q.75 .75 11.5 .75H988.5Q999.25 .75 999.25 11.5V44Z" fill="{t["bar_bg"]}"/>
<line x1="1" y1="44" x2="999" y2="44" stroke="{t["border"]}" stroke-opacity=".5"/>
<circle cx="28" cy="22" r="5.8" fill="{t["glow"]}"/>
<circle cx="49" cy="22" r="5.8" fill="{t["muted"]}" fill-opacity=".6"/>
<circle cx="70" cy="22" r="5.8" fill="{t["accent"]}" fill-opacity=".85"/>
<text x="500" y="27" text-anchor="middle" font-size="13" fill="{t["muted"]}" letter-spacing="1.2">{up.esc(P("username").lower())}@wired: ~ [layer 07]</text>
<text x="974" y="27" text-anchor="end" font-size="11" fill="{t["accent2"]}" fill-opacity=".75">zsh</text>

<text x="44" y="92" font-size="16.5" xml:space="preserve"><tspan fill="{t["glow"]}">$ </tspan><tspan fill="{t["text_hi"]}">whoami</tspan></text>
<text x="44" y="124" font-size="16.5" xml:space="preserve"><tspan fill="{t["accent2"]}">{up.esc(P("alias"))} // {up.esc(P("tagline"))}</tspan></text>
<g clip-path="url(#l2)"><text x="44" y="156" font-size="16.5" xml:space="preserve"><tspan fill="{t["glow"]}">$ </tspan><tspan fill="{t["text_hi"]}">cat availability.txt</tspan></text></g>
<g clip-path="url(#l3)"><text x="44" y="188" font-size="16.5" xml:space="preserve"><tspan fill="{t["muted"]}">{up.esc(P("contact").lower())} ........ </tspan><tspan fill="{t["accent"]}" font-weight="700">{up.esc(P("status"))}</tspan></text></g>
<g clip-path="url(#l4)"><text x="44" y="220" font-size="16.5" xml:space="preserve"><tspan fill="{t["glow"]}">$ </tspan><tspan fill="{t["text_hi"]}">./connect --layer 07</tspan></text></g>
<g clip-path="url(#l5)"><text x="44" y="252" font-size="16.5" xml:space="preserve"><tspan fill="{t["muted"]}">&gt; establishing link ........... </tspan><tspan fill="{t["accent"]}" font-weight="700">[ OK ]</tspan></text></g>
<g clip-path="url(#l6)"><text x="44" y="284" font-size="16.5" xml:space="preserve"><tspan fill="{t["muted"]}">&gt; identity .................... </tspan><tspan fill="{t["accent2"]}">verified</tspan></text></g>
<g clip-path="url(#l7)"><text x="44" y="316" font-size="16.5" xml:space="preserve"><tspan fill="{t["muted"]}">&gt; telemetry sync .............. </tspan><tspan fill="{t["accent2"]}">auto (12h)</tspan></text></g>
<g clip-path="url(#l8)"><text x="44" y="348" font-size="16.5" xml:space="preserve"><tspan fill="{t["text_hi"]}">present day. present time.</tspan></text></g>
<g clip-path="url(#l9)"><text x="44" y="380" font-size="16.5" xml:space="preserve"><tspan fill="{t["glow"]}">$ </tspan></text></g>
<rect x="66" y="364" width="10" height="19" fill="{t["accent"]}" opacity="0">
  <animate attributeName="opacity" calcMode="discrete" dur="18s" repeatCount="indefinite"
    keyTimes="0;0.54;0.57;0.60;0.63;0.66;0.69;0.72;0.75;0.78;0.81;0.84;0.87;0.90;0.93;0.96"
    values="0;1;0;1;0;1;0;1;0;1;0;1;0;1;0;1"/>
</rect>

{neofetch}

<!-- Bottom TTY status bar -->
<line x1="1" y1="406" x2="999" y2="406" stroke="{t["border"]}" stroke-opacity=".35"/>
<text x="24" y="428" font-size="10.5" letter-spacing="1.5" fill="{t["muted"]}">TTY0  //  127.0.0.1:0777  //  UTF-8</text>
<text x="976" y="428" text-anchor="end" font-size="10.5" letter-spacing="1.5" fill="{t["accent2"]}" fill-opacity=".8">SESSION: ENCRYPTED</text>

<rect x="1" y="45" width="998" height="396" rx="9" fill="url(#scan)"/>
</svg>'''


def render_divider(t: dict[str, str]) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 30" width="1000" height="30" role="img" aria-label="divider">
<defs>
  <linearGradient id="g1" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{t["accent"]}"/>
    <stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="g2" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t["accent2"]}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{t["accent2"]}"/>
    <stop offset="1" stop-color="{t["accent2"]}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="cl"><rect x="0" y="13" width="1000" height="4"/></clipPath>
</defs>
<line x1="0" y1="15" x2="446" y2="15" stroke="{t["muted"]}" stroke-opacity=".38"/>
<line x1="554" y1="15" x2="1000" y2="15" stroke="{t["muted"]}" stroke-opacity=".38"/>
<g stroke="{t["muted"]}" stroke-opacity=".35">
  <line x1="120" y1="12" x2="120" y2="18"/><line x1="280" y1="12" x2="280" y2="18"/>
  <line x1="720" y1="12" x2="720" y2="18"/><line x1="880" y1="12" x2="880" y2="18"/>
</g>
<g clip-path="url(#cl)">
  <rect y="14" width="180" height="2" fill="url(#g1)" x="-180">
    <animate attributeName="x" from="-180" to="1000" dur="4.6s" repeatCount="indefinite"/>
  </rect>
  <rect y="14" width="120" height="2" fill="url(#g2)" x="1000">
    <animate attributeName="x" from="1000" to="-120" dur="6.2s" repeatCount="indefinite"/>
  </rect>
</g>
<path d="M460 15l11-7 11 7-11 7z" fill="none" stroke="{t["accent"]}" stroke-width="1.4"/>
<path d="M489 15l11-7 11 7-11 7z" fill="{t["accent2"]}">
  <animate attributeName="fill-opacity" values="1;.25;1" dur="2.2s" repeatCount="indefinite"/>
</path>
<path d="M518 15l11-7 11 7-11 7z" fill="none" stroke="{t["accent"]}" stroke-width="1.4"/>
</svg>'''


def render_cards(t: dict[str, str]) -> str:
    status_raw = P("status")
    status = up.esc(status_raw)
    status_w = max(152, int(len(P("status")) * 9.6 + 40))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 242" width="1000" height="242" role="img" aria-label="identity and availability: {up.esc(P("display_name"))}, {up.esc(P("status"))}, {up.esc(P("contact"))}">
<defs>
  <linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["card_bg"]}"/>
    <stop offset="1" stop-color="{t["bar_bg"]}"/>
  </linearGradient>
  <filter id="cglow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="2.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<style>text{{font-family:{FONT_STACK}}}</style>

<g transform="translate(0 0)">
  <polygon points="16,0 488,0 488,218 472,234 0,234 0,16" fill="url(#cbg)" stroke="{t["border"]}" stroke-width="1.5" stroke-opacity="0.85">
    <animate attributeName="stroke-opacity" values="0.45;0.98;0.45" dur="4s" repeatCount="indefinite"/>
  </polygon>
  <text x="28" y="40" font-size="14" letter-spacing="4" font-weight="700" fill="{t["accent"]}">// IDENTITY</text>
  <text x="460" y="40" text-anchor="end" font-size="10.5" letter-spacing="2" fill="{t["muted"]}">ID:0x2222</text>
  <line x1="28" y1="56" x2="460" y2="56" stroke="{t["muted"]}" stroke-opacity=".35"/>
  <text x="28" y="92" font-size="15" fill="{t["muted"]}">handle</text>
  <text x="190" y="92" font-size="15" font-weight="700" fill="{t["text_hi"]}">{up.esc(P("display_name"))}</text>
  <text x="28" y="124" font-size="15" fill="{t["muted"]}">alias</text>
  <text x="190" y="124" font-size="15" font-weight="700" fill="{t["text"]}">{up.esc(P("alias"))}</text>
  <text x="28" y="156" font-size="15" fill="{t["muted"]}">role</text>
  <text x="190" y="156" font-size="15" font-weight="700" fill="{t["accent2"]}">{up.esc(P("role"))}</text>
  <text x="28" y="188" font-size="15" fill="{t["muted"]}">mode</text>
  <text x="190" y="188" font-size="15" font-weight="700" fill="{t["text"]}">{up.esc(P("mode"))}</text>
  <text x="28" y="216" font-size="12" fill="{t["muted"]}">since</text>
  <text x="190" y="216" font-size="12" fill="{t["accent2"]}">{up.esc(P("since"))} · the wired</text>
  <path d="M448 222h24" stroke="{t["accent2"]}" stroke-width="2" stroke-opacity=".75"/>
  <path d="M14 26V14h12" fill="none" stroke="{t["accent"]}" stroke-width="1.5" stroke-opacity=".7"/>
</g>

<g transform="translate(512 0)">
  <polygon points="16,0 488,0 488,218 472,234 0,234 0,16" fill="url(#cbg)" stroke="{t["border"]}" stroke-width="1.5" stroke-opacity="0.85">
    <animate attributeName="stroke-opacity" values="0.45;0.98;0.45" dur="4s" begin="1.2s" repeatCount="indefinite"/>
  </polygon>
  <text x="28" y="40" font-size="14" letter-spacing="4" font-weight="700" fill="{t["accent"]}">// AVAILABILITY</text>
  <text x="460" y="40" text-anchor="end" font-size="10.5" letter-spacing="2" fill="{t["muted"]}">TX:OPEN</text>
  <line x1="28" y1="56" x2="460" y2="56" stroke="{t["muted"]}" stroke-opacity=".35"/>
  <text x="28" y="92" font-size="15" fill="{t["muted"]}">status</text>
  <circle cx="198" cy="87" r="4.8" fill="{t["accent"]}" filter="url(#cglow)">
    <animate attributeName="opacity" values="1;.2;1" dur="1.5s" repeatCount="indefinite"/>
  </circle>
  <text x="212" y="92" font-size="15" font-weight="800" fill="{t["accent"]}">ONLINE</text>
  <text x="28" y="124" font-size="15" fill="{t["muted"]}">layer</text>
  <text x="190" y="124" font-size="15" font-weight="700" fill="{t["text_hi"]}">07</text>
  <text x="28" y="156" font-size="15" fill="{t["muted"]}">work</text>
  <rect x="184" y="139" width="{status_w}" height="24" rx="4" fill="{t["accent"]}" fill-opacity="0.14" stroke="{t["accent"]}" stroke-opacity="0.65"/>
  <text x="{184 + status_w // 2}" y="156" text-anchor="middle" font-size="13.5" font-weight="800" fill="{t["text_hi"]}">{status}</text>
  <text x="28" y="188" font-size="15" fill="{t["muted"]}">contact</text>
  <text x="190" y="188" font-size="15" font-weight="700" fill="{t["accent2"]}">{up.esc(P("contact"))}</text>
  <text x="28" y="216" font-size="12" fill="{t["muted"]}">signal</text>
  <text x="190" y="216" font-size="12" fill="{t["accent2"]}">stable · low latency</text>
  <path d="M448 222h24" stroke="{t["accent2"]}" stroke-width="2" stroke-opacity=".75"/>
  <path d="M14 26V14h12" fill="none" stroke="{t["accent"]}" stroke-width="1.5" stroke-opacity=".7"/>
</g>
</svg>'''


def render_about(t: dict[str, str]) -> str:
    about_lines = [str(x) for x in (PROFILE.get("about") or DEFAULT_PROFILE["about"])][:4]
    about_svg = []
    for i, line in enumerate(about_lines):
        y = 96 + i * 32
        parts = line.split("**")
        spans = []
        for j, part in enumerate(parts):
            if not part:
                continue
            if j % 2 == 1:
                spans.append(f'<tspan fill="{t["text_hi"]}" font-weight="700">{up.esc(part)}</tspan>')
            else:
                spans.append(f'<tspan fill="{t["text"]}">{up.esc(part)}</tspan>')
        about_svg.append(
            f'<text x="28" y="{y}" font-size="12" fill="{t["muted"]}">{i + 1:02d}</text>'
            f'<text x="64" y="{y}" font-size="15.5" xml:space="preserve">'
            f'<tspan fill="{t["accent"]}">&gt; </tspan>' + "".join(spans) + '</text>'
        )
    about_svg_str = "".join(about_svg)
    about_aria = up.esc(" ".join(line.replace("**", "") for line in about_lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 226" width="1000" height="226" role="img" aria-label="How I work: {about_aria}">
<defs>
  <linearGradient id="abg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t["card_bg"]}"/>
    <stop offset="1" stop-color="{t["bar_bg"]}"/>
  </linearGradient>
</defs>
<style>text{{font-family:{FONT_STACK}}}</style>
<polygon points="16,0 1000,0 1000,206 984,222 0,222 0,16" fill="url(#abg)" stroke="{t["border"]}" stroke-width="1.5" stroke-opacity="0.85">
  <animate attributeName="stroke-opacity" values="0.45;0.98;0.45" dur="4.4s" repeatCount="indefinite"/>
</polygon>
<text x="28" y="40" font-size="14" letter-spacing="4" font-weight="700" fill="{t["accent"]}">// HOW I WORK</text>
<text x="972" y="40" text-anchor="end" font-size="10.5" letter-spacing="2" fill="{t["muted"]}">PROTOCOLS: 04</text>
<line x1="28" y1="56" x2="972" y2="56" stroke="{t["muted"]}" stroke-opacity=".35"/>

{about_svg_str}

<path d="M960 210h24" stroke="{t["accent2"]}" stroke-width="2" stroke-opacity=".75"/>
<path d="M14 26V14h12" fill="none" stroke="{t["accent"]}" stroke-width="1.5" stroke-opacity=".7"/>
</svg>'''


def render_footer(t: dict[str, str]) -> str:
    wave = "M0 70H120L135 70L150 28L165 106L180 54L195 70H470L485 70L500 22L515 114L530 50L545 70H820L835 70L850 28L865 106L880 54L895 70H1000"
    grid_ticks = "".join(
        f'<line x1="{x}" y1="0" x2="{x}" y2="160" stroke="{t["muted"]}" stroke-opacity="0.06"/>'
        for x in range(50, 1000, 50)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 160" width="1000" height="160" role="img" aria-label="connection stable - see you in the wired">
<defs>
  <linearGradient id="fbg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{t["card_bg"]}"/>
    <stop offset="1" stop-color="{t["bg0"]}"/>
  </linearGradient>
  <filter id="glow" x="-5%" y="-50%" width="110%" height="200%">
    <feGaussianBlur stdDeviation="3.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="fframe"><rect width="1000" height="160" rx="10"/></clipPath>
</defs>
<style>text{{font-family:{FONT_STACK}}}</style>
<g clip-path="url(#fframe)">
  <rect width="1000" height="160" fill="url(#fbg)"/>
  {grid_ticks}
  <line x1="0" y1="70" x2="1000" y2="70" stroke="{t["muted"]}" stroke-opacity=".14" stroke-dasharray="3 5"/>
  <path d="{wave}" pathLength="1000" fill="none" stroke="{t["accent"]}" stroke-opacity=".18" stroke-width="2" stroke-linejoin="round"/>
  <path d="{wave}" pathLength="1000" fill="none" stroke="{t["accent"]}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="230 1000" filter="url(#glow)">
    <animate attributeName="stroke-dashoffset" from="230" to="-1000" dur="4.2s" repeatCount="indefinite"/>
  </path>
  <path d="{wave}" pathLength="1000" fill="none" stroke="#ffffff" stroke-width="1.2" stroke-opacity=".75" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="60 1000">
    <animate attributeName="stroke-dashoffset" from="230" to="-1000" dur="4.2s" repeatCount="indefinite"/>
  </path>
  <text x="26" y="136" font-size="10" letter-spacing="2" fill="{t["muted"]}">PROTO: NAVI-7</text>
  <text x="500" y="136" text-anchor="middle" font-size="12" letter-spacing="4" fill="{t["accent2"]}">CONNECTION STABLE  //  SEE YOU IN THE WIRED</text>
  <text x="974" y="136" text-anchor="end" font-size="10" letter-spacing="2" fill="{t["accent"]}">SIGNAL: 100%</text>
</g>
<rect x=".75" y=".75" width="998.5" height="158.5" rx="10" fill="none" stroke="{t["border"]}" stroke-opacity=".9" stroke-width="1.5"/>
<path d="M16 144h22M962 144h22" stroke="{t["accent"]}" stroke-opacity=".45" stroke-width="1.2"/>
</svg>'''


def render_readme(t: dict[str, str]) -> str:
    name = up.esc(P("display_name"))
    alias = up.esc(P("alias"))
    tagline = up.esc(P("tagline"))
    status_raw = P("status")
    status = up.esc(status_raw)
    contact = up.esc(P("contact"))
    contact_url = up.esc(P("contact_url"))
    github_username = up.esc(P("github_username"))
    github_url = f"https://github.com/{github_username}"
    status_badge = "_".join(status_raw.upper().replace("&", "AND").split())
    about_text = up.esc(" ".join(str(line).replace("**", "") for line in PROFILE.get("about", [])))
    featured_projects = PROFILE.get("featured_projects") or []
    featured_links = "\n".join(
        f"- [{up.esc(str(project['name']))}]({up.esc(str(project['url']))})"
        for project in featured_projects
    )
    return f'''<div align="center">

<img src="assets/header.svg" width="100%" alt="{name} - the wired" />

<img src="assets/terminal.svg" width="100%" alt="terminal: {alias} // {tagline}; {status}; contact: {contact}." />

<img src="assets/divider.svg" width="100%" alt="" />

<img src="assets/cards.svg" width="100%" alt="Identity: {name}. Availability: {status}, {contact}." />

<img src="assets/languages.svg" width="100%" alt="Programming languages used by {name}, automatically gathered from GitHub contributions" />

<img src="assets/telemetry.svg" width="100%" alt="GitHub contribution telemetry, streaks, weekday cadence and 52-week waveform" />

<img src="assets/about.svg" width="100%" alt="{about_text}" />

<img src="assets/oss.svg" width="100%" alt="Featured public repositories and open-source contributions" />

<img src="assets/divider.svg" width="100%" alt="" />

<img src="assets/snake.svg" width="100%" alt="contribution snake" />

**GitHub profile:** [@{github_username}]({github_url})

**Featured project**
{featured_links}

<br><br>

<img src="https://img.shields.io/badge/STATUS-{status_badge}-{t["badge1"]}?style=for-the-badge&labelColor={t["label_bg"]}" alt="status: {status}" />
<a href="{contact_url}"><img src="https://img.shields.io/badge/DISCORD-DMs_OPEN-{t["badge2"]}?style=for-the-badge&logo=discord&logoColor=white&labelColor={t["label_bg"]}" alt="{contact}" /></a>
<img src="https://img.shields.io/badge/STATS-AUTO_SYNC_12H-{t["badge1"]}?style=for-the-badge&logo=githubactions&logoColor=white&labelColor={t["label_bg"]}" alt="auto-sync every 12 hours" />
<a href="{github_url}"><img src="https://komarev.com/ghpvc/?username={github_username}&label=CONNECTIONS&color={t["views"]}&style=for-the-badge" alt="profile views" /></a>

<br><br>

<img src="assets/footer.svg" width="100%" alt="connection stable - see you in the wired" />

<sub>Built with <a href="https://github.com/Gh0st2222/wired-github-profile">wired-github-profile</a>.</sub>

</div>
'''


def fetch_live_stats() -> dict | None:
    stats_token = os.environ.get("GH_STATS_TOKEN", "").strip()
    github_token = os.environ.get("GITHUB_TOKEN", "").strip()
    token = stats_token or github_token
    if not token:
        return None
    include_private = bool(stats_token)
    raw = up.graphql_request(
        up.GRAPHQL_QUERY,
        {"login": P("github_username"), "includeViewer": include_private},
        token,
    )
    return up.compute_stats(raw, include_private=include_private, mode="commit-weighted")


def main() -> int:
    stats = fetch_live_stats()
    if stats:
        print(
            f"Fetched live GitHub stats: {stats['mode_label']}, "
            f"{len(stats['languages'])} languages, {stats['repos_scanned']} repos, "
            f"{stats['total_contribs']} contribs (1y)"
        )
    else:
        print("WARNING: No token provided; generating empty stats until the profile workflow runs.")

    for name, theme in THEMES.items():
        tdir = ROOT / name
        assets = tdir / "assets"
        scripts = tdir / "scripts"
        wf_dir = tdir / ".github" / "workflows"
        assets.mkdir(parents=True, exist_ok=True)
        scripts.mkdir(parents=True, exist_ok=True)
        wf_dir.mkdir(parents=True, exist_ok=True)

        # Write theme.json (single source of truth for updater + workflow)
        (tdir / "theme.json").write_text(json.dumps(theme, indent=2) + "\n", encoding="utf-8")

        theme_stats = dict(stats) if stats else up.empty_stats(P("github_username"))
        up.include_featured_projects(theme_stats, PROFILE, theme)

        # Write upgraded SVGs
        (assets / "header.svg").write_text(render_header(theme), encoding="utf-8")
        (assets / "terminal.svg").write_text(render_terminal(theme, theme_stats), encoding="utf-8")
        (assets / "divider.svg").write_text(render_divider(theme), encoding="utf-8")
        (assets / "cards.svg").write_text(render_cards(theme), encoding="utf-8")
        (assets / "about.svg").write_text(render_about(theme), encoding="utf-8")
        (assets / "footer.svg").write_text(render_footer(theme), encoding="utf-8")

        up.write_all_svgs(tdir, theme_stats, theme)
        shutil.copy2(ROOT / "profile.json", tdir / "profile.json")

        # Copy pure-stdlib auto-updater & universal GitHub Actions workflow
        shutil.copy2(ROOT / "update_profile.py", scripts / "update_profile.py")
        (wf_dir / "update-profile.yml").write_text(WORKFLOW_YML, encoding="utf-8")

        # Remove obsolete root snake.yml inside theme folder if present (replaced by .github/workflows/update-profile.yml)
        old_snake = tdir / "snake.yml"
        if old_snake.exists():
            old_snake.unlink()

        # Write updated README.md
        (tdir / "README.md").write_text(render_readme(theme), encoding="utf-8")
        print(f"  [OK] built theme: {name}")

    print("All 6 themed profile kits built successfully!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
