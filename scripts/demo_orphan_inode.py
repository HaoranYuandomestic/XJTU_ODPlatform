#!/usr/bin/env python
"""Linux/macOS 演示：打开的业务日志被删除后会变成孤儿 inode。"""

import os
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LOGGING_DIR = REPO_ROOT / "apps" / "platform" / "logging"


def main() -> None:
    LOGGING_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOGGING_DIR / "demo_orphan.log"
    with log_path.open("w", encoding="utf-8") as file_handle:
        file_handle.write("step 1: log opened OK\n")
        file_handle.flush()
        pid, file_descriptor = os.getpid(), file_handle.fileno()
        print(f"PID={pid}, FD={file_descriptor}, log={log_path}")
        print(f"另开终端查看：ls -l /proc/{pid}/fd/{file_descriptor}")
        input("按回车删除业务日志目录... ")
        shutil.rmtree(LOGGING_DIR)
        print("已删除目录；Linux/macOS 上 fd 仍可写但路径会显示 (deleted)。")
        input("再次查看 fd 后按回车，写入孤儿 fd... ")
        file_handle.write("step 2: this write goes to an orphan inode\n")
        file_handle.flush()
        print(f"写入没有报错，但 {log_path} 已不存在。")


if __name__ == "__main__":
    main()
