#!/usr/bin/env python
"""环境快照——OS / Python / PyTorch / CPU / GPU / 内存。"""

from __future__ import annotations

import logging
import os
import platform
import time

from od_platform.common.string_utils import pad_to_width

logger = logging.getLogger(__name__)


def _format_size(bytes_size) -> str:
    if not bytes_size or not isinstance(bytes_size, (int, float)):
        return "N/A"
    if bytes_size >= 1024**3:
        return f"{bytes_size / (1024**3):.2f} GB"
    if bytes_size >= 1024**2:
        return f"{bytes_size / (1024**2):.2f} MB"
    return f"{bytes_size / 1024:.2f} KB"


def get_basic_device_info() -> dict:
    """返回结构化的环境信息字典，第三方库均以软依赖方式处理。"""
    cpu_name = platform.processor() or platform.machine() or "Unknown CPU"
    cpu_cores = os.cpu_count() or "Unknown"
    try:
        import psutil

        memory = psutil.virtual_memory()
        total_ram, available_ram, ram_usage = (
            _format_size(memory.total),
            _format_size(memory.available),
            f"{memory.percent:.1f}%",
        )
    except ImportError:
        total_ram, available_ram, ram_usage = "Unknown (psutil 未安装)", "Unknown", "Unknown"
    try:
        import torch

        torch_version, cuda_available = torch.__version__, torch.cuda.is_available()
        gpu_count, torch_module = (torch.cuda.device_count() if cuda_available else 0), torch
    except ImportError:
        torch_version, cuda_available, gpu_count, torch_module = (
            "Unknown (torch 未安装)",
            False,
            0,
            None,
        )
    try:
        from ultralytics import __version__ as ultralytics_version
    except ImportError:
        ultralytics_version = "Unknown (ultralytics 未安装)"
    gpu_info = {"CUDA可用": cuda_available, "GPU数量": gpu_count}
    if cuda_available and torch_module is not None:
        for index in range(gpu_count):
            gpu_info[f"GPU_{index}"] = torch_module.cuda.get_device_name(index)
            gpu_info[f"GPU_{index}_显存"] = _format_size(
                torch_module.cuda.get_device_properties(index).total_memory
            )
    return {
        "系统信息": {
            "操作系统": f"{platform.system()} {platform.release()} ({platform.machine()})",
            "主机名": platform.node(),
            "Python版本": platform.python_version(),
            "PyTorch版本": torch_version,
            "Ultralytics版本": ultralytics_version,
            "当前时间": time.strftime("%Y-%m-%d %H:%M:%S"),
        },
        "CPU信息": {"CPU型号": cpu_name, "核心数": cpu_cores},
        "内存信息": {"总内存": total_ram, "可用内存": available_ram, "使用率": ram_usage},
        "GPU信息": gpu_info,
    }


def log_device_info(target_logger: logging.Logger | None = None) -> dict:
    """将环境信息输出到 logger 并返回结构化数据。"""
    log = target_logger if target_logger is not None else logger
    info = get_basic_device_info()
    log.info("运行环境概览".center(60, "="))
    for category, details in info.items():
        log.info(category.center(60, "-"))
        for key, value in details.items():
            log.info("  %s: %s", pad_to_width(key, 16), value)
    return info
