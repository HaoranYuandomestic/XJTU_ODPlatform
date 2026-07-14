#!/usr/bin/env python
# @FileName  : performance_utils.py
# @Project   : ODPlatform
# @Function  : 性能测量工具——@time_it 装饰器

import logging
import time
from collections.abc import Callable
from functools import wraps

logger = logging.getLogger(__name__)


def time_it(
    iterations: int = 1,
    name: str | Callable[..., str] | None = None,
    logger_instance: logging.Logger = None,
):
    """通用执行时间测量装饰器。

    Args:
        iterations: 执行被装饰函数的次数，默认 1 次并记录耗时。
        name: None 使用函数名；str 使用固定名称；callable 根据运行参数动态取名。
        logger_instance: 可选的调用方 logger，便于日志显示准确来源。
    """
    if iterations < 1:
        raise ValueError("iterations 必须大于等于 1")

    log = logger_instance if logger_instance is not None else logger

    def _format_time_auto_unit(seconds: float) -> str:
        if seconds < 0.001:
            return f"{seconds * 1_000_000:.3f} 微秒"
        if seconds < 1.0:
            return f"{seconds * 1000:.3f} 毫秒"
        if seconds < 60:
            return f"{seconds:.2f} 秒"
        if seconds < 3600:
            minutes = seconds // 60
            remaining = seconds % 60
            return f"{minutes:.0f} 分钟 {remaining:.2f} 秒"
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remaining = seconds % 60
        return f"{hours:.0f} 小时 {minutes:.0f} 分钟 {remaining:.2f} 秒"

    def _resolve_name(func, args, kwargs) -> str:
        if callable(name):
            try:
                return name(*args, **kwargs)
            except Exception:
                log.warning("time_it: name() 计算失败，回退到 %s", func.__name__, exc_info=True)
                return func.__name__
        if name is not None:
            return name
        return func.__name__

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            display_name = _resolve_name(func, args, kwargs)
            total = 0.0
            result = None
            try:
                for _ in range(iterations):
                    start = time.perf_counter()
                    result = func(*args, **kwargs)
                    total += time.perf_counter() - start
            finally:
                average = total / iterations
                average_text = _format_time_auto_unit(average)
                if iterations == 1:
                    log.info(
                        "性能报告: '%s' 执行 %s 次，耗时: %s",
                        display_name,
                        iterations,
                        average_text,
                    )
                else:
                    total_text = _format_time_auto_unit(total)
                    log.info(
                        "性能报告: '%s' 执行 %s 次 | 总耗时: %s | 平均耗时: %s",
                        display_name,
                        iterations,
                        total_text,
                        average_text,
                    )
            return result

        return wrapper

    return decorator


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    @time_it(name="测试睡眠 0.1 秒")
    def test_sleep():
        time.sleep(0.1)

    @time_it(iterations=5, name="测试快函数")
    def test_fast():
        sum(range(1000))

    test_sleep()
    test_fast()
