"""Bind an actual direct child response to a frozen prompt and recorded public tool events."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from candidate_eval import HERE, catalog, read, sha


def collect(root, manifest, run_id, agent, answer, grade, reason):
    cases = catalog()
    run = next(r for r in manifest["runs"] if r["runId"] == run_id)
    expected = cases[run["caseId"]]["rubrics"][0]
    directory = root / "cases" / run_id
    request = read(directory / "request.json")
    if (sha(request["user"].encode("utf-8")) != run["userInputSha256"]
            or request["candidateHash"] != manifest["candidateHash"] or run["skillId"] != request["skillId"]):
        raise ValueError("run does not match frozen input")
    source = read(answer)
    if (source.get("runId") != run_id or source.get("candidateHash") != run["candidateHash"]
            or source.get("agent") != agent):
        raise ValueError("child response and observation identity mismatch")
    raw = source["final"].encode("utf-8")
    if not raw.strip() or not source.get("utc") or source.get("answerSha256") != sha(raw):
        raise ValueError("record the real returned answer")
    tools, events, gaps = [], [], []
    evidence = root / "audit" / (run_id + ".jsonl")
    if evidence.exists():
        for line in evidence.read_bytes().splitlines():
            try:
                events.append(json.loads(line))
            except (UnicodeDecodeError, json.JSONDecodeError):
                gaps.append({"status": "unreadable parallel append", "bytes": len(line), "sha256": sha(line)})
    events += [read(path) for path in (root / "audit" / run_id).glob("*.json")]
    for event in sorted(events, key=lambda e: e["utc"]):
        if (event["runId"] != run_id or event["candidateHash"] != run["candidateHash"]
                or ("output" in event and sha(event["output"].encode("utf-8")) != event["outputSha256"])):
            raise ValueError("audit event binding mismatch")
        if event["operation"] != "probe":
            if event["operation"] == "read" and event["exitCode"] == 0:
                file = root / "snapshot" / event["arguments"][0]
                if sha(file.read_bytes()) != event["outputSha256"]:
                    raise ValueError("observed bytes differ from the frozen snapshot")
                event.pop("output", None)
            tools.append(event)
    reads = [r["arguments"][0] for r in tools if r["operation"] == "read" and r["exitCode"] == 0]
    skill_read = f"skills/{run['skillId']}/SKILL.md" in reads
    if grade == "pass" and not skill_read:
        raise ValueError("an explicit run cannot pass without reading the bound skill")
    calculational = [r for r in tools if r["operation"] in {"simulate", "card"}]
    return {
        "runId": run_id, "caseId": run["caseId"], "utc": datetime.now(timezone.utc).isoformat(),
        "candidateHash": run["candidateHash"], "inputsHash": run["userInputSha256"], "host": "Codex desktop subagent",
        "responseUtc": source["utc"], "model": source.get("model") or "unobserved",
        "mode": "direct-subagent", "agentId": agent, "user": request["user"], "expectedEntry": expected["expectedPrimary"],
        "expectedMode": expected["expectedMode"], "designatedSkill": run["skillId"],
        "observedSkill": run["skillId"] if skill_read else None,
        "readCandidateEntries": [p.split("/")[1] for p in reads
                                 if p.startswith("skills/") and p.endswith("/SKILL.md")],
        "entrySelection": "explicit", "reads": reads, "tools": tools,
        "firstScriptExit": (calculational[0]["exitCode"] if calculational else None),
        "recovered": bool(calculational and calculational[0]["exitCode"] != 0
                          and any(v["exitCode"] == 0 for v in calculational[1:])),
        "response": raw.decode("utf-8-sig"), "responseSha256": sha(raw),
        "behaviorGrade": grade, "observedBehavior": reason,
        "access": "Recorded gateway operations run in a read-only mount and disjoint PID/network/mount namespaces. The desktop actor also inherits host tools; gateway logs cover only gateway calls.",
        "auditGaps": gaps, "strictActorIsolation": "unverified", "naturalRoute": "not-applicable",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run_id")
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--manifest", type=Path, default=HERE / "direct-manifest.json")
    p.add_argument("--agent", required=True)
    p.add_argument("--answer", required=True, type=Path)
    p.add_argument("--grade", choices=["pass", "partial", "fail", "invalid-environment", "ungraded"], required=True)
    p.add_argument("--reason", required=True)
    p.add_argument("--output", type=Path, required=True)
    opts = p.parse_args()
    observed = collect(opts.root, read(opts.manifest), opts.run_id, opts.agent,
                       opts.answer, opts.grade, opts.reason)
    with opts.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(observed, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
