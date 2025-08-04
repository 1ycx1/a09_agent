from sandbox.sandbox_manager import _is_safe, _build_workspace
import shutil, re

SAFE = "print('hello world')"
UNSAFE = "import os\nprint('hack')"

def test_is_safe():
    assert _is_safe(SAFE) is True
    assert _is_safe(UNSAFE) is False

def test_build_workspace():
    p = _build_workspace(SAFE)
    try:
        assert p.exists() and (p/"task.py").exists()
        content = (p/"task.py").read_text()
        assert re.search("hello world", content)
    finally:
        shutil.rmtree(p, ignore_errors=True)
