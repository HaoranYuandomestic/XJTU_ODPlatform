#!/usr/bin/env python
"""安全重置 ODPlatform 的运行时产物。

危险操作默认只展示计划。只有显式 ``--yes`` 且通过确认后才会删除；审计日志
写入独立的 ``.odp-meta`` 命名空间，因此不会被重置操作自身清除。
"""

from __future__ import annotations

import argparse
import getpass
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from od_platform.common.logging_utils import get_logger
from od_platform.common.paths import (
    META_LOGGING_DIR,
    PRETRAINED_MODELS_DIR,
    RAW_DATA_DIR,
    ROOT_DIR,
    get_dirs_to_reset,
    get_files_to_preserve_during_reset,
    is_protected,
)
from od_platform.common.string_utils import format_table_row, format_table_separator

CONFIRM_KEYWORD = "RESET"
LINE_WIDTH = 70
logger = get_logger(
    base_path=META_LOGGING_DIR,
    log_type="reset_project",
    logger_name="od_platform.audit",
)


def _format_size(bytes_size: int) -> str:
    """将字节数格式化为二进制单位。"""
    if bytes_size >= 1024**3:
        return f"{bytes_size / 1024**3:.2f} GiB"
    if bytes_size >= 1024**2:
        return f"{bytes_size / 1024**2:.2f} MiB"
    if bytes_size >= 1024:
        return f"{bytes_size / 1024:.2f} KiB"
    return f"{bytes_size} B"


def _on_rm_error(func: object, path: str, _exc_info: object) -> None:
    """处理 Windows 只读文件：改为可写后重试删除。"""
    os.chmod(path, stat.S_IWRITE)
    try:
        func(path)  # type: ignore[operator]
    except OSError:
        raise


def _audit_context() -> dict[str, object]:
    """收集可追溯 reset 操作的用户、版本、参数与进程上下文。"""
    try:
        git_revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT_DIR,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        git_revision = "(not a git repository)"
    return {
        "user": getpass.getuser(),
        "pid": os.getpid(),
        "git_rev": git_revision,
        "argv": sys.argv,
        "cwd": os.getcwd(),
    }


def _is_inside_workspace(path: Path) -> bool:
    """拒绝任何因配置错误而指向 workspace 外的删除目标。"""
    try:
        path.resolve(strict=False).relative_to(ROOT_DIR.resolve(strict=False))
    except ValueError:
        return False
    return True


def _scan_targets() -> tuple[list[tuple[Path, int, int]], list[Path]]:
    """扫描目标并返回 ``(可删除项, 跳过项)``。"""
    deletable: list[tuple[Path, int, int]] = []
    skipped: list[Path] = []
    for directory in get_dirs_to_reset():
        if not _is_inside_workspace(directory):
            logger.warning("[SAFEGUARD] 拒绝处理 workspace 外的目录: %s", directory)
            skipped.append(directory)
            continue
        if is_protected(directory):
            logger.warning("[SAFEGUARD] 拒绝处理受保护目录(配置可能有误): %s", directory)
            skipped.append(directory)
            continue
        if not directory.exists():
            skipped.append(directory)
            continue

        preserved_files = {
            path.resolve(strict=False) for path in get_files_to_preserve_during_reset(directory)
        }
        file_count = 0
        total_size = 0
        try:
            for child in directory.rglob("*"):
                if child.is_file() and child.resolve(strict=False) not in preserved_files:
                    file_count += 1
                    try:
                        total_size += child.stat().st_size
                    except OSError:
                        logger.debug("无法获取文件大小，已跳过: %s", child)
        except OSError as exc:
            logger.warning("扫描 %s 时出错: %s", directory, exc)
        deletable.append((directory, file_count, total_size))
    return deletable, skipped


def _print_plan(
    deletable: list[tuple[Path, int, int]],
    skipped: list[Path],
    will_actually_delete: bool,
) -> None:
    """打印 dry-run 或正式删除前的完整计划。"""
    title = (
        "[WARNING] 即将删除以下目录" if will_actually_delete else "[DRY-RUN] 计划如下(未实际删除)"
    )
    logger.warning(title.center(LINE_WIDTH, "=")) if will_actually_delete else logger.info(
        title.center(LINE_WIDTH, "=")
    )
    if not deletable:
        logger.info("(没有可删除的目录——项目已经是干净状态)")
        return

    widths = [40, 12, 14]
    aligns = ["left", "right", "right"]
    logger.info(format_table_row(["目录", "文件数", "大小"], widths, aligns))
    logger.info(format_table_separator(widths))
    total_files = 0
    total_bytes = 0
    for path, count, size in deletable:
        logger.info(
            format_table_row(
                [str(path.relative_to(ROOT_DIR)), str(count), _format_size(size)], widths, aligns
            )
        )
        total_files += count
        total_bytes += size
    logger.info(format_table_separator(widths))
    logger.info(
        format_table_row(["【合计】", str(total_files), _format_size(total_bytes)], widths, aligns)
    )
    if skipped:
        logger.info("跳过 %d 个不存在或受保护的目录", len(skipped))
    logger.info("")
    logger.info("以下重要目录【不会】被动:")
    logger.info("  - 原始数据: %s/", RAW_DATA_DIR.relative_to(ROOT_DIR))
    logger.info("  - 预训练权重: %s/", PRETRAINED_MODELS_DIR.relative_to(ROOT_DIR))
    logger.info("  - 所有代码、文档、配置(进 git 的)")


