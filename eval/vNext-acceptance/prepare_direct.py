"""Freeze 15 direct prompts outside the scoring repository and a shareable run manifest."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import uuid

from candidate_eval import HERE, catalog, model_input, sha
from native_host import plugin_tree_digest

REPRESENTATIVE = ["PAIRED", "G02-A", "G05-B", "G01-B", "N17-05-A", "N17-06-B", "N17-06-A",
                  "P01", "T01", "G04-A", "G04-B", "V01", "W02", "M01", "D01"]
SUPPLEMENT = ["V02", "V03", "W01", "W03", "M02", "M03", "D02", "D03",
              "G06-A", "C01", "S01", "G03-A", "G05-A", "N17-06-A", "G04-B"]
NEGATIVE_TARGETS = {"V03": "kaoyan-variant-lab", "W03": "kaoyan-written-answer-rubric",
                    "M03": "kaoyan-mastery-map", "D03": "kaoyan-syllabus-diff"}


def json_new(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def prepare(root, snapshot, digest, *, supplement=False):
    checked = catalog()
    if root.exists() and not supplement:
        raise ValueError("use a fresh run-root outside the scoring repository")
    if root.resolve().is_relative_to(HERE.parents[1].resolve()):
        raise ValueError("the worker input root must be outside the repository")
    if any(p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction()) for p in snapshot.rglob("*")):
        raise ValueError("candidate must be a regular-file snapshot")
    blobs = {p.relative_to(snapshot).as_posix(): p.read_bytes() for p in snapshot.rglob("*") if p.is_file()}
    if plugin_tree_digest(blobs) != digest:
        raise ValueError("incorrect candidate snapshot")
    root.mkdir(parents=True, exist_ok=supplement)
    bundle = root / "snapshot"
    if not supplement:
        shutil.copytree(snapshot, bundle)
    if plugin_tree_digest({p.relative_to(bundle).as_posix(): p.read_bytes()
                           for p in bundle.rglob("*") if p.is_file()}) != digest:
        raise ValueError("copied snapshot changed")
    if not supplement:
        shutil.copyfile(HERE / "direct_gateway.py", root / "direct_gateway.py")
    gateway_hash = sha((root / "direct_gateway.py").read_bytes())
    result = []
    for case_id in (SUPPLEMENT if supplement else REPRESENTATIVE):
        case = checked[case_id]
        prompt = model_input(checked, case_id, 1)
        if prompt["materials"]:
            raise ValueError("direct sample requires separately staged synthetic material")
        skill = NEGATIVE_TARGETS.get(case_id, case["rubrics"][0]["expectedPrimary"])
        run = uuid.uuid4().hex[:16]
        task = root / "cases" / run
        task.mkdir(parents=True)
        user = prompt["message"]["content"]
        request = {"runId": run, "candidateHash": digest, "skillId": skill, "user": user}
        json_new(task / "request.json", request)
        result.append({"runId": run, "caseId": case_id, "skillId": skill, "turn": 1,
                       "userInputSha256": sha(user.encode("utf-8")), "candidateHash": digest,
                       "mode": "direct-subagent"})
    if not supplement and len({r["skillId"] for r in result}) != 15:
        raise ValueError("expected 15 distinct entry points")
    return {"schemaVersion": "1.0", "createdUtc": datetime.now(timezone.utc).isoformat(),
            "candidateHash": digest, "gatewayScriptSha256": gateway_hash, "rng": "uuid4", "runs": result}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("snapshot", type=Path)
    p.add_argument("hash")
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--supplement", action="store_true")
    args = p.parse_args()
    json_new(args.manifest, prepare(args.root, args.snapshot, args.hash, supplement=args.supplement))
