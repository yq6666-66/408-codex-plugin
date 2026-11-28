"""Build the candidate score-side view and export a single user turn separately."""
from __future__ import annotations

import argparse
import hashlib
import json
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FULL17 = ROOT / "eval/v2.8-acceptance/full17"
HISTORICAL = ("baseline-derived-cases.json", "natural-cases.json")
EXPORTER = runpy.run_path(str(FULL17 / "export_inputs.py"))["export_case"]

# (new public entry, internal teaching mode). These mappings never enter a user prompt.
ROUTES = {
    "408-error-diagnosis": ("kaoyan-408-tutor", "first-error"),
    "408-concept-followup": ("kaoyan-408-tutor", "concept"),
    "408-calculation-check": ("kaoyan-408-tutor", "calculation"),
    "kaoyan-408-tutor": ("kaoyan-408-tutor", "explain"),
    "kaoyan-408-planner": ("kaoyan-study-cycle", "plan"),
    "kaoyan-review-executor": ("kaoyan-study-cycle", "session"),
    "kaoyan-progress-diagnostician": ("kaoyan-study-cycle", "diagnose"),
    "kaoyan-past-paper-searcher": ("kaoyan-past-paper", "discover"),
    "kaoyan-past-paper-analyst": ("kaoyan-past-paper", "analyze"),
    "kaoyan-error-loop-coach": ("kaoyan-error-loop-coach", "retest"),
    "kaoyan-mock-exam-coach": ("kaoyan-mock-exam-coach", "mock"),
    "kaoyan-math-coach": ("kaoyan-math-coach", "coach"),
    "kaoyan-english-coach": ("kaoyan-english-coach", "coach"),
    "kaoyan-politics-coach": ("kaoyan-politics-coach", "coach"),
    "kaoyan-material-study-assistant": ("kaoyan-material-study-assistant", "study-material"),
    "kaoyan-official-info-researcher": ("kaoyan-official-info-researcher", "verify"),
    "kaoyan-admissions-researcher": ("kaoyan-admissions-researcher", "research"),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def catalog():
    result = {}
    for path in [*(FULL17 / name for name in HISTORICAL), HERE / "additions.json"]:
        doc = read(path)
        for case in doc["cases"]:
            case_id = case["id"]
            if case_id in result:
                raise ValueError(f"duplicate case {case_id}")
            projected = EXPORTER(doc, case_id, material_root=FULL17 / "materials")
            original = case["reviewOnly"]["perTurn"]
            if len(original) != len(projected["messages"]):
                raise ValueError(f"turn count mismatch for {case_id}")
            historical = path.parent == FULL17
            reviewed = []
            for index, item in enumerate(original):
                old = item["expectedPrimary"]
                if historical:
                    primary, mode = ROUTES[old]
                    if (case_id, index) == ("N17-04-A", 1):
                        mode = "concept"
                else:
                    primary, mode = old, item["expectedMode"]
                reviewed.append({
                    "turn": index + 1, "expectedPrimary": primary, "expectedMode": mode,
                    "previousExpectedPrimary": old if historical else None,
                    "checks": {k: v for k, v in item.items()
                               if k not in {"expectedPrimary", "expectedMode", "allowedSecondarySkills"}},
                    "allowedSecondaryEntries": sorted({ROUTES[k][0] for k in item.get("allowedSecondarySkills", [])}),
                })
            # Bind the human inputs and the actual bytes of every referenced synthetic material.
            material_hashes = {}
            for ref in projected["materials"]:
                relative = Path(ref["path"]).relative_to("materials")
                material = FULL17 / "materials" / relative
                files = sorted(material.rglob("*")) if material.is_dir() else [material]
                for file in files:
                    if file.is_file():
                        material_hashes[file.relative_to(FULL17 / "materials").as_posix()] = sha(file.read_bytes())
            digest = sha(json.dumps([projected, material_hashes], ensure_ascii=False,
                                    sort_keys=True, separators=(",", ":")).encode("utf-8"))
            result[case_id] = {
                "source": str(path.relative_to(ROOT).as_posix()), "sourceSha256": sha(path.read_bytes()),
                "historical": historical, "profile": case.get("environmentProfile", "ordinary"),
                "family": case.get("family", "historical"), "kind": case.get("kind", "regression"),
                "inputsHash": digest, "projected": projected, "rubrics": reviewed,
            }
    return result


def score_view(cases):
    return {key: {field: value for field, value in case.items() if field != "projected"}
            for key, case in cases.items()}


def model_input(cases, case_id, turn):
    selected = cases[case_id]["projected"]
    if not 1 <= turn <= len(selected["messages"]):
        raise ValueError("user turn must be an in-range one-based index")
    return {"message": selected["messages"][turn-1], "materials": selected["materials"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("score-view")
    sub.add_parser("list")
    show = sub.add_parser("input")
    show.add_argument("case_id")
    show.add_argument("--turn", type=int, default=1)
    args = parser.parse_args()
    cases = catalog()
    if args.action == "input":
        try:
            obj = model_input(cases, args.case_id, args.turn)
        except (KeyError, ValueError) as exc:
            parser.error(str(exc))
    elif args.action == "list":
        obj = {key: len(item["rubrics"]) for key, item in cases.items()}
    else:
        obj = score_view(cases)
    print(json.dumps(obj, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