def _confirm(deletable_count: int) -> bool:
    """以大写 RESET 进行交互式确认；中断或其他输入一律取消。"""
    print()
    print("=" * LINE_WIDTH)
    print(f"[WARNING] 你正要删除 {deletable_count} 个目录的内容。这个操作不可撤销。")
    print(f"[WARNING] 如果确认，请精确输入大写的 '{CONFIRM_KEYWORD}'(其他任何输入都会取消):")
    print("=" * LINE_WIDTH)
    try:
        return input("> ").strip() == CONFIRM_KEYWORD
    except (KeyboardInterrupt, EOFError):
        print()
        return False


def _delete_one(path: Path, idx: int, total: int, file_count: int, size: int) -> str | None:
    """删除一个经过扫描的目录，并返回失败原因（成功时为 None）。"""
    if not _is_inside_workspace(path) or is_protected(path):
        logger.error("[%d/%d] [SAFEGUARD] 删除前检查失败，跳过: %s", idx, total, path)
        return "受保护目录或 workspace 外目录"
    relative_path = path.relative_to(ROOT_DIR)
    message = "[%d/%d] 删除 %s (%s, %d 个文件)"
    if size > 1024**3:
        logger.warning(
            message + "——这可能需要一会...",
            idx,
            total,
            relative_path,
            _format_size(size),
            file_count,
        )
    else:
        logger.info(message, idx, total, relative_path, _format_size(size), file_count)
    try:
        preserved_files = set(get_files_to_preserve_during_reset(path))
        if not preserved_files:
            shutil.rmtree(path, onexc=_on_rm_error)
        else:
            for child in path.iterdir():
                if child in preserved_files:
                    continue
                if child.is_dir() and not child.is_symlink():
                    shutil.rmtree(child, onexc=_on_rm_error)
                else:
                    child.unlink()
    except OSError as exc:
        logger.error("[%d/%d] 删除失败 %s: %s", idx, total, relative_path, exc)
        return str(exc)
    logger.info("[%d/%d] 已清理: %s", idx, total, relative_path)
    return None


def _execute_delete(deletable: list[tuple[Path, int, int]]) -> None:
    """逐个执行删除，保留成功与失败汇总以便审计。"""
    success: list[Path] = []
    failed: list[tuple[Path, str]] = []
    total = len(deletable)
    for index, (path, file_count, size) in enumerate(deletable, start=1):
        reason = _delete_one(path, index, total, file_count, size)
        if reason is None:
            success.append(path)
        else:
            failed.append((path, reason))
    logger.info("=" * LINE_WIDTH)
    if failed:
        logger.warning("完成: 成功 %d 个，失败 %d 个", len(success), len(failed))
        for path, reason in failed:
            logger.warning("  - %s: %s", path.relative_to(ROOT_DIR), reason)
    else:
        logger.info("完成: 成功 %d 个，失败 0 个", len(success))


def reset_project(yes: bool = False, force: bool = False, dry_run: bool = False) -> int:
    """执行项目重置；默认 dry-run，只有 ``--yes`` 才可能删除。"""
    logger.info("项目重置工具".center(LINE_WIDTH, "="))
    logger.info("项目根目录: %s", ROOT_DIR)
    context = _audit_context()
    logger.info(
        "审计: user=%s  pid=%s  git=%s", context["user"], context["pid"], context["git_rev"]
    )
    logger.info("审计: cwd=%s", context["cwd"])
    logger.info("审计: argv=%s", " ".join(str(arg) for arg in context["argv"]))

    if dry_run and yes:
        logger.warning("[WARNING] 同时给了 --dry-run 和 --yes，以 --dry-run 为准(只打印不删除)")
        yes = False
    deletable, skipped = _scan_targets()
    _print_plan(deletable, skipped, will_actually_delete=yes)
    if not deletable:
        return 0
    if not yes:
        logger.info(
            "提示：这是 %s。要真正执行删除，请加 --yes:",
            "显式的 --dry-run" if dry_run else "dry-run(默认行为)",
        )
        logger.info("   odp-reset --yes")
        return 0
    if not force and not _confirm(len(deletable)):
        logger.warning("用户取消，未执行删除")
        return 1
    logger.info("开始删除...".center(LINE_WIDTH, "="))
    _execute_delete(deletable)
    return 0


def main() -> int:
    """解析 odp-reset 命令行参数。"""
    parser = argparse.ArgumentParser(
        description="重置 ODPlatform 项目——撤销运行时产物。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例:\n"
            "  odp-reset                      # 默认 dry-run\n"
            "  odp-reset --yes                # 真删除，带交互确认\n"
            "  odp-reset --yes --force        # CI / 脚本调用\n\n"
            "注意：永远不删除 data/raw、代码、文档、配置或 .odp-meta 审计日志。"
        ),
    )
    parser.add_argument("--yes", action="store_true", help="真正执行删除(默认是 dry-run)")
    parser.add_argument("--force", action="store_true", help="跳过交互式确认(仅当 --yes 时有效)")
    parser.add_argument("--dry-run", action="store_true", help="显式声明 dry-run")
    args = parser.parse_args()
    return reset_project(yes=args.yes, force=args.force, dry_run=args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
