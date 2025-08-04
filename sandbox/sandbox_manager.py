# sandbox/sandbox_manager.py
import os 
import ast, json, shutil, subprocess, tempfile, textwrap
from pathlib import Path
from .config import (
    BLACKLIST_MODS,
    MEMORY_LIMIT,
    CPU_LIMIT,
    PID_LIMIT,
    TIMEOUT_SEC,
    IMAGE_TAG,
)

# ---------- ① 黑名单检查 ----------
def _is_safe(code: str) -> bool:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            name = getattr(n, 'module', None) or ','.join(a.name for a in getattr(n, 'names', []))
            base = name.split('.')[0]
            if base in BLACKLIST_MODS:
                return False
    return True

# ---------- ② 写入临时目录 ----------
def _build_workspace(code: str) -> Path:
    workdir = Path(tempfile.mkdtemp(prefix="job-"))
    (workdir / "task.py").write_text(textwrap.dedent(code).strip() + "\n", encoding="utf-8")
    return workdir

def _run_container(workdir: Path) -> tuple[str, str, int]:
    import os

    host_path = workdir.resolve().as_posix()           # D:/foo/bar -> D:/foo/bar
    if os.name == "nt":                                # Windows: D:/... -> /d/...
        host_path = "/" + host_path[0].lower() + host_path[2:]

    cmd = [
        "docker", "run", "--rm",
        "--network", "none",
        "--memory", MEMORY_LIMIT, "--cpus", CPU_LIMIT,
        "--pids-limit", PID_LIMIT,
        "--security-opt", "no-new-privileges",
        "-v", f"{host_path}:/workspace:rw",
        "-w", "/workspace",
        IMAGE_TAG,
        "task.py",             # ← 另一个独立元素
    ]

    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=TIMEOUT_SEC
        )
        return proc.stdout, proc.stderr, proc.returncode
    except subprocess.TimeoutExpired as e:
        return e.stdout or "", f"TIMEOUT>{TIMEOUT_SEC}s", -1

# ---------- ④ 收集 result.json / 图片 ----------
def _collect_result(workdir: Path) -> dict:
    result = {}
    rp = workdir / "result.json"
    if rp.exists():
        try:
            result = json.loads(rp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            result = {"error": f"JSONDecodeError: {e}"}
    imgs = [f.name for f in workdir.glob("*.png")]
    if imgs:
        result["images"] = imgs
    return result

# ---------- ⑤ 清理工作目录 ----------
def _cleanup(workdir: Path):
    shutil.rmtree(workdir, ignore_errors=True)

# ---------- ⑥ 对外唯一调用 ----------
def exec_in_sandbox(code: str) -> dict:
    if not _is_safe(code):
        return {"error": "Unsafe import detected."}

    workdir = _build_workspace(code)
    stdout, stderr, rc = _run_container(workdir)
    result = _collect_result(workdir)
    _cleanup(workdir)

    if rc != 0 or "error" in result:
        return {"error": stderr or result.get("error", "Unknown"), "stdout": stdout}
    result["stdout"] = stdout
    return result
