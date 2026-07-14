#!/usr/bin/env python
"""集中定义项目路径常量。"""

from pathlib import Path

WORKSPACE_MARKER: str = ".odp-workspace"


def _find_workspace_root(start: Path, markers: tuple[str, ...] = (WORKSPACE_MARKER,)) -> Path:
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
# 元工具的审计记录与业务运行日志分离；reset 永远不会清理这里。
META_DIR: Path = ROOT_DIR / ".odp-meta"
META_LOGGING_DIR: Path = META_DIR / "logs"


def get_dirs_to_initialize() -> list[Path]:
    """返回项目启动时需要确保存在的目录列表。"""
    return [
        DATA_DIR,
        RUNS_DIR,
        MODELS_DIR,
        PRETRAINED_MODELS_DIR,
        TRAINED_MODELS_DIR,
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        CONFIGS_DIR,
        LOGGING_DIR,
        UNIT_TEST_DIR,
        SCRIPTS_DIR,
        DOCS_DIR,
        META_LOGGING_DIR,
    ]


def get_dirs_to_reset() -> list[Path]:
    """返回 reset 工具可安全清理的运行时产物白名单。

    原始数据、预训练权重以及任何代码、测试、配置和文档目录均不在此列表中。
    这份列表刻意不从 ``get_dirs_to_initialize`` 推导，避免未来新增初始化目录时
    被重置工具意外删除。
    """
    return [
        PROCESSED_DATA_DIR,
        RUNS_DIR,
        TRAINED_MODELS_DIR,
        LOGGING_DIR,
    ]


def get_files_to_preserve_during_reset(directory: Path) -> tuple[Path, ...]:
    """返回运行时目录中仍需保留的版本化说明文件。

    D1 为 ``runs/``、``models/trained/`` 等目录放置 README 占位文档。
    它们不是运行产物，reset 清理目录内容时必须保留。
    """
    candidates = (directory / "README.md", directory / ".gitkeep")
    return tuple(path for path in candidates if path.exists())


# 即使 reset 白名单被错误修改，以下路径及其任一祖先也必须被拦截。
PROTECTED_DIRS: tuple[Path, ...] = (
    ROOT_DIR,
    ROOT_DIR / "apps",
    ROOT_DIR / "packages",
    APP_DIR,
    APP_DIR / "src",
    SCRIPTS_DIR,
    DOCS_DIR,
    UNIT_TEST_DIR,
    CONFIGS_DIR,
    META_DIR,
    META_LOGGING_DIR,
    ROOT_DIR / ".git",
    ROOT_DIR / WORKSPACE_MARKER,
)


def is_protected(path: Path) -> bool:
    """返回 path 是否为受保护路径，或是否是受保护路径的祖先。"""
    candidate = path.resolve(strict=False)
    for protected in PROTECTED_DIRS:
        protected_resolved = protected.resolve(strict=False)
        if candidate == protected_resolved or protected_resolved.is_relative_to(candidate):
            return True
    return False


if __name__ == "__main__":
    print(f"ROOT_DIR (workspace) = {ROOT_DIR}")
    print(f"APP_DIR  (platform)  = {APP_DIR}")
    print(f"\n要初始化的目录共 {len(get_dirs_to_initialize())} 个:")
    for directory in get_dirs_to_initialize():
        print(f"  - {directory.relative_to(ROOT_DIR)}")
