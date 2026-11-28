"""Regression checks for score-only routing and withheld student inputs."""
import json
from pathlib import Path
import runpy
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = runpy.run_path(str(ROOT / "eval/vNext-acceptance/candidate_eval.py"))
CASES = MODULE["catalog"]()


class CandidateAcceptanceInputs(unittest.TestCase):
    def test_historical_36_cases_43_turns_remain_unmodified(self):
        old = {k: v for k, v in CASES.items() if v["historical"]}
        self.assertEqual(len(old), 36)
        self.assertEqual(sum(len(x["rubrics"]) for x in old.values()), 43)
        self.assertEqual(old["G06-A"]["rubrics"][0]["expectedMode"], "concept")
        self.assertEqual(old["N17-04-A"]["rubrics"][1]["expectedMode"], "concept")
        self.assertEqual(old["N17-04-B"]["rubrics"][1]["expectedMode"], "calculation")

    def test_two_positives_and_neighbor_negative_for_each_new_capability(self):
        skills = set()
        for family in ["variant", "written", "map", "diff"]:
            group = [c for c in CASES.values() if c["family"] == family]
            positive = [c["rubrics"][0]["expectedPrimary"] for c in group if c["kind"] == "positive"]
            negative = [c["rubrics"][0]["expectedPrimary"] for c in group if c["kind"] == "negative"]
            self.assertEqual(len(positive), 2)
            self.assertEqual(len(set(positive)), 1)
            self.assertEqual(len(negative), 1)
            self.assertNotEqual(positive[0], negative[0])
            skills.add(positive[0])
        self.assertEqual(len(skills), 4)

    def test_natural_turn_projection_never_emits_score_or_future_message(self):
        for key, case in CASES.items():
            for i, expected in enumerate(case["projected"]["messages"], 1):
                result = MODULE["model_input"](CASES, key, i)
                self.assertEqual(set(result), {"message", "materials"})
                self.assertEqual(result["message"], expected)
                self.assertEqual(set(result["message"]), {"role", "content"})
                self.assertNotIn("expectedMode", json.dumps(result))
        for i in [0, 4]:
            with self.assertRaises(ValueError):
                MODULE["model_input"](CASES, "PAIRED", i)

    def test_archive_and_candidate_have_separate_route_views(self):
        view = MODULE["score_view"](CASES)
        self.assertTrue(all("projected" not in case for case in view.values()))
        routes = MODULE["ROUTES"]
        self.assertEqual(len(routes), 17)
        self.assertEqual(len({v[0] for v in routes.values()}), 11)
        self.assertEqual(sum(k != v[0] for k, v in routes.items()), 8)
        seen = {turn["expectedPrimary"] for c in view.values() for turn in c["rubrics"]}
        self.assertEqual(len(seen), 15)
        self.assertEqual([t["expectedMode"] for t in view["MULTI-STUDY"]["rubrics"]],
                         ["plan", "session", "diagnose"])
        self.assertEqual([t["expectedMode"] for t in view["MULTI-PAPER"]["rubrics"]],
                         ["discover", "analyze"])

    def test_permissions_preserve_absolute_paths_and_anonymous_pairing_requires_real_sessions(self):
        directory = ROOT / "eval/vNext-acceptance"
        saved_path = sys.path[:]
        try:
            sys.path.insert(0, str(directory))
            native = runpy.run_path(str(directory / "native_case.py"))
            blind = runpy.run_path(str(directory / "blind_paired.py"))["blind"]
        finally:
            sys.path[:] = saved_path
        mapping = {":minimal": "read", ":workspace_roots": "read", "/tmp/a.b": "read"}
        encoded = native["config_args"]({"permissions.k408.filesystem": mapping})
        self.assertEqual(tomllib.loads(encoded[1])["permissions"]["k408"]["filesystem"], mapping)
        arms = []
        for arm in ("candidate", "legacy", "empty"):
            turns = [dict(turn=i, realSessionId=arm, exitCode=0, answer="fixture reply",
                          userInputHash=str(i), traceHash="fixture") for i in (1, 2, 3)]
            arms.append(dict(arm=arm, caseId="PAIRED", inputsHash="fixture", host="fixture", cli="fixture",
                             model="fixture", reasoningEffort="medium", toolProfile={"webSearch": "disabled"},
                             status="captured-ungraded", authenticated=True, mode="native-auto",
                             sandboxPreflight={"passed": True}, runId=arm, turns=turns))
        anonymized, key = blind(arms)
        self.assertEqual(len(key), 3)
        self.assertTrue(all(set(row) == {"label", "replies"} for row in anonymized))
        arms[1]["turns"][1]["realSessionId"] = "unrelated-session"
        with self.assertRaises(ValueError):
            blind(arms)

if __name__ == "__main__":
    unittest.main()
