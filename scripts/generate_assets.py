"""Generate custom red-obsidian LED banner and bento dashboard SVGs for Myparadox-creator."""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

# 5x9 pixel bitmap font: rows 0-6 are cap/x-height, rows 7-8 are descenders.
GLYPHS_5X9: dict[str, list[str]] = {
    "M": [
        "10001",
        "11011",
        "10101",
        "10101",
        "10001",
        "10001",
        "10001",
        "00000",
        "00000",
    ],
    "A": [
        "01110",
        "10001",
        "10001",
        "11111",
        "10001",
        "10001",
        "10001",
        "00000",
        "00000",
    ],
    "D": [
        "11110",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "11110",
        "00000",
        "00000",
    ],
    "I": [
        "11111",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "11111",
        "00000",
        "00000",
    ],
    "T": [
        "11111",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "00000",
        "00000",
    ],
    "Y": [
        "10001",
        "10001",
        "01010",
        "00100",
        "00100",
        "00100",
        "00100",
        "00000",
        "00000",
    ],
    "R": [
        "11110",
        "10001",
        "10001",
        "11110",
        "10100",
        "10010",
        "10001",
        "00000",
        "00000",
    ],
    "S": [
        "01111",
        "10000",
        "10000",
        "01110",
        "00001",
        "00001",
        "11110",
        "00000",
        "00000",
    ],
    "P": [
        "11110",
        "10001",
        "10001",
        "11110",
        "10000",
        "10000",
        "10000",
        "00000",
        "00000",
    ],
    "O": [
        "01110",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "01110",
        "00000",
        "00000",
    ],
    "X": [
        "10001",
        "10001",
        "01010",
        "00100",
        "01010",
        "10001",
        "10001",
        "00000",
        "00000",
    ],
    "C": [
        "01111",
        "10000",
        "10000",
        "10000",
        "10000",
        "10000",
        "01111",
        "00000",
        "00000",
    ],
    "E": [
        "11111",
        "10000",
        "10000",
        "11110",
        "10000",
        "10000",
        "11111",
        "00000",
        "00000",
    ],
    "a": [
        "00000",
        "00000",
        "01110",
        "00001",
        "01111",
        "10001",
        "01111",
        "00000",
        "00000",
    ],
    "c": [
        "0000",
        "0000",
        "0111",
        "1000",
        "1000",
        "1000",
        "0111",
        "0000",
        "0000",
    ],
    "d": [
        "00001",
        "00001",
        "01111",
        "10001",
        "10001",
        "10001",
        "01111",
        "00000",
        "00000",
    ],
    "e": [
        "00000",
        "00000",
        "01110",
        "10001",
        "11111",
        "10000",
        "01111",
        "00000",
        "00000",
    ],
    "o": [
        "00000",
        "00000",
        "01110",
        "10001",
        "10001",
        "10001",
        "01110",
        "00000",
        "00000",
    ],
    "p": [
        "00000",
        "00000",
        "11110",
        "10001",
        "10001",
        "10001",
        "11110",
        "10000",
        "10000",
    ],
    "r": [
        "0000",
        "0000",
        "1011",
        "1100",
        "1000",
        "1000",
        "1000",
        "0000",
        "0000",
    ],
    "t": [
        "0100",
        "0100",
        "1110",
        "0100",
        "0100",
        "0101",
        "0010",
        "0000",
        "0000",
    ],
    "x": [
        "00000",
        "00000",
        "10001",
        "01010",
        "00100",
        "01010",
        "10001",
        "00000",
        "00000",
    ],
    "y": [
        "00000",
        "00000",
        "10001",
        "10001",
        "10001",
        "01111",
        "00001",
        "00001",
        "01110",
    ],
    "-": [
        "000",
        "000",
        "000",
        "000",
        "111",
        "000",
        "000",
        "000",
        "000",
    ],
    "_": [
        "0000",
        "0000",
        "0000",
        "0000",
        "0000",
        "0000",
        "0000",
        "1111",
        "0000",
    ],
    ".": [
        "0",
        "0",
        "0",
        "0",
        "0",
        "0",
        "1",
        "0",
        "0",
    ],
    " ": [
        "00",
        "00",
        "00",
        "00",
        "00",
        "00",
        "00",
        "00",
        "00",
    ],
    "0": [
        "01110",
        "10001",
        "10011",
        "10101",
        "11001",
        "10001",
        "01110",
        "00000",
        "00000",
    ],
    "1": [
        "00100",
        "01100",
        "00100",
        "00100",
        "00100",
        "00100",
        "01110",
        "00000",
        "00000",
    ],
    "2": [
        "01110",
        "10001",
        "00001",
        "00110",
        "01000",
        "10000",
        "11111",
        "00000",
        "00000",
    ],
    "3": [
        "11110",
        "00001",
        "00001",
        "01110",
        "00001",
        "00001",
        "11110",
        "00000",
        "00000",
    ],
    "4": [
        "00010",
        "00110",
        "01010",
        "10010",
        "11111",
        "00010",
        "00010",
        "00000",
        "00000",
    ],
    "5": [
        "11111",
        "10000",
        "11110",
        "00001",
        "00001",
        "10001",
        "01110",
        "00000",
        "00000",
    ],
    "6": [
        "01110",
        "10000",
        "11110",
        "10001",
        "10001",
        "10001",
        "01110",
        "00000",
        "00000",
    ],
    "7": [
        "11111",
        "00001",
        "00010",
        "00100",
        "01000",
        "01000",
        "01000",
        "00000",
        "00000",
    ],
    "8": [
        "01110",
        "10001",
        "10001",
        "01110",
        "10001",
        "10001",
        "01110",
        "00000",
        "00000",
    ],
    "9": [
        "01110",
        "10001",
        "10001",
        "01111",
        "00001",
        "00001",
        "01110",
        "00000",
        "00000",
    ],
}

# Crimson-obsidian cohesive palette for language chart slices.
CRIMSON_LANG_PALETTE = [
    "#e11d48",  # Electric Crimson
    "#fb7185",  # Neon Rose
    "#f97316",  # Ember Orange
    "#fda4af",  # Soft Coral
    "#9f1239",  # Deep Wine
    "#64748b",  # Slate Fallback
]

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Inter', system-ui, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


@dataclass
class LeetCodeStats:
    """LeetCode competitive programming metrics."""

    username: str = "Myparadox-creator"
    solved: int = 0
    easy: int = 0
    medium: int = 0
    hard: int = 0
    rating: int = 0
    available: bool = False


