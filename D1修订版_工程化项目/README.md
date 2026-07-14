# ODPlatform D1 修订版：工程化项目初始化

本目录是依据 `D1-项目初始化_修订版_.md` 整理的可交付快照。

## 已实现

- Marker-file 工作区定位：`.odp-workspace` + `paths.py`
- 共享资产 / 端私有资产路径契约：`ROOT_DIR`、`APP_DIR`
- 彩色控制台与按运行切分的文件日志：`logging_utils.py`
- CJK 感知表格对齐：`string_utils.py`
- OS、Python、CPU、内存、PyTorch、GPU 环境快照：`system_utils.py`
- `@time_it` 性能装饰器：`performance_utils.py`
- 幂等项目初始化 CLI：`odp-init`
- Hatchling + src layout + PEP 621 entry point
- Ruff 静态检查、Pytest 自动化测试和 ADR-001

## 安装与运行

```powershell
cd project
python -m pip install -e ".\apps\platform[dev]"
odp-init
python -m pytest
python -m ruff check apps/platform/src apps/platform/tests
```

若 `odp-init` 不在 PATH，可直接运行当前 Python 环境的 `Scripts\odp-init.exe`。

## 验证证据

- `verification/install_and_entrypoint.txt`
- `verification/entrypoint_output.txt`
- `verification/tests_and_lint.txt`
- `verification/pytest_output.txt`
- `verification/git_log.txt`

本快照有意排除 `.git`、数据集、权重、运行日志、`__pycache__` 与其他可再生文件。
