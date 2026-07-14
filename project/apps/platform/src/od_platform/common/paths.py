#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""集中定义项目路径常量。"""

from pathlib import Path
from typing import List, Tuple

WORKSPACE_MARKER: str = ".odp-workspace"


def _find_workspace_root(start: Path, markers: Tuple[str, ...] = (WORKSPACE_MARKER,)) -> Path:
    """从 start 向上查找包含 marker 文件的 workspace 根目录。"""
    current = start.resolve()
    if current.is_file():
        current = current.parent
    for parent in [current, *current.parents]:
        for marker in markers:
            if (parent / marker).exists():
                return parent
    raise FileNotFoundError(
        f"找不到 workspace marker 文件 ({markers})。请确认仓库根存在 {WORKSPACE_MARKER} 文件。"
    )


ROOT_DIR: Path = _find_workspace_root(Path(__file__))
APP_DIR: Path = ROOT_DIR / "apps" / "platform"
DATA_DIR: Path = ROOT_DIR / "data"
MODELS_DIR: Path = ROOT_DIR / "models"
RUNS_DIR: Path = ROOT_DIR / "runs"
PRETRAINED_MODELS_DIR: Path = MODELS_DIR / "pretrained"
TRAINED_MODELS_DIR: Path = MODELS_DIR / "trained"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
CONFIGS_DIR: Path = APP_DIR / "configs"
LOGGING_DIR: Path = APP_DIR / "logging"
UNIT_TEST_DIR: Path = APP_DIR / "tests"
DOCS_DIR: Path = ROOT_DIR / "docs"
SCRIPTS_DIR: Path = ROOT_DIR / "scripts"


def get_dirs_to_initialize() -> List[Path]:
    """返回项目启动时需要确保存在的目录列表。"""
    return [
        DATA_DIR, RUNS_DIR, MODELS_DIR, PRETRAINED_MODELS_DIR, TRAINED_MODELS_DIR,
        RAW_DATA_DIR, PROCESSED_DATA_DIR, CONFIGS_DIR, LOGGING_DIR,
        UNIT_TEST_DIR, SCRIPTS_DIR, DOCS_DIR,
    ]


if __name__ == "__main__":
    print(f"ROOT_DIR (workspace) = {ROOT_DIR}")
    print(f"APP_DIR  (platform)  = {APP_DIR}")
    print(f"\n要初始化的目录共 {len(get_dirs_to_initialize())} 个:")
    for directory in get_dirs_to_initialize():
        print(f"  - {directory.relative_to(ROOT_DIR)}")
