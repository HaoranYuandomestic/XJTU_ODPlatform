# ODPlatform D1 项目初始化：最终上交材料

本目录就是可直接运行的 D1 修订版工程根目录；请在这里执行命令，不需要再进入子目录。

## 已完成内容

- workspace marker：`.odp-workspace`，支持从任意子目录向上定位项目根。
- 工程化布局：`apps/platform/src/od_platform/`、共享数据/模型/运行产物目录与未来端占位目录。
- 五个公共工具：`paths.py`、`logging_utils.py`、`string_utils.py`、`system_utils.py`、`performance_utils.py`。
- 项目初始化入口：`odp-init`、`python -m od_platform.cli.init_project`、`python scripts/init_project.py`。
- Hatchling + PEP 621 打包配置、测试、Ruff 静态检查、ADR-001 与占位 README。
- D2 安全重置工具：`odp-reset` 使用白名单、保护目录、默认 dry-run、确认词、进度和审计日志隔离。

## 运行与验证

```powershell
conda activate pytorch
cd D:\桌面\ODPlatform_D1_项目初始化_上交材料

# 首次使用时安装本目录的可编辑包
python -m pip install -e ".\apps\platform[dev]"

# 初始化项目
odp-init

# 先预览 D2 重置计划（默认绝不删除）
odp-reset

# 非交互式清理可再生产物（data/processed、runs、models/trained、业务日志）
odp-reset --yes --force

# 验证功能与代码规范
python -m pytest -q
python -m ruff check apps/platform/src apps/platform/tests
```

预期结果：pytest 显示 `5 passed`，Ruff 显示 `All checks passed!`。`data/raw` 为空时的提示是正常的初始化检查，不是报错。

`odp-reset` 永远不会删除 `data/raw/`、预训练权重、代码、文档、配置或 `.odp-meta/` 审计日志。它的日志保存在 `.odp-meta/logs/reset_project/`，可用于追溯执行用户、Git 版本、参数和工作目录。

如需按照 D2 讲义制造演练用假数据，可运行 `scripts\make_disaster_data.ps1`；它会创建可再生的 processed、runs、trained 和业务日志数据。请先执行 `odp-reset` 预览，确认计划后再使用 `odp-reset --yes --force`。

## 上交证据与历史材料

- `verification/`：初始化、装饰器、测试和 Git 历史验证记录。
- `D1修订版_工程化项目/`：修订版提交快照（与根目录源码一致）。
- `project/`：此前“项目初始化上半部分”版本，保留作历史材料；本次运行请使用当前根目录。
