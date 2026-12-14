"""Tests for the all-subject offline 2D/3D visualizer catalog and exporter."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import visual_demos as vd  # noqa: E402


class VisualDemosTests(unittest.TestCase):
    def test_catalog_covers_all_seven_subjects_and_34_topics(self) -> None:
        all_items = vd.list_visualizers()
        self.assertEqual(len(all_items), 34)
        subjects = {item["subject"] for item in all_items}
        self.assertEqual(subjects, {"ds", "co", "os", "cn", "math", "english", "politics"})
        ids = [item["id"] for item in all_items]
        self.assertEqual(len(ids), len(set(ids)))

    def test_math_includes_three_3d_visualizers(self) -> None:
        math_3d = vd.list_visualizers(subject="math", dimension="3d")
        self.assertEqual(len(math_3d), 3)
        self.assertEqual(
            {item["id"] for item in math_3d},
            {"math-3d-surfaces", "math-3d-triple-integral", "math-3d-vector-space"},
        )

    def test_kp_filter_matches_408_cards(self) -> None:
        sort_items = vd.list_visualizers(kp="DS-SORT-001")
        self.assertEqual(len(sort_items), 6)
        mst_items = vd.list_visualizers(kp="DS-GRAPH-002")
        self.assertEqual([item["id"] for item in mst_items], ["ds-mst"])

    def test_verify_all_passes_for_both_source_and_plugin_assets(self) -> None:
        src_dir = REPO / "src" / "shared" / "assets" / "visualizers"
        plugin_dir = REPO / "plugins" / "kaoyan-408" / "assets" / "visualizers"
        for target in (src_dir, plugin_dir):
            with self.subTest(directory=str(target)):
                report = vd.verify_all(assets_dir=target)
                self.assertTrue(report["valid"], report["errors"])
                self.assertEqual(report["checked"], 34)

    def test_export_writes_offline_utf8_lf_html_and_blocks_overwrite_of_assets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "exported" / "surfaces-3d.html"
            res = vd.export_visualizer("math-3d-surfaces", out)
            self.assertEqual(res["topic"], "math-3d-surfaces")
            self.assertEqual(res["dimension"], "3d")
            raw = out.read_bytes()
            self.assertEqual(len(raw), res["bytes"])
            self.assertNotIn(b"\r", raw)
            self.assertIn(b"<canvas", raw)

            with self.assertRaises(vd.VisualizerError):
                vd.export_visualizer("unknown-topic", out)

            plugin_asset = REPO / "plugins" / "kaoyan-408" / "assets" / "visualizers" / "ds-mst.html"
            with self.assertRaises(vd.VisualizerError):
                vd.export_visualizer("ds-mst", plugin_asset)

    def test_cli_list_and_verify(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-B", str(REPO / "scripts" / "visual_demos.py"), "list", "--dimension", "3d"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            check=True,
        )
        items = json.loads(proc.stdout)
        self.assertEqual(len(items), 3)

        verify_proc = subprocess.run(
            [sys.executable, "-B", str(REPO / "scripts" / "visual_demos.py"), "verify"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            check=True,
        )
        self.assertTrue(json.loads(verify_proc.stdout)["valid"])


if __name__ == "__main__":
    unittest.main()
