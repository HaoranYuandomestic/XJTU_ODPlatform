#!/usr/bin/env python
"""未安装包时可使用的 reset 开发期入口。"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "apps" / "platform" / "src"))

from od_platform.cli.reset_project import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
