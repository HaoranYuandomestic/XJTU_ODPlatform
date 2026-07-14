# ADR-001: 采用 Monorepo + apps/ 布局

| 项目 | 内容 |
|---|---|
| 状态 | ✅ Accepted |
| 决策日期 | 2026-07-14 |

## 背景

ODPlatform V1.0 只有 platform 端，但后续将扩展 Web 后端和桌面端。

## 备选方案

- 方案 A：平铺布局
- 方案 B：Monorepo + apps/（采纳）
- 方案 C：Multi-repo

## 决定

采用 Monorepo + apps/ 布局。

## 理由

1. 多端扩展无需改动现有 platform 布局。
2. 共享代码、数据目录和工程规则集中管理。
3. 跨端变更可以原子提交和统一测试。
4. 当前项目规模适合单仓库协作。

## 后果

- 正面：多端启动零摩擦，跨端测试有自然位置。
- 负面：CI 可能变慢，首次安装路径略长。
- 中性：需要 marker file 和双层 `pyproject.toml`。

## 撤销条件

仓库超过 100 万行、团队超过 100 人，或跨端发布周期发生严重冲突时重新评估。

## 参考资料

- Monorepo vs Multi-repo
- src layout in Python projects (PyPA)
- PEP 517 / 621 / 660
