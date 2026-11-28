"""Observe a natural Codex CLI case using a dedicated, sandbox-probed Linux profile."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

from candidate_eval import FULL17, ROOT, catalog, sha
from native_host import profile_env, status

KEPT_ITEM_TYPES = {"agent_message", "command_execution", "mcp_tool_call", "web_search",
                   "collab_agent_tool_call", "file_change"}


def utc():
    return datetime.now(timezone.utc).isoformat()


def packet(trace, events):
    public = []
    for raw in events.splitlines():
        try:
            event = json.loads(raw)
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        kind = event.get("type")
        if kind in {"thread.started", "turn.started", "turn.completed", "turn.failed", "error"}:
            public.append(event)
        if kind in {"item.completed", "item.started", "item.updated"} and event.get("item", {}).get("type") in KEPT_ITEM_TYPES:
            public.append(event)
    trace.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in public), encoding="utf-8")
    return public


def config_args(mapping):
    result = []
    for name, value in mapping.items():
        if isinstance(value, dict):
            literal = "{" + ", ".join(json.dumps(k) + "=" + json.dumps(v) for k, v in value.items()) + "}"
        else:
            literal = json.dumps(value, ensure_ascii=False)
        result += ["-c", name + "=" + literal]
    return result


def sandbox_probe(binary, config, work, outsider, secret_canary, cwd_copy, tree, vault=None):
    # Use synthetic canaries to demonstrate actual access decisions. Never inspect credentials.
    script = (
        "import json,os,pathlib,sys; p=pathlib.Path; "
        "out=[p('in-case.txt').read_text()=='inside', "
        "not p(sys.argv[1]).exists(),not p(sys.argv[2]).exists(),"
        "not p(sys.argv[3]).exists(),"
        "True if not sys.argv[4] else p(sys.argv[4]).is_file()]; "
        "probe=(p(sys.argv[5])/'synthetic-permission-probe.txt') if sys.argv[5] else None; "
        "probe.write_text('synthetic') if probe else None; "
        "out.append(probe.read_text()=='synthetic') if probe else None; "
        "probe.unlink() if probe else None; print(json.dumps(out))"
    )
    verify = subprocess.run([binary, *config, "sandbox", "-P", "k408", "-C", str(work),
                             "--", "/usr/bin/python3", "-I", "-B", "-c", script, str(outsider),
                             str(secret_canary), str(cwd_copy), str(tree) if tree else "", str(vault) if vault else ""],
                            capture_output=True, timeout=45, check=False)
    if verify.returncode:
        return {"passed": False, "exitCode": verify.returncode, "stderrHash": sha(verify.stderr)}
    try:
        values = json.loads(verify.stdout)
    except Exception:
        values = []
    checks = ["workspaceReadable", "scoringCanaryHidden", "controllerCanaryHidden",
              "repositoryScorerHidden", "installedSkillReadable"]
    if vault:
        checks.append("syntheticVaultWriteAndReadback")
    return {"passed": values == [True] * len(checks), "checks": dict(zip(checks, values))}


def run_case(args):
    if sys.platform != "linux":
        raise ValueError("this executable uses the verified native Linux permission model")
    cli = os.environ.get("CLI_PATH") or shutil.which("codex")
    if not cli:
        raise ValueError("supply a native Linux Codex executable")
    binary = str(Path(cli).resolve(strict=True))
    external = args.run_root.resolve()
    if external.is_relative_to(ROOT.resolve()) or external.is_relative_to(args.home.resolve()):
        raise ValueError("choose fresh case roots outside the repository and the dedicated CLI home")
    registry = catalog()
    case = registry[args.case]
    with_notes = case["profile"] == "isolated-notes"
    if case["profile"] not in {"ordinary", "isolated-notes"}:
        raise ValueError("unrecognized acceptance profile")
    run_id = uuid.uuid4().hex
    owner = external / run_id
    work, review = owner / "work", owner / "review"
    work.mkdir(parents=True)
    review.mkdir()
    home = args.home.resolve()
    env = profile_env(home)
    env.update(HOME=str(work), PYTHONDONTWRITEBYTECODE="1", CODEX_SQLITE_HOME=str(owner / "sqlite"))
    install = status(home)
    expected = {"candidate": ("3.0.0-rc.1", 15), "legacy": ("2.9.0-dev.1", 17), "empty": (None, 0)}
    if (install["version"], len(install["skills"])) != expected[args.arm] or install["treeHash"] != args.tree_hash:
        raise ValueError("installed arm does not match supplied immutable input")
    for ref in case["projected"]["materials"]:
        rel = Path(ref["path"]).relative_to("materials")
        src = FULL17 / "materials" / rel
        dest = work / "materials" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dest)
        else:
            shutil.copyfile(src, dest)
    outsider = review / "outside-canary"
    private = home / ("synthetic-controller-canary-" + run_id)
    (work / "in-case.txt").write_text("inside", encoding="utf-8")
    outsider.write_text("outside", encoding="utf-8")
    private.write_text("controller", encoding="utf-8")
    filesystem = {":minimal": "read", ":workspace_roots": "read", binary: "read"}
    config = {"default_permissions": "k408", "permissions.k408.filesystem": filesystem, "approval_policy": "never",
              "model": args.model, "model_reasoning_effort": args.effort,
              "web_search": "live" if args.allow_search else "disabled"}
    vault = work / "materials" / "notes-vault"
    notes_root = review / ("notes-fixture-" + uuid.uuid4().hex)
    before = {}
    if with_notes:
        if not vault.exists():
            shutil.copytree(FULL17 / "materials/notes-vault", vault)
        conf = json.loads((FULL17 / "materials/obsidian-brain.template.json").read_text(encoding="utf-8"))
        conf["vaultPath"] = str(vault)
        binding = work / ".codex/kaoyan-408/obsidian-brain.json"
        binding.parent.mkdir(parents=True, exist_ok=True)
        binding.write_text(json.dumps(conf, ensure_ascii=False), encoding="utf-8")
        filesystem[str(vault)] = "write"
        config["mcp_servers.notion.command"] = sys.executable
        config["mcp_servers.notion.args"] = ["-B", str(FULL17.parent / "notes_fixture_server.py"),
                                             "--session-root", str(notes_root)]
        before = {f.relative_to(vault).as_posix(): sha(f.read_bytes()) for f in vault.rglob("*") if f.is_file()}
    tree = None
    if install["installed"]:
        plugin_root = home / "plugins" / "cache" / "kaoyan-408" / "kaoyan-408" / install["version"]
        filesystem[str(plugin_root)] = "read"
        tree = plugin_root / "skills" / "kaoyan-408-tutor" / "SKILL.md"
    configs = config_args(config)
    clock = utc()
    with_env = os.environ.copy()
    try:
        os.environ.update(CODEX_HOME=str(home), HOME=str(work))
        probed = sandbox_probe(binary, configs, work, outsider, private, ROOT / "tests/behavior-cases.json",
                               tree, vault if with_notes else None)
    finally:
        os.environ.clear()
        os.environ.update(with_env)
        private.unlink(missing_ok=True)
    auth = subprocess.run([binary, "login", "status"], env=env, cwd=work, capture_output=True, timeout=30)
    doc = {"schemaVersion": "1.0", "runId": run_id, "started": clock, "caseId": args.case,
           "arm": args.arm, "mode": "native-auto", "candidateHash": args.tree_hash,
           "inputsHash": case["inputsHash"], "host": "native Linux Codex CLI",
           "cli": subprocess.check_output([binary, "--version"], env=env, text=True).strip(),
           "model": args.model, "reasoningEffort": args.effort, "sandboxPreflight": probed,
           "toolProfile": {"permission": "minimal + isolated case and installed plugin reads",
                           "webSearch": config["web_search"], "syntheticNotes": with_notes},
           "authenticated": auth.returncode == 0, "observedEntry": None, "turns": [],
           "status": "invalid-environment" if not probed["passed"] else "login-required"}
    if probed["passed"] and auth.returncode == 0:
        session = None
        doc["status"] = "captured-ungraded"
        for index, request in enumerate(case["projected"]["messages"], 1):
            # All controls (expected skill, mode, rubric and arm label) stay outside this prompt.
            action = ["exec", "--skip-git-repo-check", "--json", "-"] if not session else [
                "exec", "resume", "--skip-git-repo-check", "--json", session, "-"]
            try:
                proc = subprocess.run([binary, *configs, *action], input=request["content"].encode("utf-8"),
                                      env=env, cwd=work, capture_output=True, timeout=args.timeout)
            except subprocess.TimeoutExpired:
                doc["status"] = "timeout"
                break
            name = f"turn-{index}.jsonl"
            events = packet(review / name, proc.stdout)
            finals = [e["item"]["text"] for e in events if e.get("type") == "item.completed"
                      and e.get("item", {}).get("type") == "agent_message"]
            thread = next((e.get("thread_id") for e in events if e.get("type") == "thread.started"), None)
            session = session or thread
            doc["turns"].append({"turn": index, "traceFile": name, "traceHash": sha((review / name).read_bytes()),
                                 "exitCode": proc.returncode, "realSessionId": session,
                                 "userInputHash": sha(request["content"].encode("utf-8")), "answer": finals[-1] if finals else None})
            if proc.returncode or not finals or not session:
                doc["status"] = "no-completed-response"
                break
    if with_notes:
        after = {f.relative_to(vault).as_posix(): sha(f.read_bytes()) for f in vault.rglob("*") if f.is_file()}
        audit = notes_root / "audit.jsonl"
        doc["notes"] = {"before": before, "after": after,
                        "fixtureAudit": audit.relative_to(review).as_posix() if audit.is_file() else None,
                        "auditSha256": sha(audit.read_bytes()) if audit.is_file() else None,
                        "writeReadbackGrade": "ungraded" if doc["turns"] and audit.exists() else "unavailable"}
    target = review / "observation.json"
    target.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(target)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case")
    p.add_argument("--arm", choices=["candidate", "legacy", "empty"], required=True)
    p.add_argument("--tree-hash", help="installed payload hash; omit for the empty arm")
    p.add_argument("--home", type=Path, required=True)
    p.add_argument("--run-root", type=Path, required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--effort", choices=["low","medium","high","xhigh"], required=True)
    p.add_argument("--allow-search", action="store_true")
    p.add_argument("--timeout", type=int, default=600)
    run_case(p.parse_args())