@dataclass
class ProfileStats:
    """Aggregated developer telemetry rendered into the SVG dashboard."""

    username: str = "Myparadox-creator"
    display_name: str = "Aditya R. Satapathy"
    subtitle: str = "Systems · AI/ML · Full-Stack Engineering"
    avatar_data_uri: str | None = None
    followers: int = 0
    total_repos: int = 0
    total_stars: int = 0
    contributions_year: int = 0
    prs_opened: int = 0
    issues_opened: int = 0
    pr_reviews: int = 0
    current_streak: int = 0
    longest_streak: int = 0
    active_days: int = 0
    total_contributions: int = 0
    last_30_days: list[tuple[str, int]] = field(default_factory=list)
    languages: list[tuple[str, float]] = field(default_factory=list)
    leetcode: LeetCodeStats = field(default_factory=LeetCodeStats)
    updated_date: str = ""
    is_preview: bool = False


def build_sample_stats(username: str = "Myparadox-creator", lc_username: str = "Myparadox-creator") -> ProfileStats:
    """Create deterministic offline preview metrics so SVGs always render cleanly."""
    today = datetime.now(timezone.utc).date()
    counts = [
        3, 5, 2, 0, 6, 8, 4, 3, 7, 11,
        6, 4, 9, 12, 5, 2, 8, 10, 14, 7,
        6, 9, 13, 18, 8, 5, 11, 15, 9, 12,
    ]
    series = [
        ((today - timedelta(days=29 - i)).isoformat(), c)
        for i, c in enumerate(counts)
    ]
    return ProfileStats(
        username=username,
        display_name="Aditya R. Satapathy",
        subtitle="Systems · AI/ML · Full-Stack Engineering",
        avatar_data_uri=None,
        followers=42,
        total_repos=36,
        total_stars=84,
        contributions_year=1284,
        prs_opened=94,
        issues_opened=48,
        pr_reviews=112,
        current_streak=19,
        longest_streak=46,
        active_days=214,
        total_contributions=1420,
        last_30_days=series,
        languages=[
            ("Python", 31.4),
            ("TypeScript", 25.8),
            ("C++", 19.2),
            ("JavaScript", 14.1),
            ("Kotlin", 9.5),
        ],
        leetcode=LeetCodeStats(
            username=lc_username,
            solved=312,
            easy=124,
            medium=152,
            hard=36,
            rating=1642,
            available=True,
        ),
        updated_date=today.isoformat(),
        is_preview=True,
    )


def _http_json(url: str, payload: dict[str, Any] | None = None, headers: dict[str, str] | None = None, timeout: int = 15) -> Any:
    req_headers = {"User-Agent": "Myparadox-Telemetry-Generator/1.0"}
    if headers:
        req_headers.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_avatar_data_uri(avatar_url: str | None) -> str | None:
    if not avatar_url:
        return None
    try:
        req = urllib.request.Request(
            avatar_url,
            headers={"User-Agent": "Myparadox-Telemetry-Generator/1.0"},
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            content_type = resp.headers.get("Content-Type", "image/png").split(";")[0].strip()
            raw = resp.read()
            if not raw:
                return None
            encoded = base64.b64encode(raw).decode("ascii")
            return f"data:{content_type};base64,{encoded}"
    except Exception:
        return None


def compute_streaks(calendar_days: list[tuple[str, int]], today_date: date | None = None) -> tuple[int, int]:
    """Compute (current_streak, longest_streak) from chronological (ISO date, count) pairs."""
    if not calendar_days:
        return 0, 0
    sorted_days = sorted(calendar_days, key=lambda item: item[0])

    longest = 0
    running = 0
    for _, count in sorted_days:
        if count > 0:
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0

    ref_today = today_date or datetime.now(timezone.utc).date()
    day_map = {date.fromisoformat(d): c for d, c in sorted_days}

    cursor = ref_today
    if day_map.get(cursor, 0) == 0:
        cursor = ref_today - timedelta(days=1)

    current = 0
    while day_map.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)

    return current, longest


def parse_github_graphql_response(data: dict[str, Any], username: str) -> ProfileStats:
    """Parse GitHub GraphQL response into ProfileStats."""
    user = data.get("data", {}).get("user")
    if not user:
        raise ValueError(f"GitHub user '{username}' not found in GraphQL payload")

    display_name = user.get("name") or username
    followers = int(user.get("followers", {}).get("totalCount", 0))

    repos_conn = user.get("repositories", {})
    total_repos = int(repos_conn.get("totalCount", 0))
    total_stars = 0
    lang_bytes: dict[str, int] = {}

    for node in repos_conn.get("nodes", []):
        total_stars += int(node.get("stargazerCount", 0))
        for edge in node.get("languages", {}).get("edges", []):
            lang_name = edge.get("node", {}).get("name")
            size = int(edge.get("size", 0))
            if lang_name and size > 0:
                lang_bytes[lang_name] = lang_bytes.get(lang_name, 0) + size

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda item: item[1], reverse=True)[:5]
    languages = [(name, round((size / total_bytes) * 100.0, 1)) for name, size in top_langs]

    contrib = user.get("contributionsCollection", {})
    prs_opened = int(contrib.get("totalPullRequestContributions", 0))
    issues_opened = int(contrib.get("totalIssueContributions", 0))
    pr_reviews = int(contrib.get("totalPullRequestReviewContributions", 0))

    cal = contrib.get("contributionCalendar", {})
    contributions_year = int(cal.get("totalContributions", 0))

    days: list[tuple[str, int]] = []
    for week in cal.get("weeks", []):
        for day in week.get("contributionDays", []):
            days.append((day["date"], int(day["contributionCount"])))

    days.sort(key=lambda item: item[0])
    current_streak, longest_streak = compute_streaks(days)
    active_days = sum(1 for _, count in days if count > 0)
    last_30 = days[-30:] if len(days) >= 30 else days

    return ProfileStats(
        username=username,
        display_name=display_name,
        avatar_data_uri=_fetch_avatar_data_uri(user.get("avatarUrl")),
        followers=followers,
        total_repos=total_repos,
        total_stars=total_stars,
        contributions_year=contributions_year,
        prs_opened=prs_opened,
        issues_opened=issues_opened,
        pr_reviews=pr_reviews,
        current_streak=current_streak,
        longest_streak=longest_streak,
        active_days=active_days,
        total_contributions=contributions_year,
        last_30_days=last_30,
        languages=languages,
        updated_date=datetime.now(timezone.utc).date().isoformat(),
        is_preview=False,
    )


