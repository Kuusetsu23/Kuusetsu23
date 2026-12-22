#!/usr/bin/env python3
"""Auto-generate GitHub profile SVG panels from live GitHub data.

Pure Python 3 standard library (no pip packages required).
Reads palette settings from ./theme.json and writes:
  - assets/languages.svg   (commit-weighted languages across owned + contributed repos)
  - assets/telemetry.svg   (contribution metrics, streaks, weekday cadence, 52w waveform)
  - assets/oss.svg         (public open-source contributions & featured public repos)

Privacy guarantee:
  When GH_STATS_TOKEN is supplied with private repo access, private repos are
  ONLY used to compute anonymous aggregate counts (language shares, commit totals,
  calendar counts). Private repo names, descriptions, and URLs are NEVER written
  to any SVG or log output.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# Fallback colors for languages GitHub sometimes returns with null color
FALLBACK_LANG_COLORS = {
    "C++": "#f34b7d",
    "C": "#8c9bb0",
    "C#": "#9b72ff",
    "Rust": "#dea584",
    "Python": "#4b8bbe",
    "TypeScript": "#3178c6",
    "JavaScript": "#f1e05a",
    "GDScript": "#5a8ec1",
    "GDShader": "#5aa6e0",
    "GLSL": "#6998c9",
    "Java": "#d98c3a",
    "Kotlin": "#a97bff",
    "Go": "#00add8",
    "HTML": "#e34c26",
    "CSS": "#9162d9",
    "Shell": "#89e051",
    "PowerShell": "#4c8dff",
    "PLpgSQL": "#5b8ec4",
    "MDX": "#fcb32c",
    "Objective-C++": "#8080ff",
    "Luau": "#00a2ff",
    "Rhai": "#fba63b",
    "Batchfile": "#c1f12e",
    "Standard ML": "#dc566d",
}

FONT_STACK = (
    'ui-monospace,SFMono-Regular,Menlo,Consolas,'
    '"DejaVu Sans Mono","Liberation Mono","Courier New",monospace'
)

GRAPHQL_QUERY = """
query($login: String!, $includeViewer: Boolean!) {
  user(login: $login) {
    login
    name
    createdAt
    followers { totalCount }
    repositories(first: 50, privacy: PUBLIC, ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        nameWithOwner
        isPrivate
        isFork
        description
        stargazerCount
        forkCount
        pushedAt
        primaryLanguage { name color }
        defaultBranchRef {
          target {
            ... on Commit { history(first: 1) { totalCount } }
          }
        }
        languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    repositoriesContributedTo(first: 50, contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY], privacy: PUBLIC) {
      totalCount
      nodes {
        name
        nameWithOwner
        isPrivate
        description
        stargazerCount
        forkCount
        primaryLanguage { name color }
        languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            weekday
          }
        }
      }
      commitContributionsByRepository(maxRepositories: 50) {
        repository {
          nameWithOwner
          isPrivate
          isFork
          stargazerCount
          description
          primaryLanguage { name color }
          languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
            edges { size node { name color } }
          }
        }
        contributions { totalCount }
      }
      pullRequestContributionsByRepository(maxRepositories: 50) {
        repository {
          nameWithOwner
          isPrivate
          isFork
          stargazerCount
          description
          primaryLanguage { name color }
          languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
            edges { size node { name color } }
          }
        }
        contributions { totalCount }
      }
    }
  }
  viewer @include(if: $includeViewer) {
    login
    repositories(first: 100, ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER]) {
      totalCount
      nodes {
        isPrivate
        isFork
        defaultBranchRef {
          target {
            ... on Commit { history(first: 1) { totalCount } }
          }
        }
        languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def clamp(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, val))


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"


def boost_color(hex_color: str | None, name: str = "", min_lum: float = 0.34) -> str:
    """Ensure GitHub Linguist colors remain vivid and readable on dark CRT themes."""
    if name in FALLBACK_LANG_COLORS and (not hex_color or name in {"PowerShell", "C", "C#", "GDScript", "PLpgSQL"}):
        hex_color = FALLBACK_LANG_COLORS[name]
    if not hex_color or not hex_color.startswith("#"):
        return FALLBACK_LANG_COLORS.get(name, "#9da5b4")
    r, g, b = hex_to_rgb(hex_color)
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
    if lum >= min_lum:
        return hex_color
    # Lift toward white smoothly while keeping hue intact
    t = clamp((min_lum - lum) / max(0.01, 1.0 - lum) * 1.15, 0.0, 0.75)
    nr = int(round(r + (255 - r) * t))
    ng = int(round(g + (255 - g) * t))
    nb = int(round(b + (255 - b) * t))
    return rgb_to_hex(nr, ng, nb)


def fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.0f}k"
    if n >= 1_000:
        return f"{n / 1_000:.1f}k"
    return str(n)


