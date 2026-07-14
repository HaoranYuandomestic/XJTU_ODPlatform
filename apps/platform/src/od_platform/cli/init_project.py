#!/usr/bin/env python
"""项目自动初始化——目录创建、环境快照和数据集状态检查。"""

import logging
from pathlib import Path

from od_platform.common.logging_utils import get_logger
from od_platform.common.paths import LOGGING_DIR, RAW_DATA_DIR, ROOT_DIR, get_dirs_to_initialize
from od_platform.common.performance_utils import time_it
from od_platform.common.string_utils import format_table_row, format_table_separator
from od_platform.common.system_utils import log_device_info

LINE_WIDTH: int = 60
logger = logging.getLogger(__name__)


def _check_raw_data_status() -> list[str]:
    """检查 raw 数据目录状态并返回可读摘要。"""
    status: list[str] = []
    relative_raw = RAW_DATA_DIR.relative_to(ROOT_DIR)
    if not RAW_DATA_DIR.exists():
        logger.warning("原始数据集根目录不存在: %s", RAW_DATA_DIR)
        status.append(f"{relative_raw} 不存在 → 请创建并放入数据集")
    else:
        sub_dirs = sorted(path for path in RAW_DATA_DIR.iterdir() if path.is_dir())
        if sub_dirs:
            logger.info("原始数据集根目录就绪，检测到 %s 个数据集文件夹", len(sub_dirs))
            status.append(f"{relative_raw} 就绪（包含 {len(sub_dirs)} 个数据集）")
            status.extend(f"  • {path.name}" for path in sub_dirs)
            return status
        logger.warning("原始数据集根目录为空: %s", RAW_DATA_DIR)
        status.append(f"{relative_raw} 为空 → 请放入至少一个数据集")
    return status


@time_it(iterations=1, name="项目初始化", logger_instance=logger)
def initialize_project() -> None:
    """初始化项目核心目录，输出环境快照并检查原始数据目录。"""
    get_logger(base_path=LOGGING_DIR, log_type="init_project", temp_log=False)
    logger.info("开始初始化项目核心目录".center(LINE_WIDTH, "="))
    logger.info("项目核心目录为: %s", ROOT_DIR)

    log_device_info()
    logger.info("检查并创建项目核心目录".center(LINE_WIDTH, "="))
    created: list[Path] = []
    existed: list[Path] = []
    for directory in get_dirs_to_initialize():
        relative = directory.relative_to(ROOT_DIR)
        if directory.exists():
            existed.append(directory)
            logger.info("目录已存在: %s", relative)
            continue
        try:
            directory.mkdir(parents=True, exist_ok=True)
            created.append(directory)
            logger.info("成功创建: %s", relative)
        except OSError as exc:
            logger.error("创建失败 %s: %s", relative, exc)
            raise SystemExit(1) from exc

    raw_status = _check_raw_data_status()
    logger.info("项目初始化汇总".center(LINE_WIDTH, "="))
    widths, aligns = [30, 12], ["left", "right"]
    logger.info(format_table_row(["目录", "状态"], widths, aligns))
    logger.info(format_table_separator(widths))
    for directory in created:
        logger.info(
            format_table_row([str(directory.relative_to(ROOT_DIR)), "新建"], widths, aligns)
        )
    for directory in existed:
        logger.info(
            format_table_row([str(directory.relative_to(ROOT_DIR)), "已存在"], widths, aligns)
        )
    logger.info("原始数据目录状态:")
    for item in raw_status:
        logger.info("  - %s", item)
    logger.info("项目初始化完毕".center(LINE_WIDTH, "="))
    logger.info("下一步：把数据集放到 data/raw/ 下，然后运行数据转换脚本")


if __name__ == "__main__":
    initialize_project()
