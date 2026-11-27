# LaPh — Meißner, Lateinische Phraseologie (1886)

把 Meißner 的拉丁语短语手册数字化成两份 CSV：`de.csv`（拉丁短语 + 德文译文，按节编号）与 `toc.csv`（完整目录）。底本是 1886 年莱比锡 Teubner 第五版的 Google Books 扫描件（`Meissner - Lateinische Phraseologie.pdf`，公共领域）。

## 文档入口

先读 [`docs/FORMAT.md`](docs/FORMAT.md)——那是数据契约（列定义、保真规则、结构标记、编码）。动手转录前再读 [`docs/WORKER.md`](docs/WORKER.md)（渲染、判条、自检、汇报）。

## 硬约束

- **保真优先**：不展开缩写、不现代拼写、不"顺手修复"；不确定就标 `check`。
- 只写自己负责的 `pages/pNNN.csv`；不碰 `de.csv`、`toc.csv`、`pages/index.csv`（除非任务明确授权）。
- 不执行 git 提交、推送。
- 渲染图与缓存放 `work/`（已 gitignore），不入库。
