# LaPh
Meißners Lateinische Phraseologie digitalisiert.

使用底本为 Leipzig 1886 版，目前已属公共领域。

## 格式说明

数据格式见 [`docs/FORMAT.md`](docs/FORMAT.md)，转录流程见 [`docs/WORKER.md`](docs/WORKER.md)。

- `de.csv`：`id,class,la,de,note,info`，一条拉丁短语一行。
- `zh.csv`：`id,zh,note_zh`，`de` 与 `note` 两列的中文译文，与 `de.csv` 的 `id` 对齐。
- `toc.csv`：`class,de,zh,page`，完整章节表（`zh` 已译）。
- `pages/`：按页转录的中间结果，`de.csv` 由它合并生成。
- `zh/`：按页翻译的中间结果，`zh.csv` 由它合并生成。

## 中文材料许可

中文译文（`zh.csv` 的 `zh`、`note_zh` 列，`toc.csv` 的 `zh` 列，以及 `zh/`、`note/` 下的中间产物）单独授权：**禁止商业使用**，商业需求请先联系 人間夜行 `<ich@eleutheria.tech>`。详见 [`LICENSE-ZH.md`](LICENSE-ZH.md)。

## License
<a rel="license" href="http://creativecommons.org/licenses/by-nc-sa/4.0/"><img alt="知识共享许可协议" style="border-width:0" src="https://i.creativecommons.org/l/by-nc-sa/4.0/88x31.png" /></a><br />本作品采用<a rel="license" href="http://creativecommons.org/licenses/by-nc-sa/4.0/">知识共享署名-非商业性使用-相同方式共享 4.0 国际许可协议</a>进行许可。

## 友情链接
建议使用本项目的项目与我们联系将链接展示在此处，以供交流推广之用，尽管这不是必须的。但是无论何种使用，遵守以上许可协议是前提条件。
