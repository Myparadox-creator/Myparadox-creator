"""Unit tests for the crimson LED banner and bento dashboard SVG generator."""

from __future__ import annotations

import sys
import unittest
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import generate_assets as ga  # noqa: E402


class TestGenerateAssets(unittest.TestCase):
    def test_text_to_matrix_uniform_rows(self) -> None:
        matrix = ga.text_to_matrix("Myparadox-creator")
        self.assertEqual(len(matrix), 9)
        widths = {len(row) for row in matrix}
        self.assertEqual(len(widths), 1)
        self.assertGreater(next(iter(widths)), 50)
        for row in matrix:
            self.assertTrue(all(cell in (0, 1) for cell in row))

    def test_render_led_banner_svg_valid_xml_and_palette(self) -> None:
        svg = ga.render_led_banner_svg("Myparadox-creator")
        root = ET.fromstring(svg)
        self.assertEqual(root.attrib.get("width"), "1100")
        self.assertEqual(root.attrib.get("height"), "204")
        self.assertIn("#e11d48", svg)
        self.assertIn("#090a0f", svg)
        self.assertNotIn("SamXop123", svg)
        self.assertNotIn("samdev-pulse", svg)

    def test_render_dashboard_svg_valid_xml_and_no_reference_leak(self) -> None:
        stats = ga.build_sample_stats()
        svg = ga.render_dashboard_svg(stats)
        root = ET.fromstring(svg)
        self.assertEqual(root.attrib.get("width"), "1100")
        self.assertEqual(root.attrib.get("height"), "710")
        self.assertIn("Aditya R. Satapathy", svg)
        self.assertIn("LEETCODE ARENA", svg)
        self.assertIn("CONTRIBUTION VELOCITY", svg)
        self.assertIn("RANKED ACHIEVEMENTS", svg)
        self.assertNotIn("SamXop123", svg)
        self.assertNotIn("Sameer Prajapati", svg)
        self.assertNotIn("samdev-pulse", svg)

    def test_long_display_name_shifts_pill(self) -> None:
        stats = ga.build_sample_stats()
        stats.display_name = "Aditya Ranjan Satapathy"
        svg = ga.render_dashboard_svg(stats)
        ET.fromstring(svg)
        # Name at x=94, 23 chars -> pill_x must be beyond 318
        self.assertNotIn('<rect x="312" y="31"', svg)

    def test_compute_streaks_active_and_grace_day(self) -> None:
        days = [
            ("2026-11-25", 1),
            ("2026-11-26", 3),
            ("2026-11-27", 0),
            ("2026-11-28", 2),
            ("2026-11-29", 4),
            ("2026-11-30", 0),
        ]
        current, longest = ga.compute_streaks(days, today_date=date(2026, 11, 30))
        self.assertEqual(current, 2)
        self.assertEqual(longest, 2)

        days_broken = [
            ("2026-11-28", 2),
            ("2026-11-29", 0),
            ("2026-11-30", 0),
        ]
        current_b, longest_b = ga.compute_streaks(days_broken, today_date=date(2026, 11, 30))
        self.assertEqual(current_b, 0)
        self.assertEqual(longest_b, 1)

    def test_parse_github_graphql_response(self) -> None:
        payload = {
            "data": {
                "user": {
                    "name": "Aditya R. Satapathy",
                    "avatarUrl": None,
                    "followers": {"totalCount": 55},
                    "repositories": {
                        "totalCount": 20,
                        "nodes": [
                            {
                                "stargazerCount": 12,
                                "languages": {
                                    "edges": [
                                        {"size": 600, "node": {"name": "Python"}},
                                        {"size": 400, "node": {"name": "TypeScript"}},
                                    ]
                                },
                            },
                            {
                                "stargazerCount": 8,
                                "languages": {
                                    "edges": [
                                        {"size": 1000, "node": {"name": "C++"}},
                                    ]
                                },
                            },
                        ],
                    },
                    "contributionsCollection": {
                        "totalPullRequestContributions": 40,
                        "totalIssueContributions": 15,
                        "totalPullRequestReviewContributions": 25,
                        "contributionCalendar": {
                            "totalContributions": 500,
                            "weeks": [
                                {
                                    "contributionDays": [
                                        {"date": "2026-11-28", "contributionCount": 3},
                                        {"date": "2026-11-29", "contributionCount": 0},
                                        {"date": "2026-11-30", "contributionCount": 7},
                                    ]
                                }
                            ],
                        },
                    },
                }
            }
        }
        with patch.object(ga, "_fetch_avatar_data_uri", return_value=None):
            stats = ga.parse_github_graphql_response(payload, "Myparadox-creator")

        self.assertEqual(stats.total_repos, 20)
        self.assertEqual(stats.total_stars, 20)
        self.assertEqual(stats.followers, 55)
        self.assertEqual(stats.prs_opened, 40)
        self.assertEqual(stats.issues_opened, 15)
        self.assertEqual(stats.pr_reviews, 25)
        self.assertEqual(stats.active_days, 2)
        self.assertEqual(stats.languages[0], ("C++", 50.0))

    def test_build_trophies_count_and_ranks(self) -> None:
        stats = ga.build_sample_stats()
        trophies = ga.build_trophies(stats)
        self.assertEqual(len(trophies), 7)
        self.assertTrue(all(t["rank"] in {"S", "A", "B", "C"} for t in trophies))

    def test_spline_clamps_control_points(self) -> None:
        pts = [(0.0, 100.0), (20.0, 20.0), (40.0, 100.0), (60.0, 100.0)]
        path = ga._smooth_spline_path(pts, min_y=20.0, max_y=100.0)
        self.assertNotIn("101.", path)
        self.assertNotIn("102.", path)
        self.assertNotIn("19.", path)


if __name__ == "__main__":
    unittest.main()
