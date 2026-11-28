"""Run an individual explicit-skill observation through a read-only OS snapshot."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
BWRAP = "/var/tmp/kaoyan408-v032-tools/bwrap/usr/bin/bwrap"


def wsl_path(path):
    if os.name != "nt":
        return str(path.resolve())
    p = path.resolve()
    return "/mnt/" + p.drive[0].lower() + "/" + "/".join(p.parts[1:])


def checked_relative(value):
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or any(p in {"..", "."} for p in path.parts) or "\\" in value:
        raise ValueError("use a relative path inside the study snapshot")
    return "/plugin/" + path.as_posix()


def shell_command(op, args):
    if op == "probe" and not args:
        return ["/usr/bin/python3", "-I", "-B", "-c",
                "import os, pathlib, json; p=pathlib.Path('/plugin/skills'); "
                "print(json.dumps({'pluginPresent':p.is_dir(),'pluginReadOnly':bool(os.statvfs(p).f_flag & os.ST_RDONLY),"
                "'homeMasked':not pathlib.Path('/home').exists(),'hostMasked':not pathlib.Path('/mnt').exists(),"
                "'rootHomeMasked':not pathlib.Path('/root').exists(),"
                "'caps':next(x.split()[1] for x in pathlib.Path('/proc/self/status').read_text().splitlines() if x.startswith('CapEff:'))}))"]
    if op == "read" and len(args) == 1:
        return ["/usr/bin/cat", "--", checked_relative(args[0])]
    if op == "list" and len(args) == 1:
        return ["/usr/bin/ls", "-1", "--", checked_relative(args[0])]
    if op in {"simulate", "card"} and args:
        if any("--html" in arg for arg in args):
            raise ValueError("this read-only test uses JSON output only")
        name = "study_simulator.py" if op == "simulate" else "knowledge_cards.py"
        return ["/usr/bin/python3", "-I", "-B", "/plugin/scripts/" + name, *args]
    raise ValueError("use probe, read PATH, list PATH, simulate ARGS, or card ARGS")


def execute(task_dir, op, args):
    descriptor = json.loads((task_dir / "request.json").read_text(encoding="utf-8"))
    snapshot = HERE / "snapshot"
    cmd = [BWRAP, "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--cap-drop", "ALL",
           "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
           "--symlink", "usr/lib64", "/lib64", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
           "--dir", "/work", "--ro-bind", wsl_path(snapshot), "/plugin", "--chdir", "/work",
           "--setenv", "LANG", "C.UTF-8", "--setenv", "PATH", "/usr/bin:/bin", "--remount-ro", "/", "--"]
    cmd.extend(shell_command(op, args))
    launcher = ["wsl.exe", "-d", "Ubuntu", "--exec"] if os.name == "nt" else []
    result = subprocess.run([*launcher, *cmd], stdin=subprocess.DEVNULL, capture_output=True, timeout=45)
    visible = result.stdout if result.returncode == 0 else result.stderr
    observed = {"utc": datetime.now(timezone.utc).isoformat(), "runId": descriptor["runId"],
                "candidateHash": descriptor["candidateHash"], "operation": op, "arguments": args,
                "exitCode": result.returncode, "outputBytes": len(visible),
                "outputSha256": hashlib.sha256(visible).hexdigest()}
    # Keep public tool responses on the grading side, outside the sandbox mount.
    if result.returncode == 0:
        observed["output"] = visible.decode("utf-8")
    audit = HERE / "audit" / descriptor["runId"]
    audit.mkdir(parents=True, exist_ok=True)
    with (audit / (uuid.uuid4().hex + ".json")).open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(observed, ensure_ascii=False) + "\n")
    sys.stdout.buffer.write(visible)
    return result.returncode


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("usage: direct_gateway.py TASK_DIRECTORY probe|read|list|simulate|card ...")
    task = Path(sys.argv[1]).resolve(strict=True)
    if task.parent != (HERE / "cases").resolve() or not task.name.isalnum():
        raise SystemExit("unknown task directory")
    raise SystemExit(execute(task, sys.argv[2], sys.argv[3:]))