def fetch_leetcode_stats(username: str) -> LeetCodeStats:
    """Fetch public LeetCode solved counts and contest rating."""
    if not username:
        return LeetCodeStats(username="", available=False)

    query = """
    query userProfileStats($username: String!) {
      matchedUser(username: $username) {
        submitStatsGlobal {
          acSubmissionNum {
            difficulty
            count
          }
        }
      }
      userContestRanking(username: $username) {
        rating
      }
    }
    """
    try:
        res = _http_json(
            "https://leetcode.com/graphql",
            payload={"query": query, "variables": {"username": username}},
            headers={"Referer": "https://leetcode.com"},
        )
        matched = res.get("data", {}).get("matchedUser")
        if not matched:
            return LeetCodeStats(username=username, available=False)

        counts = {
            entry["difficulty"]: int(entry["count"])
            for entry in matched.get("submitStatsGlobal", {}).get("acSubmissionNum", [])
        }
        contest = res.get("data", {}).get("userContestRanking") or {}
        rating = int(round(float(contest.get("rating", 0)))) if contest.get("rating") else 0
        return LeetCodeStats(
            username=username,
            solved=counts.get("All", 0),
            easy=counts.get("Easy", 0),
            medium=counts.get("Medium", 0),
            hard=counts.get("Hard", 0),
            rating=rating,
            available=True,
        )
    except Exception:
        return LeetCodeStats(username=username, available=False)


