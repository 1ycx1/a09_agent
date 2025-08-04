# tests/test_day2.py
import json
import os
import time
from pathlib import Path

import pytest

from sandbox.sandbox_manager import (
    exec_in_sandbox,
    _is_safe,
    _build_workspace,
    _cleanup,
)


# ---------- 1. 正常执行：stdout + JSON ----------
SAFE_JSON = r"""
import json, sys
print("hi", flush=True)
json.dump({"val": 42}, open("result.json", "w"))
"""

def test_safe_exec_json():
    res = exec_in_sandbox(SAFE_JSON)
    # 成功路径不应带 error
    assert "error" not in res
    # stdout 精确匹配
    assert res["stdout"].strip() == "hi"
    # result.json 被解析合并
    assert res.get("val") == 42


# ---------- 2. 图片收集 ----------
SAFE_IMG = r"""
# 生成一个空 png（不依赖 matplotlib）
open("plot.png", "wb").write(b"\x89PNG\r\n\x1a\n")
"""

def test_image_collect():
    res = exec_in_sandbox(SAFE_IMG)
    assert "error" not in res
    # images 数组包含文件名
    assert "images" in res and "plot.png" in res["images"]


# ---------- 3. 黑名单拦截 ----------
UNSAFE_IMPORT = "import os\nprint('hack')"

def test_block_blacklist():
    res = exec_in_sandbox(UNSAFE_IMPORT)
    assert "error" in res and "Unsafe import" in res["error"]


# ---------- 4. 超时 ----------
TIMEOUT_CODE = "while True: pass"

def test_timeout():
    res = exec_in_sandbox(TIMEOUT_CODE)
    assert "TIMEOUT" in res["error"]


# ---------- 5. 清理函数 ----------
def test_cleanup():
    wd = _build_workspace("print(1)")
    assert wd.exists()
    _cleanup(wd)
    assert not wd.exists()


# ---------- 6. _is_safe() 直接验证 ----------
@pytest.mark.parametrize(
    "code, expected",
    [
        ("import math\nprint(1)", True),
        ("import os\nprint(1)", False),
        ("from subprocess import Popen", False),
    ],
)
def test_is_safe(code, expected):
    assert _is_safe(code) is expected
