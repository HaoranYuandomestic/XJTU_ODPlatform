#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""项目初始化脚本(v2：接入 paths 和 logger)。"""

import logging
from pathlib import Path
from typing import List

from od_platform.common.paths import ROOT_DIR, LOGGING_DIR, get_dirs_to_initialize
from od_platform.common.logging_utils import get_logger
from od_platform.common.performance_utils import time_it

LINE_WIDTH: int = 60
logger = logging.getLogger(__name__)


@time_it(iterations=1, name="项目初始化", logger_instance=logger)
def initialize_project() -> None:
    """初始化项目核心目录。"""
    get_logger(base_path=LOGGING_DIR, log_type="init_project", temp_log=False)
    logger.info("开始初始化项目核心目录".center(LINE_WIDTH, "="))
    logger.info("项目根目录: %s", ROOT_DIR)
    created: List[Path] = []
    existed: List[Path] = []
    for directory in get_dirs_to_initialize():
        relative = directory.relative_to(ROOT_DIR)
        if directory.exists():
            logger.info("目录已存在: %s", relative)
            existed.append(directory)
        else:
            try:
                directory.mkdir(parents=True, exist_ok=True)
                logger.info("成功创建: %s", relative)
                created.append(directory)
            except OSError as exc:
                logger.error("创建失败 %s: %s", relative, exc)
                raise SystemExit(1) from exc
    logger.info("初始化汇总".center(LINE_WIDTH, "="))
    logger.info("%s | %s | %s", "目录名称", "类别", "状态")
    logger.info("-" * LINE_WIDTH)
    logger.info("%s | %s | %s", "data/raw", "共享数据", "新建" if created else "已存在")
    logger.info("%s | %s | %s", "apps/platform/configs", "端私有配置", "已存在")
    logger.info("%s | %s | %s", "runs", "运行现场", "新建" if created else "已存在")
    logger.info("=" * LINE_WIDTH)


if __name__ == "__main__":
    initialize_project()