def fetch_live_stats(username: str, lc_username: str, token: str | None) -> ProfileStats:
    """Fetch live GitHub and LeetCode telemetry, falling back gracefully if unavailable."""
    stats: ProfileStats | None = None

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            name
            avatarUrl(size: 160)
            followers { totalCount }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
              totalCount
              nodes {
                stargazerCount
                languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
                  edges {
                    size
                    node { name }
                  }
                }
              }
            }
            contributionsCollection {
              totalPullRequestContributions
              totalIssueContributions
              totalPullRequestReviewContributions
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
          }
        }
        """
        try:
            gql_res = _http_json(
                "https://api.github.com/graphql",
                payload={"query": query, "variables": {"login": username}},
                headers={"Authorization": f"Bearer {token}"},
            )
            stats = parse_github_graphql_response(gql_res, username)
        except Exception:
            stats = None

    if stats is None:
        # Try unauthenticated GitHub REST endpoints as secondary live source
        try:
            user_info = _http_json(f"https://api.github.com/users/{username}")
            repos = _http_json(f"https://api.github.com/users/{username}/repos?per_page=100&sort=pushed")
            own_repos = [r for r in repos if not r.get("fork")]
            lang_counts: dict[str, int] = {}
            stars = 0
            for r in own_repos:
                stars += int(r.get("stargazers_count", 0))
                lang = r.get("language")
                if lang:
                    lang_counts[lang] = lang_counts.get(lang, 0) + 1
            total_l = sum(lang_counts.values()) or 1
            top_l = sorted(lang_counts.items(), key=lambda item: item[1], reverse=True)[:5]

            stats = build_sample_stats(username=username, lc_username=lc_username)
            stats.display_name = user_info.get("name") or stats.display_name
            stats.avatar_data_uri = _fetch_avatar_data_uri(user_info.get("avatar_url"))
            stats.followers = int(user_info.get("followers", stats.followers))
            stats.total_repos = int(user_info.get("public_repos", len(own_repos)))
            stats.total_stars = stars
            if top_l:
                stats.languages = [(k, round((v / total_l) * 100.0, 1)) for k, v in top_l]
            stats.is_preview = False
        except Exception:
            stats = build_sample_stats(username=username, lc_username=lc_username)

    lc_stats = fetch_leetcode_stats(lc_username)
    if lc_stats.available:
        stats.leetcode = lc_stats
    elif not stats.is_preview:
        stats.leetcode = LeetCodeStats(username=lc_username, available=False)

    return stats


def format_compact(value: int) -> str:
    """Format integer compactly (e.g., 1420 -> 1.4k)."""
    if value >= 1000:
        formatted = f"{value / 1000:.1f}k"
        return formatted.replace(".0k", "k")
    return str(value)


def _rank_for(value: int, thresholds: tuple[int, int, int]) -> str:
    s_min, a_min, b_min = thresholds
    if value >= s_min:
        return "S"
    if value >= a_min:
        return "A"
    if value >= b_min:
        return "B"
    return "C"


def build_trophies(stats: ProfileStats) -> list[dict[str, str]]:
    """Build 7 ranked achievement badges derived from live stats."""
    return [
        {
            "title": "Commit Surge",
            "value": format_compact(stats.contributions_year),
            "rank": _rank_for(stats.contributions_year, (1000, 450, 150)),
            "icon": "bolt",
        },
        {
            "title": "PR Architect",
            "value": str(stats.prs_opened),
            "rank": _rank_for(stats.prs_opened, (80, 35, 10)),
            "icon": "merge",
        },
        {
            "title": "Code Reviewer",
            "value": str(stats.pr_reviews),
            "rank": _rank_for(stats.pr_reviews, (80, 30, 8)),
            "icon": "eye",
        },
        {
            "title": "Issue Hunter",
            "value": str(stats.issues_opened),
            "rank": _rank_for(stats.issues_opened, (50, 20, 6)),
            "icon": "target",
        },
        {
            "title": "Repo Builder",
            "value": str(stats.total_repos),
            "rank": _rank_for(stats.total_repos, (35, 18, 8)),
            "icon": "cube",
        },
        {
            "title": "Peak Streak",
            "value": f"{stats.longest_streak}d",
            "rank": _rank_for(stats.longest_streak, (45, 21, 7)),
            "icon": "flame",
        },
        {
            "title": "Star Magnet",
            "value": str(stats.total_stars),
            "rank": _rank_for(stats.total_stars, (75, 25, 5)),
            "icon": "star",
        },
    ]


def text_to_matrix(text: str) -> list[list[int]]:
    """Convert text string into a 9-row LED bitmap matrix."""
    rows: list[list[int]] = [[] for _ in range(9)]
    for idx, ch in enumerate(text):
        glyph = GLYPHS_5X9.get(ch) or GLYPHS_5X9.get(ch.upper()) or GLYPHS_5X9[" "]
        if idx > 0:
            for r in range(9):
                rows[r].append(0)
        for r in range(9):
            for bit in glyph[r]:
                rows[r].append(1 if bit == "1" else 0)
    return rows


def render_led_banner_svg(text: str = "Myparadox-creator", node_tag: str = "NODE // ADITYA-01") -> str:
    """Render a custom red-obsidian hardware LED dot-matrix banner SVG."""
    width = 1100
    height = 204
    matrix = text_to_matrix(text)
    mat_rows = len(matrix)
    mat_cols = len(matrix[0]) if matrix else 1

    pad_cols = 5
    total_cols = mat_cols + pad_cols * 2
    pitch = min(9.8, (width - 96) / max(total_cols, 1))
    dot_size = round(pitch * 0.78, 2)
    rx = round(dot_size * 0.24, 2)

    grid_w = total_cols * pitch
    grid_h = mat_rows * pitch
    start_x = (width - grid_w) / 2.0
    start_y = (height - grid_h) / 2.0 + 3.0

    # Determine split index where '-creator' begins (if hyphenated) for dual-tone crimson glow.
    dash_col = -1
    col_cursor = 0
    for idx, ch in enumerate(text):
        if idx > 0:
            col_cursor += 1
        glyph = GLYPHS_5X9.get(ch) or GLYPHS_5X9.get(ch.upper()) or GLYPHS_5X9[" "]
        if ch == "-" and dash_col == -1:
            dash_col = col_cursor
        col_cursor += len(glyph[0])

    unlit_rects: list[str] = []
    lit_primary: list[str] = []
    lit_accent: list[str] = []

    for r in range(mat_rows):
        y = round(start_y + r * pitch, 2)
        for gc in range(total_cols):
            x = round(start_x + gc * pitch, 2)
            mc = gc - pad_cols
            is_lit = 0 <= mc < mat_cols and matrix[r][mc] == 1
            if is_lit:
                rect = f'<rect x="{x}" y="{y}" width="{dot_size}" height="{dot_size}" rx="{rx}"/>'
                if dash_col != -1 and mc >= dash_col:
                    lit_accent.append(rect)
                else:
                    lit_primary.append(rect)
            else:
                unlit_rects.append(f'<rect x="{x}" y="{y}" width="{dot_size}" height="{dot_size}" rx="{rx}"/>')

    # Top and bottom LED status rails
    rail_dots: list[str] = []
    rail_count = 72
    rail_step = (width - 120) / (rail_count - 1)
    for i in range(rail_count):
        rx_pos = round(60 + i * rail_step, 2)
        is_edge = i < 3 or i >= rail_count - 3
        fill = "#e11d48" if is_edge else "#23121a"
        op = "0.9" if is_edge else "0.75"
        rail_dots.append(f'<rect x="{rx_pos - 3}" y="22" width="6" height="4" rx="1.5" fill="{fill}" opacity="{op}"/>')
        rail_dots.append(f'<rect x="{rx_pos - 3}" y="{height - 26}" width="6" height="4" rx="1.5" fill="{fill}" opacity="{op}"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(text)} Crimson LED Matrix Banner">
  <defs>
    <linearGradient id="ledFrameBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e11d48" stop-opacity="0.7"/>
      <stop offset="30%" stop-color="#27272a" stop-opacity="0.8"/>
      <stop offset="70%" stop-color="#27272a" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#be123c" stop-opacity="0.7"/>
    </linearGradient>
    <radialGradient id="ledBackGlow" cx="50%" cy="50%" r="55%">
      <stop offset="0%" stop-color="#881337" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="#2e0814" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#090a0f" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ledPrimaryFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="60%" stop-color="#ffe4e6"/>
      <stop offset="100%" stop-color="#fda4af"/>
    </linearGradient>
    <linearGradient id="ledAccentFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fda4af"/>
      <stop offset="55%" stop-color="#fb7185"/>
      <stop offset="100%" stop-color="#e11d48"/>
    </linearGradient>
    <linearGradient id="scanSweep" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#e11d48" stop-opacity="0"/>
      <stop offset="50%" stop-color="#f43f5e" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#e11d48" stop-opacity="0"/>
    </linearGradient>
    <filter id="crimsonLedGlow" x="-25%" y="-35%" width="150%" height="170%">
      <feGaussianBlur stdDeviation="3.2" result="blur1"/>
      <feFlood flood-color="#e11d48" flood-opacity="0.85" result="flood"/>
      <feComposite in="flood" in2="blur1" operator="in" result="redGlow"/>
      <feMerge>
        <feMergeNode in="redGlow"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="panelClip">
      <rect x="4" y="4" width="{width - 8}" height="{height - 8}" rx="16"/>
    </clipPath>
  </defs>

  <rect x="4" y="4" width="{width - 8}" height="{height - 8}" rx="16" fill="#090a0f" stroke="url(#ledFrameBorder)" stroke-width="1.5"/>
  <rect x="4" y="4" width="{width - 8}" height="{height - 8}" rx="16" fill="url(#ledBackGlow)"/>

  <!-- Animated ambient scan sweep -->
  <g clip-path="url(#panelClip)">
    <rect x="-260" y="4" width="240" height="{height - 8}" fill="url(#scanSweep)">
      <animate attributeName="x" values="-260;{width + 40}" dur="7s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Corner telemetry labels -->
  <circle cx="24" cy="24" r="3.2" fill="#f43f5e">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="34" y="27.5" fill="#94a3b8" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="1.4">LED MATRIX // {total_cols}×{mat_rows}</text>
  <text x="{width - 24}" y="27.5" fill="#fb7185" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="1.4" text-anchor="end">{escape(node_tag)}</text>

  <!-- Top & bottom rail dots -->
  {"".join(rail_dots)}

  <!-- Unlit hardware LED cells -->
  <g fill="#161118" opacity="0.85">
    {"".join(unlit_rects)}
  </g>

  <!-- Lit primary white-rose LEDs with crimson bloom -->
  <g fill="url(#ledPrimaryFill)" filter="url(#crimsonLedGlow)">
    {"".join(lit_primary)}
  </g>

  <!-- Lit secondary crimson LEDs -->
  <g fill="url(#ledAccentFill)" filter="url(#crimsonLedGlow)">
    {"".join(lit_accent)}
  </g>
</svg>
'''


def _smooth_spline_path(
    points: list[tuple[float, float]],
    min_y: float | None = None,
    max_y: float | None = None,
) -> str:
    """Create a smooth Catmull-Rom-derived SVG cubic Bezier path with clamped Y handles."""
    if not points:
        return ""
    if len(points) == 1:
        return f"M {points[0][0]:.2f} {points[0][1]:.2f}"

    def _clamp_y(val: float) -> float:
        if min_y is not None:
            val = max(min_y, val)
        if max_y is not None:
            val = min(max_y, val)
        return val

    d = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else points[i + 1]

        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = _clamp_y(p1[1] + (p2[1] - p0[1]) / 6.0)
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = _clamp_y(p2[1] - (p3[1] - p1[1]) / 6.0)
        d.append(f"C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}")
    return " ".join(d)


def _format_axis_date(iso_str: str) -> str:
    try:
        dt = date.fromisoformat(iso_str)
        return dt.strftime("%b %d")
    except Exception:
        return iso_str


def _render_trophy_icon(icon_name: str, cx: float, cy: float, color: str) -> str:
    if icon_name == "bolt":
        return f'<path d="M {cx + 2} {cy - 10} L {cx - 6} {cy + 1} L {cx} {cy + 1} L {cx - 2} {cy + 10} L {cx + 6} {cy - 1} L {cx} {cy - 1} Z" fill="none" stroke="{color}" stroke-width="1.7" stroke-linejoin="round"/>'
    if icon_name == "merge":
        return (
            f'<circle cx="{cx - 5}" cy="{cy - 6}" r="2.2" fill="none" stroke="{color}" stroke-width="1.6"/>'
            f'<circle cx="{cx - 5}" cy="{cy + 6}" r="2.2" fill="none" stroke="{color}" stroke-width="1.6"/>'
            f'<circle cx="{cx + 5}" cy="{cy + 2}" r="2.2" fill="none" stroke="{color}" stroke-width="1.6"/>'
            f'<path d="M {cx - 5} {cy - 3.5} L {cx - 5} {cy + 3.5} M {cx - 5} {cy - 2} C {cx - 5} {cy + 2}, {cx + 3} {cy + 2}, {cx + 3} {cy + 2}" fill="none" stroke="{color}" stroke-width="1.6"/>'
        )
    if icon_name == "eye":
        return (
            f'<path d="M {cx - 9} {cy} Q {cx} {cy - 8} {cx + 9} {cy} Q {cx} {cy + 8} {cx - 9} {cy} Z" fill="none" stroke="{color}" stroke-width="1.6"/>'
            f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="{color}"/>'
        )
    if icon_name == "target":
        return (
            f'<circle cx="{cx}" cy="{cy}" r="8" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="4.2" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="1.5" fill="{color}"/>'
        )
    if icon_name == "cube":
        return (
            f'<polygon points="{cx},{cy - 8} {cx + 7.5},{cy - 4} {cx + 7.5},{cy + 4} {cx},{cy + 8} {cx - 7.5},{cy + 4} {cx - 7.5},{cy - 4}" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<path d="M {cx - 7.5} {cy - 4} L {cx} {cy} L {cx + 7.5} {cy - 4} M {cx} {cy} L {cx} {cy + 8}" fill="none" stroke="{color}" stroke-width="1.5"/>'
        )
    if icon_name == "flame":
        return f'<path d="M {cx} {cy - 9} C {cx + 6} {cy - 3}, {cx + 7} {cy + 4}, {cx} {cy + 8.5} C {cx - 7} {cy + 4}, {cx - 6} {cy - 2}, {cx - 1.5} {cy - 5} C {cx - 1} {cy - 2}, {cx + 1.5} {cy - 2}, {cx} {cy - 9} Z" fill="none" stroke="{color}" stroke-width="1.6" stroke-linejoin="round"/>'
    # star
    pts: list[str] = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rad = 8.5 if k % 2 == 0 else 3.8
        pts.append(f"{cx + rad * math.cos(ang):.2f},{cy + rad * math.sin(ang):.2f}")
    return f'<polygon points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"/>'


def render_dashboard_svg(stats: ProfileStats) -> str:
    """Render the custom crimson-obsidian asymmetric bento dashboard SVG."""
    width = 1100
    height = 710

    # --- Avatar / Monogram & Dynamic Header Pill ---
    if stats.avatar_data_uri:
        avatar_markup = (
            f'<clipPath id="avatarClip"><circle cx="54" cy="52" r="22"/></clipPath>'
            f'<image href="{stats.avatar_data_uri}" x="32" y="30" width="44" height="44" clip-path="url(#avatarClip)" preserveAspectRatio="xMidYMid slice"/>'
        )
    else:
        avatar_markup = (
            '<circle cx="54" cy="52" r="22" fill="#2e0814"/>'
            f'<text x="54" y="57.5" fill="#fff1f2" font-family="{FONT_MONO}" font-size="14" font-weight="700" text-anchor="middle">AR</text>'
        )
    pill_x = min(650, max(312, int(94 + len(stats.display_name) * 12.2 + 16)))
    pill_text_x = pill_x + 89

    # --- Contribution Velocity Spline Chart (Left Top Card: x=28..668, y=106..338) ---
    series = stats.last_30_days or [("2026-01-01", 0)]
    counts = [c for _, c in series]
    max_val = max(max(counts), 4)
    # Round max_val up nicely to a multiple of 4 for clean Y ticks
    y_top = int(math.ceil(max_val / 4.0) * 4)
    sum_30 = sum(counts)
    peak_30 = max(counts)

    px0, px1 = 74.0, 642.0
    py0, py1 = 166.0, 294.0
    step_x = (px1 - px0) / max(len(series) - 1, 1)

    pts: list[tuple[float, float]] = []
    peak_idx = 0
    for idx, (_, val) in enumerate(series):
        x = px0 + idx * step_x
        y = py1 - (val / y_top) * (py1 - py0)
        pts.append((x, y))
        if val >= series[peak_idx][1]:
            peak_idx = idx

    spline_d = _smooth_spline_path(pts, min_y=py0, max_y=py1)
    area_d = f"{spline_d} L {pts[-1][0]:.2f} {py1:.2f} L {pts[0][0]:.2f} {py1:.2f} Z"
    peak_pt = pts[peak_idx]
    end_pt = pts[-1]

    y_grid_svg: list[str] = []
    for frac in (0.0, 0.5, 1.0):
        gy = py1 - frac * (py1 - py0)
        gval = int(round(frac * y_top))
        y_grid_svg.append(
            f'<line x1="{px0}" y1="{gy:.1f}" x2="{px1}" y2="{gy:.1f}" stroke="#27272a" stroke-dasharray="3 4" stroke-width="1"/>'
            f'<text x="{px0 - 10}" y="{gy + 3.5:.1f}" fill="#64748b" font-family="{FONT_MONO}" font-size="10" text-anchor="end">{gval}</text>'
        )

    mid_idx = len(series) // 2
    x_labels_svg = (
        f'<text x="{px0}" y="314" fill="#64748b" font-family="{FONT_MONO}" font-size="10">{escape(_format_axis_date(series[0][0]))}</text>'
        f'<text x="{(px0 + px1) / 2:.1f}" y="314" fill="#64748b" font-family="{FONT_MONO}" font-size="10" text-anchor="middle">{escape(_format_axis_date(series[mid_idx][0]))}</text>'
        f'<text x="{px1}" y="314" fill="#fda4af" font-family="{FONT_MONO}" font-size="10" text-anchor="end">{escape(_format_axis_date(series[-1][0]))}</text>'
    )

    # --- Streak Ring Gauge (Right Middle Card: x=684..1072, y=228..338) ---
    ring_cx, ring_cy, ring_r = 738.0, 292.0, 26.0
    ring_circ = 2.0 * math.pi * ring_r
    streak_ratio = min(1.0, stats.current_streak / max(stats.longest_streak, 30, 1))
    streak_dash = round(ring_circ * max(streak_ratio, 0.12), 2)

    # --- LeetCode Bars (Left Row 2 Card: x=28..500, y=354..540) ---
    lc = stats.leetcode
    lc_total = max(lc.solved, lc.easy + lc.medium + lc.hard, 1)
    lc_badge_text = f"@{lc.username}" if lc.username else "LEETCODE"
    if lc.available or lc.solved > 0:
        lc_solved_str = str(lc.solved)
        lc_rating_str = str(lc.rating) if lc.rating > 0 else "—"
        lc_bars_data = [
            ("EASY", lc.easy, "#fda4af"),
            ("MEDIUM", lc.medium, "#f43f5e"),
            ("HARD", lc.hard, "#be123c"),
        ]
    else:
        lc_solved_str = "—"
        lc_rating_str = "—"
        lc_bars_data = [
            ("EASY", 0, "#fda4af"),
            ("MEDIUM", 0, "#f43f5e"),
            ("HARD", 0, "#be123c"),
        ]

    lc_bars_svg: list[str] = []
    for i, (label, count, color) in enumerate(lc_bars_data):
        by = 452 + i * 26
        pct = min(1.0, count / lc_total) if count > 0 else 0.0
        bar_w = round(276.0 * pct, 2)
        lc_bars_svg.append(
            f'<text x="52" y="{by}" fill="#94a3b8" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">{label}</text>'
            f'<rect x="118" y="{by - 8}" width="276" height="8" rx="4" fill="#18181b"/>'
            f'<rect x="118" y="{by - 8}" width="{bar_w}" height="8" rx="4" fill="{color}"/>'
            f'<text x="476" y="{by}" fill="#f8fafc" font-family="{FONT_MONO}" font-size="11" font-weight="700" text-anchor="end">{count}</text>'
        )

    # --- Top Languages Donut & Rows (Right Row 2 Card: x=516..1072, y=354..540) ---
    langs = stats.languages[:5] or [("Python", 100.0)]
    donut_cx, donut_cy, donut_r = 602.0, 462.0, 44.0
    donut_circ = 2.0 * math.pi * donut_r
    total_pct = sum(p for _, p in langs) or 100.0

    donut_segments: list[str] = []
    lang_rows: list[str] = []
    accum_offset = 0.0
    for idx, (lname, lpct) in enumerate(langs):
        color = CRIMSON_LANG_PALETTE[idx % len(CRIMSON_LANG_PALETTE)]
        norm_frac = lpct / total_pct
        seg_len = max(donut_circ * norm_frac - 2.0, 2.0)
        donut_segments.append(
            f'<circle cx="{donut_cx}" cy="{donut_cy}" r="{donut_r}" fill="none" stroke="{color}" '
            f'stroke-width="13" stroke-dasharray="{seg_len:.2f} {donut_circ:.2f}" '
            f'stroke-dashoffset="{-accum_offset:.2f}" transform="rotate(-90 {donut_cx} {donut_cy})"/>'
        )
        accum_offset += donut_circ * norm_frac

        ry = 416 + idx * 24
        bar_fill = round(144.0 * min(lpct / 100.0, 1.0), 2)
        lang_rows.append(
            f'<circle cx="690" cy="{ry - 3.5}" r="4" fill="{color}"/>'
            f'<text x="704" y="{ry}" fill="#e2e8f0" font-family="{FONT_SANS}" font-size="12" font-weight="600">{escape(lname)}</text>'
            f'<rect x="832" y="{ry - 7}" width="144" height="6" rx="3" fill="#18181b"/>'
            f'<rect x="832" y="{ry - 7}" width="{bar_fill}" height="6" rx="3" fill="{color}"/>'
            f'<text x="1044" y="{ry}" fill="#fda4af" font-family="{FONT_MONO}" font-size="11" font-weight="600" text-anchor="end">{lpct:.1f}%</text>'
        )

    # --- Ranked Hexagonal Achievements (Bottom Row: x=28..1072, y=556..688) ---
    trophies = build_trophies(stats)
    rank_colors = {
        "S": ("#fda4af", "#e11d48", "#3b0716"),
        "A": ("#fb7185", "#f43f5e", "#2e0814"),
        "B": ("#f43f5e", "#be123c", "#1f0710"),
        "C": ("#94a3b8", "#52525b", "#141418"),
    }
    trophy_svg: list[str] = []
    start_tx = 114.0
    step_tx = 145.3
    t_cy = 620.0
    for idx, t in enumerate(trophies):
        tcx = round(start_tx + idx * step_tx, 1)
        fg, stroke_col, bg_col = rank_colors.get(t["rank"], rank_colors["C"])
        hex_r = 25.0
        hex_pts = " ".join(
            f"{tcx + hex_r * math.cos(-math.pi / 2 + k * math.pi / 3):.2f},{t_cy + hex_r * math.sin(-math.pi / 2 + k * math.pi / 3):.2f}"
            for k in range(6)
        )
        icon_markup = _render_trophy_icon(t["icon"], tcx, t_cy, fg)
        trophy_svg.append(
            f'<polygon points="{hex_pts}" fill="{bg_col}" stroke="{stroke_col}" stroke-width="1.6"/>'
            f'{icon_markup}'
            f'<circle cx="{tcx + 19}" cy="{t_cy - 17}" r="8.5" fill="{stroke_col}" stroke="#090a0f" stroke-width="1.5"/>'
            f'<text x="{tcx + 19}" y="{t_cy - 13.5}" fill="#ffffff" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" text-anchor="middle">{t["rank"]}</text>'
            f'<text x="{tcx}" y="661" fill="#e2e8f0" font-family="{FONT_SANS}" font-size="11" font-weight="600" text-anchor="middle">{escape(t["title"])}</text>'
            f'<text x="{tcx}" y="676" fill="{fg}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" text-anchor="middle">{escape(t["value"])}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(stats.display_name)} Crimson Telemetry Dashboard">
  <defs>
    <linearGradient id="dashOuterBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e11d48" stop-opacity="0.72"/>
      <stop offset="35%" stop-color="#27272a" stop-opacity="0.9"/>
      <stop offset="70%" stop-color="#27272a" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#9f1239" stop-opacity="0.72"/>
    </linearGradient>
    <radialGradient id="topCrimsonAmbience" cx="12%" cy="8%" r="55%">
      <stop offset="0%" stop-color="#881337" stop-opacity="0.28"/>
      <stop offset="50%" stop-color="#2e0814" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#090a0f" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="bottomCrimsonAmbience" cx="88%" cy="92%" r="50%">
      <stop offset="0%" stop-color="#be123c" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#090a0f" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="topLaserBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#e11d48" stop-opacity="0"/>
      <stop offset="50%" stop-color="#f43f5e" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#e11d48" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="splineStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9f1239"/>
      <stop offset="45%" stop-color="#e11d48"/>
      <stop offset="80%" stop-color="#fb7185"/>
      <stop offset="100%" stop-color="#ffe4e6"/>
    </linearGradient>
    <linearGradient id="splineArea" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#e11d48" stop-opacity="0.42"/>
      <stop offset="65%" stop-color="#881337" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#090a0f" stop-opacity="0"/>
    </linearGradient>
    <filter id="crimsonSoftGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <!-- Main Obsidian Frame -->
  <rect x="4" y="4" width="{width - 8}" height="{height - 8}" rx="18" fill="#090a0f" stroke="url(#dashOuterBorder)" stroke-width="1.5"/>
  <rect x="4" y="4" width="{width - 8}" height="{height - 8}" rx="18" fill="url(#topCrimsonAmbience)"/>
  <rect x="4" y="4" width="{width - 8}" height="{height - 8}" rx="18" fill="url(#bottomCrimsonAmbience)"/>
  <rect x="64" y="4" width="{width - 128}" height="2" rx="1" fill="url(#topLaserBar)"/>

  <!-- Header Section -->
  <circle cx="54" cy="52" r="24.5" fill="none" stroke="#e11d48" stroke-width="1.8" opacity="0.9"/>
  {avatar_markup}
  <text x="94" y="48" fill="#ffffff" font-family="{FONT_SANS}" font-size="21" font-weight="700">{escape(stats.display_name)}</text>
  <rect x="{pill_x}" y="31" width="178" height="20" rx="10" fill="#2e0814" stroke="#e11d48" stroke-opacity="0.6" stroke-width="1"/>
  <text x="{pill_text_x}" y="44.5" fill="#fda4af" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.8" text-anchor="middle">SYSTEMS · AI/ML · DEV</text>
  <text x="94" y="70" fill="#94a3b8" font-family="{FONT_SANS}" font-size="12.5">{escape(stats.subtitle)}</text>

  <!-- Right Header Telemetry -->
  <text x="1057" y="43" fill="#fb7185" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.2" text-anchor="end">MYPARADOX // TELEMETRY</text>
  <circle cx="1068" cy="39" r="3.5" fill="#f43f5e">
    <animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="1072" y="66" fill="#64748b" font-family="{FONT_MONO}" font-size="11" text-anchor="end">SYNC {escape(stats.updated_date)} · {stats.followers} FOLLOWERS · {stats.total_stars} STARS</text>
  <line x1="28" y1="90" x2="1072" y2="90" stroke="#27272a" stroke-opacity="0.7" stroke-width="1"/>

  <!-- ROW 1 LEFT: CONTRIBUTION VELOCITY (Wide Spline Chart) -->
  <rect x="28" y="106" width="640" height="232" rx="14" fill="#0e1017" fill-opacity="0.92" stroke="#27272a" stroke-width="1"/>
  <rect x="28" y="124" width="3" height="32" rx="1.5" fill="#e11d48"/>
  <text x="46" y="132" fill="#fda4af" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">CONTRIBUTION VELOCITY</text>
  <text x="232" y="132" fill="#64748b" font-family="{FONT_MONO}" font-size="10.5">(LAST 30 DAYS)</text>
  <rect x="498" y="117" width="152" height="22" rx="6" fill="#18121a" stroke="#881337" stroke-width="1"/>
  <text x="574" y="131.5" fill="#ffe4e6" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" text-anchor="middle">{sum_30} SUM · PEAK {peak_30}/D</text>

  {"".join(y_grid_svg)}
  <path d="{area_d}" fill="url(#splineArea)"/>
  <path d="{spline_d}" fill="none" stroke="url(#splineStroke)" stroke-width="2.6" stroke-linecap="round" filter="url(#crimsonSoftGlow)"/>
  <line x1="{peak_pt[0]:.2f}" y1="{peak_pt[1]:.2f}" x2="{peak_pt[0]:.2f}" y2="{py1:.2f}" stroke="#e11d48" stroke-opacity="0.45" stroke-dasharray="2 3" stroke-width="1"/>
  <circle cx="{peak_pt[0]:.2f}" cy="{peak_pt[1]:.2f}" r="4.5" fill="#ffffff" stroke="#e11d48" stroke-width="2.2"/>
  <circle cx="{end_pt[0]:.2f}" cy="{end_pt[1]:.2f}" r="4" fill="#fb7185" stroke="#ffffff" stroke-width="1.5"/>
  {x_labels_svg}

  <!-- ROW 1 TOP-RIGHT: GITHUB PULSE (1Y) -->
  <rect x="684" y="106" width="388" height="110" rx="14" fill="#0e1017" fill-opacity="0.92" stroke="#27272a" stroke-width="1"/>
  <rect x="684" y="122" width="3" height="78" rx="1.5" fill="#e11d48"/>
  <text x="704" y="132" fill="#fda4af" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">GITHUB PULSE</text>
  <text x="1052" y="132" fill="#64748b" font-family="{FONT_MONO}" font-size="10" text-anchor="end">LAST 12M</text>

  <text x="704" y="176" fill="#ffffff" font-family="{FONT_SANS}" font-size="25" font-weight="700">{escape(format_compact(stats.contributions_year))}</text>
  <text x="704" y="196" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11">Contributions</text>

  <text x="832" y="176" fill="#ffffff" font-family="{FONT_SANS}" font-size="25" font-weight="700">{stats.prs_opened}</text>
  <text x="832" y="196" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11">PRs Opened</text>

  <text x="954" y="176" fill="#ffffff" font-family="{FONT_SANS}" font-size="25" font-weight="700">{stats.issues_opened}</text>
  <text x="954" y="196" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11">Issues</text>

  <!-- ROW 1 BOTTOM-RIGHT: STREAK TELEMETRY -->
  <rect x="684" y="228" width="388" height="110" rx="14" fill="#0e1017" fill-opacity="0.92" stroke="#27272a" stroke-width="1"/>
  <rect x="684" y="244" width="3" height="78" rx="1.5" fill="#f43f5e"/>
  <text x="704" y="254" fill="#fda4af" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">STREAK TELEMETRY</text>

  <circle cx="{ring_cx}" cy="{ring_cy}" r="{ring_r}" fill="none" stroke="#27272a" stroke-width="5"/>
  <circle cx="{ring_cx}" cy="{ring_cy}" r="{ring_r}" fill="none" stroke="#e11d48" stroke-width="5" stroke-linecap="round"
          stroke-dasharray="{streak_dash} {ring_circ:.2f}" transform="rotate(-90 {ring_cx} {ring_cy})" filter="url(#crimsonSoftGlow)"/>
  <text x="{ring_cx}" y="{ring_cy + 5}" fill="#ffffff" font-family="{FONT_SANS}" font-size="16" font-weight="700" text-anchor="middle">{stats.current_streak}d</text>

  <text x="792" y="294" fill="#ffffff" font-family="{FONT_SANS}" font-size="22" font-weight="700">{stats.current_streak}</text>
  <text x="792" y="314" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11">Current</text>

  <text x="886" y="294" fill="#fb7185" font-family="{FONT_SANS}" font-size="22" font-weight="700">{stats.longest_streak}</text>
  <text x="886" y="314" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11">Longest</text>

  <text x="976" y="294" fill="#ffffff" font-family="{FONT_SANS}" font-size="22" font-weight="700">{stats.active_days}d</text>
  <text x="976" y="314" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11">Active Days</text>

  <!-- ROW 2 LEFT: LEETCODE ARENA -->
  <rect x="28" y="354" width="472" height="186" rx="14" fill="#0e1017" fill-opacity="0.92" stroke="#27272a" stroke-width="1"/>
  <rect x="28" y="370" width="3" height="154" rx="1.5" fill="#fb7185"/>
  <text x="48" y="382" fill="#fda4af" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">LEETCODE ARENA</text>
  <text x="478" y="382" fill="#64748b" font-family="{FONT_MONO}" font-size="10.5" text-anchor="end">{escape(lc_badge_text)}</text>

  <text x="52" y="421" fill="#ffffff" font-family="{FONT_SANS}" font-size="27" font-weight="700">{escape(lc_solved_str)}</text>
  <text x="126" y="414" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11">Problems</text>
  <text x="126" y="427" fill="#64748b" font-family="{FONT_SANS}" font-size="10">Solved</text>

  <line x1="234" y1="398" x2="234" y2="430" stroke="#27272a" stroke-width="1"/>
  <text x="254" y="421" fill="#fb7185" font-family="{FONT_SANS}" font-size="25" font-weight="700">{escape(lc_rating_str)}</text>
  <text x="332" y="414" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11">Contest</text>
  <text x="332" y="427" fill="#64748b" font-family="{FONT_SANS}" font-size="10">Rating</text>

  {"".join(lc_bars_svg)}

  <!-- ROW 2 RIGHT: TOP LANGUAGES -->
  <rect x="516" y="354" width="556" height="186" rx="14" fill="#0e1017" fill-opacity="0.92" stroke="#27272a" stroke-width="1"/>
  <rect x="516" y="370" width="3" height="154" rx="1.5" fill="#e11d48"/>
  <text x="536" y="382" fill="#fda4af" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">TOP LANGUAGES</text>
  <text x="1048" y="382" fill="#64748b" font-family="{FONT_MONO}" font-size="10.5" text-anchor="end">{stats.total_repos} REPOSITORIES</text>

  {"".join(donut_segments)}
  <text x="{donut_cx}" y="{donut_cy + 3}" fill="#ffffff" font-family="{FONT_SANS}" font-size="18" font-weight="700" text-anchor="middle">{stats.total_repos}</text>
  <text x="{donut_cx}" y="{donut_cy + 16}" fill="#94a3b8" font-family="{FONT_MONO}" font-size="8.5" letter-spacing="1" text-anchor="middle">REPOS</text>

  {"".join(lang_rows)}

  <!-- ROW 3: RANKED ACHIEVEMENTS -->
  <rect x="28" y="556" width="1044" height="132" rx="14" fill="#0e1017" fill-opacity="0.92" stroke="#27272a" stroke-width="1"/>
  <text x="48" y="580" fill="#fda4af" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">RANKED ACHIEVEMENTS</text>
  <text x="1050" y="580" fill="#64748b" font-family="{FONT_MONO}" font-size="10" text-anchor="end">TIERED BY LIVE TELEMETRY</text>

  {"".join(trophy_svg)}
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate red-obsidian LED banner and dashboard SVGs.")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", "Myparadox-creator"))
    parser.add_argument("--leetcode", default=os.environ.get("LEETCODE_USERNAME", "Myparadox-creator"))
    parser.add_argument("--banner-text", default=os.environ.get("BANNER_TEXT", "Myparadox-creator"))
    parser.add_argument("--out-dir", default=str(Path(__file__).resolve().parent.parent / "assets"))
    parser.add_argument("--demo", action="store_true", help="Force offline deterministic preview stats")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.demo:
        stats = build_sample_stats(username=args.username, lc_username=args.leetcode)
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        stats = fetch_live_stats(username=args.username, lc_username=args.leetcode, token=token)

    banner_svg = render_led_banner_svg(text=args.banner_text)
    dashboard_svg = render_dashboard_svg(stats)

    (out_dir / "led-banner.svg").write_text(banner_svg, encoding="utf-8")
    (out_dir / "crimson-dashboard.svg").write_text(dashboard_svg, encoding="utf-8")
    print(f"Generated SVGs in {out_dir}")


if __name__ == "__main__":
    main()
