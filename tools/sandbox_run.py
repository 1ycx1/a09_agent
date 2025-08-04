# tools/sandbox_run.py
from sandbox.sandbox_manager import exec_in_sandbox

def sandbox_run(state: dict) -> dict:
    """
    LangGraph Tool：
      输入  state["generated_code"]
      输出  dict:
        - exec_error: bool
        - sandbox_result / detail / stdout
    """
    res = exec_in_sandbox(state["generated_code"])
    if "error" in res:
        return {
            "exec_error": True,
            "detail":     res["error"],
            "stdout":     res.get("stdout", "")
        }
    return {
        "exec_error": False,
        "sandbox_result": res
    }
