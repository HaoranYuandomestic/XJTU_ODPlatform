# ODPlatform

This is the project structure scaffold shown in the architecture diagram.

The existing working YOLO implementation remains in `D:\桌面\YOLO\odplatform`. This scaffold does not copy or move the existing code, datasets, model weights, or training results; it provides the target architecture for a later migration.

## Main areas

- `apps/platform/`: training and inference endpoint.
- `data/`: original and processed datasets.
- `models/`: pretrained inputs and trained outputs.
- `runs/`: complete training artifacts.
- `scripts/`: development entry points.
- `tests/`: cross-endpoint tests.
- `docs/`: design and usage documentation.

## D1 项目初始化上半部分实现

本仓库已按照 `D1-项目初始化_上半_.md` 完成图片所示流程：

- `.odp-workspace` marker file：由 `paths.py` 向上查找 workspace 根目录。
- `apps/platform/src/od_platform/common/paths.py`：集中定义 `ROOT_DIR`、`APP_DIR`、共享资产和端私有资产路径。
- `apps/platform/src/od_platform/common/logging_utils.py`：配置彩色控制台日志和按运行切分的文件日志，并通过 Handler 幂等保护避免重复打印。
- `apps/platform/src/od_platform/cli/init_project.py`：调用 `paths.py` 和日志工具，幂等创建初始化目录。
- `scripts/init_project.py`：开发阶段入口，不需要先安装 package 即可运行。

运行：

```powershell
python scripts/init_project.py
```

日志位置：`apps/platform/logging/init_project/`。运行前请安装依赖：

```powershell
python -m pip install colorlog
```

本次验证已在 Windows 上成功运行，日志同时输出到控制台和日志文件。

## 工程化交付

修订版 D1 已完成五个 common 工具：`paths.py`、`logging_utils.py`、`string_utils.py`、`system_utils.py` 和 `performance_utils.py`。

安装可编辑包及开发依赖：

```powershell
python -m pip install -e ".\apps\platform[dev]"
```

安装后使用标准命令运行项目初始化：

```powershell
odp-init
```

验证命令：

```powershell
pytest
ruff check .
```

### D1 Python 装饰器任务

根据 `ODPlatform-第一天-②Python装饰器-通俗重构版.html`，已新增：

- `apps/platform/src/od_platform/common/performance_utils.py`
- 通用 `@time_it` 装饰器：支持 `iterations`、固定名称、运行期 callable 名称和自定义 logger。
- 使用 `functools.wraps` 保留函数名称和文档字符串。
- 使用 `try/finally` 思路保证被测函数异常时仍会记录耗时；当前实现让异常自然向上抛出，同时保留计时日志。
- 自动选择微秒、毫秒、秒、分钟或小时单位。
- 已将 `@time_it(name="项目初始化")` 接入 `cli/init_project.py`。

运行装饰器自测：

```powershell
$env:PYTHONPATH = "apps/platform/src"
python apps/platform/src/od_platform/common/performance_utils.py
```

运行项目初始化时，会在 `apps/platform/logging/init_project/` 中看到“性能报告”日志。
