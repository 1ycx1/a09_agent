# sandbox/config.py
MEMORY_LIMIT   = "1g"
CPU_LIMIT      = "1"
TIMEOUT_SEC    = 30
PID_LIMIT      = "128"
IMAGE_TAG      = "a09-sandbox:latest"

BLACKLIST_MODS = {"os", "sys", "socket", "subprocess", "shutil", "requests"}
