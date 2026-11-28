"""Prepare a blinded first-pass comparison only when all three native arms have actual replies."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import secrets

from candidate_eval import read


def blind(observations):
    if len(observations) != 3 or {x["arm"] for x in observations} != {"candidate", "legacy", "empty"}:
        raise ValueError("require one complete natural run per arm")
    controls = ["caseId", "inputsHash", "host", "cli", "model", "reasoningEffort", "toolProfile"]
    if any(name not in run for run in observations for name in controls):
        raise ValueError("missing native control evidence")
    settings = [{name: run[name] for name in controls} for run in observations]
    if settings[0] != settings[1] or settings[1] != settings[2] or settings[0]["caseId"] != "PAIRED":
        raise ValueError("the arms have incompatible controls")
    for run in observations:
        if (run["status"] != "captured-ungraded" or not run["sandboxPreflight"]["passed"]
                or not run["authenticated"] or run["mode"] != "native-auto"):
            raise ValueError("a preflight or failed arm cannot be scored as a comparison")
        turns = run["turns"]
        if ([t["turn"] for t in turns] != [1, 2, 3] or not all(t["answer"] and t["exitCode"] == 0 for t in turns)
                or len({t["realSessionId"] for t in turns}) != 1 or not turns[0]["realSessionId"]):
            raise ValueError("all three real replies must belong to one session in each arm")
    if len({run["turns"][0]["realSessionId"] for run in observations}) != 3:
        raise ValueError("paired arms must use distinct native sessions")
    if len({tuple(t["userInputHash"] for t in run["turns"]) for run in observations}) != 1:
        raise ValueError("actual per-turn prompts differ")
    ordered = list(observations)
    secrets.SystemRandom().shuffle(ordered)
    responses, key = [], []
    for index, run in enumerate(ordered, 1):
        label = "set-" + str(index)
        responses.append({"label": label, "replies": [t["answer"] for t in run["turns"]]})
        key.append({"label": label, "arm": run["arm"], "runId": run["runId"],
                    "traceHashes": [t["traceHash"] for t in run["turns"]]})
    return responses, key


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations", nargs=3, type=Path)
    p.add_argument("--blind", required=True, type=Path, help="new reviewer-visible directory")
    p.add_argument("--key", required=True, type=Path, help="new file outside the reviewer directory")
    args = p.parse_args()
    if args.key.resolve().is_relative_to(args.blind.resolve()):
        p.error("the scoring key must be outside the blinded directory")
    responses, key = blind([read(path) for path in args.observations])
    if args.blind.exists() or args.key.exists():
        p.error("use new destinations for a new comparison")
    args.blind.mkdir()
    (args.blind / "anonymous-replies.json").write_text(json.dumps(responses, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    args.key.write_text(json.dumps(key, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
