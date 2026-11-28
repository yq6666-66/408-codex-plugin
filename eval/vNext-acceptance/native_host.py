"""Inspect or replace only the plugin in a dedicated local verification profile."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from candidate_eval import HERE, ROOT, sha

sys.path.insert(0, str(ROOT / "scripts"))
from release_payload import plugin_tree_digest

SELECTOR = "kaoyan-408@kaoyan-408"
MARKET = "kaoyan-408"
UPSTREAM = "yq6666-66/408-codex-plugin"


def profile_env(home):
    path = home.resolve()
    if path == (Path.home() / ".codex").resolve() or path.suffix == ".codex":
        raise ValueError("a dedicated evaluation profile is required")
    marker = path / "kaoyan-408-acceptance-profile"
    if not marker.is_file() or marker.read_text(encoding="utf-8").strip() != "v0.3.2":
        raise ValueError("initialize a separate profile before using installation commands")
    return {**os.environ, "CODEX_HOME": str(path)}


def initialize(home):
    home.mkdir(parents=True, exist_ok=True)
    if any(home.iterdir()):
        raise ValueError("initialize requires an empty directory")
    (home / "kaoyan-408-acceptance-profile").write_text("v0.3.2\n", encoding="utf-8")


def codex(home, args, *, check=True, timeout=240, workspace=None):
    # Pass the name of a native executable via CLI_PATH when several versions are installed.
    binary = os.environ.get("CLI_PATH") or shutil.which("codex.cmd" if os.name == "nt" else "codex")
    if not binary:
        raise ValueError("Codex CLI unavailable")
    env = profile_env(home)
    if workspace is not None:
        env.update(USERPROFILE=str(workspace), HOME=str(workspace))
    result = subprocess.run([binary, *args], cwd=workspace or home, env=env,
                            stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout, check=False)
    if check and result.returncode != 0:
        raise RuntimeError("Codex CLI operation failed: " + " ".join(args[:3]) + f" (exit {result.returncode})")
    return result


def native_json(home, args):
    return json.loads(codex(home, [*args, "--json"]).stdout)


def status(home):
    listing = native_json(home, ["plugin", "list"])
    installed = [p for p in listing["installed"] if p["pluginId"] == SELECTOR]
    if not installed:
        return {"installed": False, "enabled": False, "version": None, "skills": [], "treeHash": None}
    if len(installed) != 1:
        raise ValueError("expected exactly one evaluation plugin")
    plugin = installed[0]
    root = home / "plugins" / "cache" / MARKET / MARKET / plugin["version"]
    contents = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    if not contents or any(p.is_symlink() for p in root.rglob("*")):
        raise ValueError("installed tree unavailable or contains links")
    manifest = json.loads(contents[".codex-plugin/plugin.json"])
    if manifest["version"] != plugin["version"]:
        raise ValueError("host and installed manifest version mismatch")
    return {"installed": plugin["installed"], "enabled": plugin["enabled"],
            "version": manifest["version"], "treeHash": plugin_tree_digest(contents),
            "skills": sorted(p.parent.name for p in (root / "skills").glob("*/SKILL.md"))}


def discovery(home):
    installation = status(home)
    workspace = home / "synthetic-work"
    workspace.mkdir(exist_ok=True)
    probe = codex(home, ["debug", "prompt-input", "请看一道原创练习。"], workspace=workspace)
    prompt = json.loads(probe.stdout)
    texts = [segment["text"] for msg in prompt if msg.get("role") == "developer"
             for segment in msg.get("content", []) if isinstance(segment.get("text"), str)]
    # Published and proposed IDs are used only by the external observer after collection.
    visible = set()
    for text in texts:
        for line in text.splitlines():
            match = re.match(r"\s*[-*]\s+(?:kaoyan-408:)?((?:kaoyan-|408-)[a-z0-9-]+):", line)
            if match:
                visible.add(match.group(1))
    return {"schemaVersion": "1.0", "cli": codex(home, ["--version"]).stdout.decode().strip(),
            "utc": datetime.now(timezone.utc).isoformat(), "treeHash": installation["treeHash"],
            "version": installation["version"], "promptSha256": sha(probe.stdout),
            "visible": sorted(visible), "matchesInstalled": visible == set(installation["skills"]),
            "mechanism": "codex debug prompt-input; observed developer skill catalog",
            "modelSession": "not-started"}


def install(home, arm, *, candidate_market=None, candidate_hash=None):
    if arm == "candidate":
        if not candidate_market or not candidate_hash:
            raise ValueError("a frozen published-format local snapshot and expected plugin hash are required")
        candidate_root = candidate_market / "plugins" / MARKET
        blobs = {p.relative_to(candidate_root).as_posix(): p.read_bytes()
                 for p in candidate_root.rglob("*") if p.is_file()}
        if not blobs or plugin_tree_digest(blobs) != candidate_hash:
            raise ValueError("snapshot does not match expected candidate tree")
        source = [str(candidate_market.resolve())]
    elif arm in {"legacy", "stable"}:
        source = [UPSTREAM, "--ref", "v2.9.0-dev.1" if arm == "legacy" else "v2.8.0"]
    else:
        source = []
    initial = status(home)
    steps = []
    if initial["installed"]:
        native_json(home, ["plugin", "remove", SELECTOR])
        steps.append("plugin remove")
    markets = native_json(home, ["plugin", "marketplace", "list"])
    if MARKET in {m.get("marketplaceName") or m.get("name") for m in markets["marketplaces"]}:
        native_json(home, ["plugin", "marketplace", "remove", MARKET])
        steps.append("marketplace remove")
    if source:
        native_json(home, ["plugin", "marketplace", "add", *source])
        steps.append("marketplace add")
        native_json(home, ["plugin", "add", SELECTOR])
        steps.append("plugin add")
    final = status(home)
    expected_count = {"empty": 0, "stable": 17, "legacy": 17, "candidate": 15}[arm]
    expected_version = {"empty": None, "stable": "2.8.0", "legacy": "2.9.0-dev.1",
                        "candidate": "3.0.0-rc.1"}[arm]
    if (final["version"] != expected_version or len(final["skills"]) != expected_count
            or final["enabled"] != bool(source) or final["installed"] != bool(source)):
        raise ValueError("actual installed arm, version, or skill count differs from expectation")
    if arm == "candidate" and final["treeHash"] != candidate_hash:
        raise ValueError("installed candidate tree differs from the frozen snapshot")
    return {"schemaVersion": "1.0", "utc": datetime.now(timezone.utc).isoformat(),
            "cli": codex(home, ["--version"]).stdout.decode().strip(),
            "arm": arm, "steps": steps, "initialVersion": initial["version"], "state": final,
            "modelSession": "not-started"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "status", "discovery", "candidate", "legacy", "stable", "empty"])
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--candidate-hash")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.action == "init":
        initialize(args.home)
        return
    if args.action == "discovery":
        doc = discovery(args.home)
    elif args.action == "status":
        doc = status(args.home)
    else:
        doc = install(args.home, args.action, candidate_market=args.snapshot, candidate_hash=args.candidate_hash)
    raw = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="\n") as out:
            out.write(raw)
    else:
        print(raw, end="")


if __name__ == "__main__":
    main()
