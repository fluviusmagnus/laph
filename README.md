# LaPh
Meißners Lateinische Phraseologie digitalisiert.

使用底本为 Leipzig 1886 版，目前已属公共领域。

## 三语对照网页

在仓库根目录运行 `python3 -m http.server --bind 127.0.0.1 8000`，然后打开 [LaPh 阅读页](http://127.0.0.1:8000/web/)。网页支持按章节浏览拉丁语、中文、德语对照，搜索全书三语正文并高亮命中，展开双语脚注，并通过条目编号定位和分享。

静态托管时，将 `web/` 与 `de.csv`、`zh.csv`、`toc.csv`、`LICENSE-ZH.md` 一起放在站点同一目录下，从 `web/` 路径进入。网页直接读取三份 CSV，无需构建。

`web/index.html` 内含可直接抓取的书目介绍、页面描述、Open Graph 和结构化数据。

### GitHub Pages

首次使用时，在仓库 **Settings → Pages** 将发布来源设为 **GitHub Actions**。之后每次推送到 `main` 都会自动发布一次。同一次推送包含多个提交时，工作流只发布推送后的最新版本。也可以在 **Actions → Publish LaPh to GitHub Pages** 手动运行。

[项目站点](https://fluviusmagnus.github.io/laph/) 会跳转到阅读页。工作流只发布网页、三份 CSV 和许可文件，并根据 Pages 实际站点地址生成 canonical 和 `og:url`。[发布工作流](.github/workflows/pages.yml)

网页用无衬线体显示德语。语言排版以 CSV 的语言标签为准，并在显示拉丁语栏时补识别 `od.`、`oder`、`bloß` 等常见的德语编者用语。

更新网页时，同步修改 `web/index.html` 页脚 `<time>` 的日期和 `datetime` 属性。页脚所列日期为网页更新日期。

## 格式说明

数据格式见 [`docs/FORMAT.md`](docs/FORMAT.md)，转录流程见 [`docs/WORKER.md`](docs/WORKER.md)。

- `de.csv`：`id,class,la,de,note,info`，一条拉丁短语一行。
- `zh.csv`：`id,zh,note_zh`，`de` 与 `note` 两列的中文译文，与 `de.csv` 的 `id` 对齐。
- `toc.csv`：`class,de,zh,page`，完整章节表（`zh` 已译）。
- `pages/`：按页转录的中间结果，`de.csv` 由它合并生成。
- `zh/`：按页译文，另含 `brace.csv` 记录花括号组内带单条括注的释义。合并时一并读取 `note/`，生成 `zh.csv`。

## 致谢

感谢李小林为改进中文释义提出的建议。

## License

- 转录数据（`de.csv`、`pages/`，以及 `toc.csv` 的 `class`、`de`、`page` 列）：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，允许商业使用，须署名。
- 中文译文（`zh.csv` 的 `zh`、`note_zh`，`toc.csv` 的 `zh` 列，`zh/`、`note/` 下的中间产物）：[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)，商业使用需单独授权，请联系 人間夜行 `<ich@eleutheria.tech>`。详见 [`LICENSE-ZH.md`](LICENSE-ZH.md)。

## 友情链接
建议使用本项目的项目与我们联系将链接展示在此处，以供交流推广之用，尽管这不是必须的。但是无论何种使用，遵守以上许可协议是前提条件。