def truncate(text: str, max_len: int) -> str:
    text = " ".join(text.split())
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def graphql_request(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "gh0st2222-profile-updater/2.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data and not data.get("data"):
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data


def compute_stats(raw: dict[str, Any], include_private: bool, mode: str = "commit-weighted") -> dict[str, Any]:
    user = raw["data"]["user"]
    viewer = raw["data"].get("viewer") if include_private else None
    has_private_repos = False

    # Use viewer repositories when authenticated as owner (includes private repos anonymously)
    lang_scores: dict[str, float] = {}
    lang_colors: dict[str, str] = {}
    repos_scanned = 0
    seen_public_nonfork = 0

    if viewer and viewer.get("repositories", {}).get("nodes"):
        repo_nodes = viewer["repositories"]["nodes"]
        for r in repo_nodes:
            if r.get("isPrivate"):
                has_private_repos = True
            if r.get("isFork"):
                continue
            edges = (r.get("languages") or {}).get("edges") or []
            if not edges:
                continue
            repos_scanned += 1
            total_bytes = sum(e["size"] for e in edges)
            if total_bytes <= 0:
                continue
            ref = r.get("defaultBranchRef") or {}
            commits = ((ref.get("target") or {}).get("history") or {}).get("totalCount") or 1
            for e in edges:
                name = e["node"]["name"]
                color = e["node"].get("color")
                lang_colors[name] = boost_color(color, name)
                if mode == "bytes":
                    lang_scores[name] = lang_scores.get(name, 0.0) + float(e["size"])
                else:
                    lang_scores[name] = lang_scores.get(name, 0.0) + float(commits) * (float(e["size"]) / total_bytes)
    else:
        for r in (user.get("repositories") or {}).get("nodes") or []:
            if r.get("isFork"):
                continue
            seen_public_nonfork += 1
            edges = (r.get("languages") or {}).get("edges") or []
            if not edges:
                continue
            repos_scanned += 1
            total_bytes = sum(e["size"] for e in edges)
            if total_bytes <= 0:
                continue
            ref = r.get("defaultBranchRef") or {}
            commits = ((ref.get("target") or {}).get("history") or {}).get("totalCount") or 1
            for e in edges:
                name = e["node"]["name"]
                color = e["node"].get("color")
                lang_colors[name] = boost_color(color, name)
                if mode == "bytes":
                    lang_scores[name] = lang_scores.get(name, 0.0) + float(e["size"])
                else:
                    lang_scores[name] = lang_scores.get(name, 0.0) + float(commits) * (float(e["size"]) / total_bytes)

    # Add public contributed-to repos (commits + PRs)
    cc = user["contributionsCollection"]
    contrib_repo_count = 0
    seen_contrib_names: set[str] = set()
    contrib_buckets = (cc.get("commitContributionsByRepository") or []) + (
        cc.get("pullRequestContributionsByRepository") or []
    )
    for item in contrib_buckets:
        repo = item.get("repository") or {}
        if repo.get("isPrivate"):
            continue
        rname = repo.get("nameWithOwner") or ""
        edges = (repo.get("languages") or {}).get("edges") or []
        if not edges:
            continue
        if rname and rname not in seen_contrib_names:
            seen_contrib_names.add(rname)
            contrib_repo_count += 1
        total_bytes = sum(e["size"] for e in edges)
        cnt = float((item.get("contributions") or {}).get("totalCount") or 0)
        if total_bytes <= 0 or cnt <= 0:
            continue
        for e in edges:
            name = e["node"]["name"]
            color = e["node"].get("color")
            lang_colors[name] = boost_color(color, name)
            if mode == "bytes":
                lang_scores[name] = lang_scores.get(name, 0.0) + float(e["size"]) * (cnt / 50.0)
            else:
                lang_scores[name] = lang_scores.get(name, 0.0) + cnt * (float(e["size"]) / total_bytes)

    repos_scanned += contrib_repo_count

    total_score = sum(lang_scores.values()) or 1.0
    languages = sorted(
        [
            {
                "name": name,
                "score": score,
                "pct": (score / total_score) * 100.0,
                "color": lang_colors.get(name, "#9da5b4"),
            }
            for name, score in lang_scores.items()
            if score > 0
        ],
        key=lambda x: x["score"],
        reverse=True,
    )

    # Contribution calendar telemetry
    weeks = cc["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    total_contribs = int(cc["contributionCalendar"]["totalContributions"])
    active_days = sum(1 for d in days if d["contributionCount"] > 0)

    peak_day_count = 0
    peak_day_date = "—"
    for d in days:
        c = int(d["contributionCount"])
        if c > peak_day_count:
            peak_day_count = c
            peak_day_date = d["date"]

    longest_streak = 0
    tmp = 0
    for d in days:
        if d["contributionCount"] > 0:
            tmp += 1
            if tmp > longest_streak:
                longest_streak = tmp
        else:
            tmp = 0

    current_streak = 0
    for idx, d in enumerate(reversed(days)):
        if idx == 0 and d["contributionCount"] == 0:
            continue
        if d["contributionCount"] > 0:
            current_streak += 1
        else:
            break

    weekday_totals = [0] * 7
    for d in days:
        wd = int(d["weekday"])
        if 0 <= wd <= 6:
            weekday_totals[wd] += int(d["contributionCount"])

    weekly_totals = [sum(int(d["contributionCount"]) for d in w["contributionDays"]) for w in weeks]

    # Featured PUBLIC open-source repos / contributions (strictly isPrivate == False)
    oss_items: list[dict[str, Any]] = []
    # Aggregate PR & commit counts per public contributed repo
    contrib_stats: dict[str, dict[str, int]] = {}
    for item in cc.get("pullRequestContributionsByRepository") or []:
        repo = item.get("repository") or {}
        if repo.get("isPrivate"):
            continue
        key = repo.get("nameWithOwner", "")
        contrib_stats.setdefault(key, {"prs": 0, "commits": 0})
        contrib_stats[key]["prs"] += int((item.get("contributions") or {}).get("totalCount") or 0)
    for item in cc.get("commitContributionsByRepository") or []:
        repo = item.get("repository") or {}
        if repo.get("isPrivate"):
            continue
        key = repo.get("nameWithOwner", "")
        contrib_stats.setdefault(key, {"prs": 0, "commits": 0})
        contrib_stats[key]["commits"] += int((item.get("contributions") or {}).get("totalCount") or 0)

    seen_oss: set[str] = set()
    # First priority: external open-source repos contributed to
    ext_repos = sorted(
        [r for r in (user.get("repositoriesContributedTo") or {}).get("nodes") or [] if not r.get("isPrivate")],
        key=lambda r: (r.get("stargazerCount", 0), contrib_stats.get(r.get("nameWithOwner", ""), {}).get("prs", 0)),
        reverse=True,
    )
    for r in ext_repos:
        nwo = r.get("nameWithOwner", "")
        if not nwo or nwo.lower() == f"{user['login']}/{user['login']}".lower():
            continue
        seen_oss.add(nwo)
        st = contrib_stats.get(nwo, {"prs": 0, "commits": 0})
        pl = r.get("primaryLanguage") or {}
        parts = []
        if st["prs"] > 0:
            parts.append(f"{st['prs']} PR{'s' if st['prs'] != 1 else ''}")
        if st["commits"] > 0:
            parts.append(f"{st['commits']} commit{'s' if st['commits'] != 1 else ''}")
        oss_items.append(
            {
                "name": nwo,
                "desc": r.get("description") or "Open-source contribution",
                "stars": int(r.get("stargazerCount") or 0),
                "lang": pl.get("name") or "CODE",
                "lang_color": boost_color(pl.get("color"), pl.get("name") or ""),
                "meta": " · ".join(parts) if parts else "CONTRIBUTOR",
                "tag": "CONTRIB",
            }
        )

    # Second priority: owned public non-fork repos (excluding profile README repo)
    own_repos = [
        r
        for r in (user.get("repositories") or {}).get("nodes") or []
        if not r.get("isPrivate")
        and not r.get("isFork")
        and r.get("name", "").lower() != user["login"].lower()
    ]
    own_repos.sort(key=lambda r: (r.get("stargazerCount", 0), r.get("pushedAt") or ""), reverse=True)
    for r in own_repos:
        nwo = r.get("nameWithOwner") or f"{user['login']}/{r['name']}"
        if nwo in seen_oss:
            continue
        seen_oss.add(nwo)
        pl = r.get("primaryLanguage") or {}
        oss_items.append(
            {
                "name": nwo,
                "desc": r.get("description") or "Public repository",
                "stars": int(r.get("stargazerCount") or 0),
                "lang": pl.get("name") or "PUBLIC",
                "lang_color": boost_color(pl.get("color"), pl.get("name") or "") if pl.get("name") else "",
                "meta": f"UPDATED {(r.get('pushedAt') or '')[:10]}" if r.get("pushedAt") else "ACTIVE",
                "tag": "OWNER",
            }
        )

    today_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    return {
        "login": user["login"],
        "name": user.get("name") or user["login"],
        "created_year": (user.get("createdAt") or "2018")[:4],
        "followers": int((user.get("followers") or {}).get("totalCount") or 0),
        "mode_label": "PUB + PRIV" if has_private_repos else "PUBLIC ONLY",
        "weight_label": "BYTES" if mode == "bytes" else "COMMIT-WEIGHTED",
        "repos_scanned": repos_scanned,
        "languages": languages,
        "total_contribs": total_contribs,
        "public_commits": int(cc.get("totalCommitContributions") or 0),
        "prs": int(cc.get("totalPullRequestContributions") or 0),
        "issues": int(cc.get("totalIssueContributions") or 0),
        "reviews": int(cc.get("totalPullRequestReviewContributions") or 0),
        "private_contribs": int(cc.get("restrictedContributionsCount") or 0),
        "active_days": active_days,
        "total_days": len(days),
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "peak_day_count": peak_day_count,
        "peak_day_date": peak_day_date,
        "weekday_totals": weekday_totals,
        "weekly_totals": weekly_totals,
        "oss": oss_items[:3],
        "updated_at": today_utc,
    }


def empty_stats(login: str) -> dict[str, Any]:
    return {
        "login": login,
        "mode_label": "PUBLIC ONLY",
        "weight_label": "COMMIT-WEIGHTED",
        "repos_scanned": 0,
        "languages": [],
        "total_contribs": 0,
        "public_commits": 0,
        "prs": 0,
        "issues": 0,
        "private_contribs": 0,
        "active_days": 0,
        "current_streak": 0,
        "longest_streak": 0,
        "peak_day_count": 0,
        "peak_day_date": "N/A",
        "weekday_totals": [0] * 7,
        "weekly_totals": [0] * 52,
        "oss": [],
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "sync_pending": True,
    }


def include_featured_projects(
    stats: dict[str, Any], profile: dict[str, Any], theme: dict[str, str]
) -> None:
    projects = profile.get("featured_projects") or []
    if not isinstance(projects, list):
        raise ValueError("profile.json featured_projects must be a list")

    featured = []
    for project in projects:
        if not isinstance(project, dict) or not project.get("name") or not project.get("url"):
            raise ValueError("Each featured project needs name and url fields")
        featured.append(
            {
                "name": str(project["name"]),
                "desc": str(project.get("description") or "Featured project"),
                "stars": 0,
                "lang": "FEATURED",
                "lang_color": theme["accent"],
                "meta": "FEATURED",
                "tag": "FEATURED",
            }
        )

    featured_names = {item["name"].casefold() for item in featured}
    remaining = [
        item for item in (stats.get("oss") or [])
        if item["name"].casefold() not in featured_names
    ]
    stats["oss"] = (featured + remaining)[:3]


def render_languages_svg(stats: dict[str, Any], theme: dict[str, str]) -> str:
    bg = theme["card_bg"]
    bg_alt = theme["bar_bg"]
    border = theme["border"]
    accent = theme["accent"]
    accent2 = theme["accent2"]
    text = theme["text"]
    text_hi = theme["text_hi"]
    muted = theme["muted"]
    track = theme["track"]
    glow_color = theme["accent"]

    langs = stats["languages"]
    top = langs[:8]
    others = langs[8:]
    total_lang_count = len(langs)

    # Bar rows on the left
    rows_svg = []
    bar_x = 222
    bar_w = 294
    bar_h = 12
    for idx, lang in enumerate(top):
        y = 88 + idx * 30
        pct = lang["pct"]
        fill_w = max(5.0, (pct / max(top[0]["pct"], 1.0)) * bar_w) if top else 0
        col = lang["color"]
        name_txt = truncate(lang["name"], 15)
        pct_txt = f"{pct:4.1f}%"
        scan_dur = f"{3.4 + idx * 0.25:.2f}s"
        scan_begin = f"{idx * 0.18:.2f}s"
        rows_svg.append(
            f'<text x="28" y="{y}" font-size="12" fill="{muted}">[{idx + 1:02d}]</text>'
            f'<circle cx="70" cy="{y - 4}" r="4.5" fill="{col}"/>'
            f'<text x="84" y="{y}" font-size="14" font-weight="700" fill="{text_hi}">{esc(name_txt)}</text>'
            f'<rect x="{bar_x}" y="{y - 10}" width="{bar_w}" height="{bar_h}" rx="2" fill="{track}" clip-path="url(#seg)"/>'
            f'<rect x="{bar_x}" y="{y - 10}" width="{fill_w:.1f}" height="{bar_h}" rx="2" fill="{col}" clip-path="url(#seg)"/>'
            f'<rect x="{bar_x}" y="{y - 10}" width="{fill_w:.1f}" height="2.2" fill="#ffffff" fill-opacity="0.30" clip-path="url(#seg)"/>'
            f'<rect x="{bar_x}" y="{y - 10}" width="26" height="{bar_h}" fill="#ffffff" fill-opacity="0.22" clip-path="url(#bclip{idx})">'
            f'<animate attributeName="x" from="{bar_x - 30}" to="{bar_x + fill_w + 10:.1f}" dur="{scan_dur}" begin="{scan_begin}" repeatCount="indefinite"/>'
            f'</rect>'
            f'<text x="588" y="{y}" text-anchor="end" font-size="13" font-weight="700" fill="{text}">{esc(pct_txt)}</text>'
        )

    bar_clips = "".join(
        f'<clipPath id="bclip{idx}"><rect x="{bar_x}" y="{88 + idx * 30 - 10}" '
        f'width="{max(5.0, (lang["pct"] / max(top[0]["pct"], 1.0)) * bar_w):.1f}" height="{bar_h}"/></clipPath>'
        for idx, lang in enumerate(top)
    )

    if not top:
        rows_svg.append(
            f'<text x="28" y="180" font-size="14" fill="{muted}">No public language data detected yet. '
            f'Run the profile workflow to sync GitHub data.</text>'
        )

    # Extra languages chip line (friendly count suffix when overflowing)
    other_names = [l["name"].replace("Objective-C++", "Obj-C++") for l in others]
    if not other_names:
        other_str = "all detected languages shown above"
    elif len(other_names) <= 7:
        other_str = " · ".join(other_names)
    else:
        shown = other_names[:7]
        extra_n = len(other_names) - len(shown)
        other_str = " · ".join(shown) + f" · +{extra_n} more"

    # Right column donut chart (top 6 + other) — final resting state visible on frame 0
    cx, cy, r = 805, 162, 64
    circ = 2 * math.pi * r
    donut_slices = []
    dna_rects = []
    dna_x = 644
    dna_w = 322
    donut_items = list(langs[:6])
    rem_pct = max(0.0, 100.0 - sum(x["pct"] for x in donut_items))
    if rem_pct > 0.2:
        donut_items.append({"name": "Other", "pct": rem_pct, "color": muted})

    offset = 0.0
    cur_dna_x = float(dna_x)
    for i, item in enumerate(donut_items):
        seg_len = max(0.0, (item["pct"] / 100.0) * circ)
        dash_len = max(1.5, seg_len - 2.2) if seg_len > 2.8 else seg_len
        gap_len = circ - dash_len
        col = item["color"]
        donut_slices.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="18" '
            f'stroke-dasharray="{dash_len:.2f} {gap_len:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})"/>'
        )
        offset += seg_len

        sw = (item["pct"] / 100.0) * dna_w
        if i == len(donut_items) - 1:
            sw = (dna_x + dna_w) - cur_dna_x
        if sw > 0.5:
            dna_rects.append(
                f'<rect x="{cur_dna_x:.1f}" y="256" width="{max(0.5, sw - 1.5):.1f}" height="8" fill="{col}"/>'
            )
            cur_dna_x += sw

    # Segment mask for bars (subtle LED divisions every 14px)
    seg_rects = "".join(
        f'<rect x="{bar_x + k * 14}" y="60" width="11.5" height="270"/>' for k in range(22)
    )

    # Top language short label in ring center
    center_num = str(total_lang_count)
    center_lbl = "LANGS" if total_lang_count != 1 else "LANG"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 384" width="1000" height="384" role="img" aria-label="Programming languages used by {esc(stats['login'])}, automatically gathered from GitHub contributions">
<defs>
  <linearGradient id="lbg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{bg}"/>
    <stop offset="1" stop-color="{bg_alt}"/>
  </linearGradient>
  <clipPath id="seg">{seg_rects}</clipPath>
  {bar_clips}
  <clipPath id="dnaClip"><rect x="{dna_x}" y="256" width="{dna_w}" height="8" rx="3"/></clipPath>
  <filter id="lglow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="2.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <pattern id="lscan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".22"/></pattern>
</defs>
<style>text{{font-family:{FONT_STACK}}}</style>
<polygon points="16,0 1000,0 1000,368 984,384 0,384 0,16" fill="url(#lbg)" stroke="{border}" stroke-width="1.5" stroke-opacity="0.85">
  <animate attributeName="stroke-opacity" values="0.5;0.95;0.5" dur="4.6s" repeatCount="indefinite"/>
</polygon>
<polygon points="16,0 1000,0 1000,368 984,384 0,384 0,16" fill="url(#lscan)"/>

<text x="28" y="38" font-size="14" letter-spacing="4" font-weight="700" fill="{accent}">// LANGUAGE MATRIX</text>
<text x="588" y="38" text-anchor="end" font-size="11" letter-spacing="2" fill="{muted}">{esc(stats['weight_label'])}</text>
<circle cx="816" cy="34" r="3.8" fill="{glow_color}" filter="url(#lglow)">
  <animate attributeName="opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/>
</circle>
<text x="828" y="38" font-size="11" letter-spacing="2" fill="{accent2}">AUTO-SYNC: 12H</text>
<line x1="28" y1="54" x2="972" y2="54" stroke="{muted}" stroke-opacity=".35"/>

{''.join(rows_svg)}

<line x1="28" y1="322" x2="588" y2="322" stroke="{muted}" stroke-opacity=".25"/>
<text x="28" y="352" font-size="11" letter-spacing="1" fill="{accent2}">+ ALSO:</text>
<text x="88" y="352" font-size="11.5" fill="{muted}">{esc(other_str)}</text>

<line x1="616" y1="70" x2="616" y2="360" stroke="{muted}" stroke-opacity=".28" stroke-dasharray="3 5"/>

<text x="805" y="80" text-anchor="middle" font-size="11" letter-spacing="3" fill="{muted}">DISTRIBUTION</text>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{track}" stroke-width="18"/>
{''.join(donut_slices)}
<circle cx="{cx}" cy="{cy}" r="48" fill="none" stroke="{accent}" stroke-opacity=".42" stroke-dasharray="3 6">
  <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="42s" repeatCount="indefinite"/>
</circle>
<text x="{cx}" y="{cy + 7}" text-anchor="middle" font-size="30" font-weight="800" fill="{text_hi}">{esc(center_num)}</text>
<text x="{cx}" y="{cy + 24}" text-anchor="middle" font-size="10" letter-spacing="3" fill="{accent2}">{center_lbl}</text>

<g clip-path="url(#dnaClip)">
  <rect x="{dna_x}" y="256" width="{dna_w}" height="8" fill="{track}"/>
  {''.join(dna_rects)}
</g>

<text x="644" y="294" font-size="12" fill="{muted}">SCOPE</text>
<text x="966" y="294" text-anchor="end" font-size="12" font-weight="700" fill="{text_hi}">{esc(stats['mode_label'])}</text>
<text x="644" y="320" font-size="12" fill="{muted}">SCANNED</text>
<text x="966" y="320" text-anchor="end" font-size="12" font-weight="700" fill="{accent2}">{stats['repos_scanned']} repos</text>
<text x="644" y="346" font-size="12" fill="{muted}">LAST SYNC</text>
<text x="966" y="346" text-anchor="end" font-size="12" font-weight="700" fill="{text}">{esc(stats['updated_at'])} UTC</text>

<path d="M960 372h24" stroke="{accent2}" stroke-width="2" stroke-opacity=".75"/>
<path d="M14 26V14h12" fill="none" stroke="{accent}" stroke-width="1.5" stroke-opacity=".7"/>
</svg>'''


def render_telemetry_svg(stats: dict[str, Any], theme: dict[str, str]) -> str:
    bg = theme["card_bg"]
    bg_alt = theme["bar_bg"]
    border = theme["border"]
    accent = theme["accent"]
    accent2 = theme["accent2"]
    text = theme["text"]
    text_hi = theme["text_hi"]
    muted = theme["muted"]
    track = theme["track"]
    sync_status = "PENDING" if stats.get("sync_pending") else "LIVE"

    # 2x2 stat cards
    cards = [
        (28, 72, "TOTAL (1Y)", str(stats["total_contribs"]), f"{stats['active_days']} active days", accent),
        (192, 72, "CUR STREAK", f"{stats['current_streak']}d", "live window", accent2),
        (28, 154, "MAX STREAK", f"{stats['longest_streak']}d", "best run (1y)", text_hi),
        (192, 154, "PEAK DAY", str(stats["peak_day_count"]), stats["peak_day_date"], accent),
    ]
    cards_svg = []
    for x, y, lbl, val, sub, val_col in cards:
        cards_svg.append(
            f'<rect x="{x}" y="{y}" width="152" height="70" rx="6" fill="{track}" fill-opacity="0.55" stroke="{border}" stroke-opacity="0.45"/>'
            f'<text x="{x + 14}" y="{y + 21}" font-size="10.5" letter-spacing="1.5" fill="{muted}">{esc(lbl)}</text>'
            f'<text x="{x + 14}" y="{y + 49}" font-size="25" font-weight="800" fill="{val_col}">{esc(val)}</text>'
            f'<text x="{x + 14}" y="{y + 62}" font-size="9.5" fill="{muted}">{esc(sub)}</text>'
        )

    breakdown = (
        f"COMMITS {stats['public_commits']}  ·  PRs {stats['prs']}  ·  "
        f"ISSUES {stats['issues']}"
    )
    if stats["private_contribs"] > 0:
        breakdown += f"  ·  PRIV {stats['private_contribs']}"

    # Weekday cadence histogram
    wd_names = ["S", "M", "T", "W", "T", "F", "S"]
    wd_full = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
    wd_vals = stats["weekday_totals"]
    wd_max = max(wd_vals) if any(wd_vals) else 1
    peak_idx = wd_vals.index(wd_max) if any(wd_vals) else 0
    bars_svg = []
    bar_bottom = 224
    bar_max_h = 108
    for i, val in enumerate(wd_vals):
        bx = 392 + i * 38
        bh = max(4.0, (val / wd_max) * bar_max_h) if val > 0 else 4.0
        by = bar_bottom - bh
        is_peak = i == peak_idx and val > 0
        col = accent if is_peak else accent2
        op = "1.0" if is_peak else "0.55"
        flt = ' filter="url(#tglow)"' if is_peak else ""
        bars_svg.append(
            f'<rect x="{bx}" y="{bar_bottom - bar_max_h}" width="22" height="{bar_max_h}" rx="3" fill="{track}" fill-opacity="0.45"/>'
            f'<rect x="{bx}" y="{by:.1f}" width="22" height="{bh:.1f}" rx="3" fill="{col}" fill-opacity="{op}"{flt}>'
            + (
                f'<animate attributeName="fill-opacity" values="0.72;1.0;0.72" dur="2.2s" repeatCount="indefinite"/>'
                if is_peak
                else ""
            )
            + f'</rect>'
            f'<text x="{bx + 11}" y="{by - 6:.1f}" text-anchor="middle" font-size="9.5" fill="{text if is_peak else muted}">{val if val > 0 else ""}</text>'
            f'<text x="{bx + 11}" y="242" text-anchor="middle" font-size="11" font-weight="{"700" if is_peak else "400"}" fill="{accent if is_peak else muted}">{wd_names[i]}</text>'
        )

    # 52-week waveform sparkline
    weekly = stats["weekly_totals"][-52:] or [0] * 52
    wk_max = max(weekly) if any(weekly) else 1
    wx0, wx1 = 696.0, 970.0
    wy_top, wy_bot = 108.0, 224.0
    step_x = (wx1 - wx0) / max(1, len(weekly) - 1)
    pts = []
    peak_pt = (wx0, wy_bot)
    peak_wk = -1
    for i, v in enumerate(weekly):
        px = wx0 + i * step_x
        py = wy_bot - (v / wk_max) * (wy_bot - wy_top)
        pts.append((px, py))
        if v >= peak_wk:
            peak_wk = v
            peak_pt = (px, py)
    line_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area_d = f"M{wx0:.1f},{wy_bot:.1f} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{wx1:.1f},{wy_bot:.1f} Z"

    # Dashed guide lines
    guides = []
    for gfrac in (0.25, 0.5, 0.75, 1.0):
        gy = wy_bot - gfrac * (wy_bot - wy_top)
        guides.append(f'<line x1="{wx0:.0f}" y1="{gy:.1f}" x2="{wx1:.0f}" y2="{gy:.1f}" stroke="{muted}" stroke-opacity="0.16" stroke-dasharray="2 4"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 280" width="1000" height="280" role="img" aria-label="Contribution telemetry: {stats['total_contribs']} contributions in the past year, longest streak {stats['longest_streak']} days">
<defs>
  <linearGradient id="tbg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{bg}"/>
    <stop offset="1" stop-color="{bg_alt}"/>
  </linearGradient>
  <linearGradient id="waveFill" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{accent}" stop-opacity="0.40"/>
    <stop offset="1" stop-color="{accent}" stop-opacity="0.02"/>
  </linearGradient>
  <filter id="tglow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="2.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <pattern id="tscan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".22"/></pattern>
</defs>
<style>text{{font-family:{FONT_STACK}}}</style>
<polygon points="16,0 1000,0 1000,264 984,280 0,280 0,16" fill="url(#tbg)" stroke="{border}" stroke-width="1.5" stroke-opacity="0.85">
  <animate attributeName="stroke-opacity" values="0.5;0.95;0.5" dur="4.8s" repeatCount="indefinite"/>
</polygon>
<polygon points="16,0 1000,0 1000,264 984,280 0,280 0,16" fill="url(#tscan)"/>

<text x="28" y="38" font-size="14" letter-spacing="4" font-weight="700" fill="{accent}">// SIGNAL TELEMETRY</text>
<text x="860" y="38" text-anchor="end" font-size="11" letter-spacing="2" fill="{muted}">WINDOW: 365D</text>
<circle cx="892" cy="34" r="3.8" fill="{accent}" filter="url(#tglow)">
  <animate attributeName="opacity" values="1;0.2;1" dur="1.4s" repeatCount="indefinite"/>
</circle>
<text x="904" y="38" font-size="11" letter-spacing="2" fill="{accent2}">{sync_status}</text>
<line x1="28" y1="54" x2="972" y2="54" stroke="{muted}" stroke-opacity=".35"/>

{''.join(cards_svg)}
<text x="28" y="253" font-size="10.5" fill="{muted}" xml:space="preserve">{esc(breakdown)}</text>

<line x1="366" y1="70" x2="366" y2="254" stroke="{muted}" stroke-opacity=".28" stroke-dasharray="3 5"/>

<text x="392" y="84" font-size="11" letter-spacing="2" fill="{muted}">CADENCE</text>
<text x="646" y="84" text-anchor="end" font-size="11" letter-spacing="1.5" fill="{accent2}">PEAK: {wd_full[peak_idx]}</text>
{''.join(bars_svg)}

<line x1="674" y1="70" x2="674" y2="254" stroke="{muted}" stroke-opacity=".28" stroke-dasharray="3 5"/>

<text x="696" y="84" font-size="11" letter-spacing="2" fill="{muted}">52W WAVEFORM</text>
<text x="970" y="84" text-anchor="end" font-size="11" letter-spacing="1.5" fill="{accent2}">MAX: {peak_wk}/W</text>
{''.join(guides)}
<line x1="{wx0:.0f}" y1="{wy_bot:.1f}" x2="{wx1:.0f}" y2="{wy_bot:.1f}" stroke="{muted}" stroke-opacity=".35"/>
<path d="{area_d}" fill="url(#waveFill)"/>
<path d="{line_d}" fill="none" stroke="{accent}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" filter="url(#tglow)"/>
<path d="{line_d}" pathLength="1000" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-opacity="0.85" stroke-dasharray="70 1000" stroke-linecap="round">
  <animate attributeName="stroke-dashoffset" from="70" to="-1000" dur="4.2s" repeatCount="indefinite"/>
</path>
<circle cx="{peak_pt[0]:.1f}" cy="{peak_pt[1]:.1f}" r="4" fill="{accent}" filter="url(#tglow)">
  <animate attributeName="r" values="3.5;6;3.5" dur="1.8s" repeatCount="indefinite"/>
</circle>
<text x="696" y="242" font-size="10" fill="{muted}">1Y AGO</text>
<text x="970" y="242" text-anchor="end" font-size="10" fill="{muted}">NOW</text>

<path d="M960 268h24" stroke="{accent2}" stroke-width="2" stroke-opacity=".75"/>
<path d="M14 26V14h12" fill="none" stroke="{accent}" stroke-width="1.5" stroke-opacity=".7"/>
</svg>'''


def render_oss_svg(stats: dict[str, Any], theme: dict[str, str]) -> str:
    bg = theme["card_bg"]
    bg_alt = theme["bar_bg"]
    border = theme["border"]
    accent = theme["accent"]
    accent2 = theme["accent2"]
    text = theme["text"]
    text_hi = theme["text_hi"]
    muted = theme["muted"]
    track = theme["track"]

    items = stats.get("oss") or []
    card_w = 304
    gap = 16
    start_x = 28
    cards_svg = []
    for i, item in enumerate(items[:3]):
        x = start_x + i * (card_w + gap)
        y = 70
        lcol = item["lang_color"] or accent2
        tag_col = accent if item["tag"] == "CONTRIB" else accent2
        stars_str = f"★ {fmt_num(item['stars'])}" if item["stars"] > 0 else "PUBLIC"
        cards_svg.append(
            f'<g transform="translate({x} {y})">'
            f'<polygon points="10,0 {card_w},0 {card_w},86 {card_w - 10},96 0,96 0,10" '
            f'fill="{track}" fill-opacity="0.55" stroke="{border}" stroke-opacity="0.55"/>'
            f'<text x="14" y="24" font-size="10" letter-spacing="2" font-weight="700" fill="{tag_col}">[{esc(item["tag"])}]</text>'
            f'<text x="{card_w - 14}" y="24" text-anchor="end" font-size="10.5" font-weight="700" fill="{text}">{esc(stars_str)}</text>'
            f'<text x="14" y="47" font-size="14" font-weight="800" fill="{text_hi}">{esc(truncate(item["name"], 26))}</text>'
            f'<text x="14" y="65" font-size="10" fill="{muted}">{esc(truncate(item["desc"], 43))}</text>'
            f'<circle cx="19" cy="81" r="3.8" fill="{lcol}"/>'
            f'<text x="29" y="85" font-size="10.5" fill="{text}">{esc(item["lang"])}</text>'
            f'<text x="{card_w - 14}" y="85" text-anchor="end" font-size="10.5" fill="{muted}">{esc(truncate(item["meta"], 20))}</text>'
            f'</g>'
        )

    if not cards_svg:
        cards_svg.append(
            f'<text x="500" y="122" text-anchor="middle" font-size="13" fill="{muted}">'
            f'Public repositories and open-source contributions sync automatically.</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 188" width="1000" height="188" role="img" aria-label="Featured public repositories and open-source contributions">
<defs>
  <linearGradient id="obg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{bg}"/>
    <stop offset="1" stop-color="{bg_alt}"/>
  </linearGradient>
  <pattern id="oscan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".22"/></pattern>
</defs>
<style>text{{font-family:{FONT_STACK}}}</style>
<polygon points="16,0 1000,0 1000,172 984,188 0,188 0,16" fill="url(#obg)" stroke="{border}" stroke-width="1.5" stroke-opacity="0.85">
  <animate attributeName="stroke-opacity" values="0.5;0.95;0.5" dur="5s" repeatCount="indefinite"/>
</polygon>
<polygon points="16,0 1000,0 1000,172 984,188 0,188 0,16" fill="url(#oscan)"/>

<text x="28" y="38" font-size="14" letter-spacing="4" font-weight="700" fill="{accent}">// OPEN-SOURCE SIGNAL</text>
<text x="972" y="38" text-anchor="end" font-size="11" letter-spacing="2" fill="{muted}">PUBLIC REPOS &amp; PRs ONLY</text>
<line x1="28" y1="54" x2="972" y2="54" stroke="{muted}" stroke-opacity=".35"/>

{''.join(cards_svg)}

<path d="M960 176h24" stroke="{accent2}" stroke-width="2" stroke-opacity=".75"/>
<path d="M14 26V14h12" fill="none" stroke="{accent}" stroke-width="1.5" stroke-opacity=".7"/>
</svg>'''


def write_all_svgs(base_dir: Path, stats: dict[str, Any], theme: dict[str, str]) -> None:
    assets_dir = base_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    (assets_dir / "languages.svg").write_text(render_languages_svg(stats, theme), encoding="utf-8")
    (assets_dir / "telemetry.svg").write_text(render_telemetry_svg(stats, theme), encoding="utf-8")
    (assets_dir / "oss.svg").write_text(render_oss_svg(stats, theme), encoding="utf-8")


def main() -> int:
    root = Path(os.environ.get("PROFILE_ROOT", Path(__file__).resolve().parent.parent))
    theme_path = root / "theme.json"
    if not theme_path.exists():
        print(f"ERROR: theme.json not found at {theme_path}", file=sys.stderr)
        return 1
    theme = json.loads(theme_path.read_text(encoding="utf-8"))

    login = os.environ.get("GITHUB_USERNAME") or os.environ.get("GITHUB_REPOSITORY_OWNER")
    if not login:
        print("ERROR: set GITHUB_USERNAME (or run inside GitHub Actions).", file=sys.stderr)
        return 1
    stats_token = os.environ.get("GH_STATS_TOKEN", "").strip()
    github_token = os.environ.get("GITHUB_TOKEN", "").strip()
    token = stats_token or github_token
    if not token:
        print("ERROR: Neither GH_STATS_TOKEN nor GITHUB_TOKEN is set.", file=sys.stderr)
        return 1

    include_private = bool(stats_token)
    mode = os.environ.get("LANG_MODE", "commit-weighted").strip().lower()
    if mode not in {"commit-weighted", "bytes"}:
        mode = "commit-weighted"

    try:
        raw = graphql_request(GRAPHQL_QUERY, {"login": login, "includeViewer": include_private}, token)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"ERROR: GitHub API HTTP {e.code}: {body[:400]}", file=sys.stderr)
        return 1

    stats = compute_stats(raw, include_private=include_private, mode=mode)
    profile_path = root / "profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8")) if profile_path.exists() else {}
    include_featured_projects(stats, profile, theme)
    # Safeguard: never downgrade a pre-seeded PUB + PRIV language matrix to public-only
    # when running without GH_STATS_TOKEN (still refresh telemetry & OSS cards).
    assets_dir = root / "assets"
    lang_svg_path = assets_dir / "languages.svg"
    existing_has_priv = (
        lang_svg_path.exists()
        and "PUB + PRIV" in lang_svg_path.read_text(encoding="utf-8", errors="ignore")
    )
    keep_existing_langs = (
        (not stats["languages"] and lang_svg_path.exists())
        or (not include_private and existing_has_priv)
    )
    if keep_existing_langs:
        reason = (
            "existing languages.svg includes private stats and GH_STATS_TOKEN is not set"
            if (not include_private and existing_has_priv)
            else "no public languages found"
        )
        print(f"INFO: Keeping existing assets/languages.svg ({reason}).")
        (assets_dir / "telemetry.svg").write_text(render_telemetry_svg(stats, theme), encoding="utf-8")
        (assets_dir / "oss.svg").write_text(render_oss_svg(stats, theme), encoding="utf-8")
    else:
        write_all_svgs(root, stats, theme)

    print(
        f"Updated profile SVGs for {stats['login']} "
        f"(mode={stats['mode_label']}, weight={stats['weight_label']}, "
        f"langs={len(stats['languages'])}, repos={stats['repos_scanned']}, "
        f"contribs={stats['total_contribs']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
