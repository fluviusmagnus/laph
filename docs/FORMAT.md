# 数据格式规范

本文件是 LaPh 数据集的**契约**。任何一页的转录结果都必须满足这里的定义；与本文冲突的做法以本文为准。

## 1. 底本

- 底本：[`Meissner - Lateinische Phraseologie.pdf`](../Meissner%20-%20Lateinische%20Phraseologie.pdf)，Leipzig, Teubner 1886（第五版），Google Books 扫描，254 页。
- 正文从 **PDF 第 17 页 = 书页 1** 开始；PDF 5–16 为前置页（书名、前言、目录）。
- 扫描件含**重复叶**（如 PDF 48/49 重复了书页 30/31，另见 107/109、158/160、180/182、181/183、219/221 一带），所以"书页 = PDF − 16"只在前面若干页成立。**书页号一律以页眉/页脚印的页码为准**，对照表见 `pagemap.csv`。
- 版式：无框线双栏表格。左栏拉丁短语（Antiqua），右栏德文译文（Fraktur）；节标题横跨两栏；脚注在页底。

## 2. 文件布局

| 路径 | 内容 | 谁维护 |
|---|---|---|
| `pages/pNNN.csv` | 一页一份转录结果，NNN 为 PDF 页码（三位）；重复扫描叶不建文件 | 该页的作业者 |
| `pages/index.csv` | 溯源清单：`pdf_page,book_page,class_from,class_to,rows,checks` | 主代理，合并时生成 |
| `pagemap.csv` | PDF 页 → 印刷书页的实测对照：`pdf_page,book_page,kind`（`kind` 记 `normal`/`duplicate`/`repeat`/`gap`） | `tools/build_pagemap.py` 生成 |
| `de.csv` | 全表，由 `pages/*.csv` 按页序拼接、id 重排 | 主代理 |
| `toc.csv` | 完整目录 | 目录作业者 |
| `work/` | 渲染图、缓存、模型（.gitignore，不入库） | 作业者自用 |
| `tools/` | 渲染等辅助脚本 | 主代理 |

`pages/pNNN.csv` 的 `id` 是**页内序号**（从 1 起）；合并进 `de.csv` 时统一改成全局序号。

## 3. de.csv 列

```csv
"id","class","la","de","note","info"
```

| 列 | 语义 |
|---|---|
| `id` | 全局序号，按页序、条序递增；合并时生成 |
| `class` | 所属小节，`章.节`，罗马数字转阿拉伯：`9.9`、`9.10`；`Anhang` 写 `Anhang`；a/b/c 子层写 `14.13a` |
| `la` | 拉丁短语原文，可含括注、希腊文、脚注标记 |
| `de` | 德文译文；无译文时留空并标 `info=no-de` |
| `note` | **该条引用的脚注原文**，含标记前缀（`*)`、`**)`）；一条脚注被多条引用则逐条重复；一条引用多条脚注时用 ` \| ` 连接；脚注跨页时把下一页的续接部分补全后再写入 |
| `info` | 结构标记，空为常态；多值用 `;` 分隔 |

`info` 受控词表（只有这些值）：

| 值 | 含义 |
|---|---|
| `brace` | 花括号组：多条拉丁共用一个译文，各条单独成行、`de` 重复填写 |
| `no-de` | 该条原书没有德文译文 |
| `xref` | 整条只是交叉引用、没有译文（如 `s. unter Dichtkunst VII, 16`）。条目内嵌的 `(s. V, 4 Anm.)` 属条目本身，用 `<de>` 包住留在 `la`（或 `de`）里，**不标** `xref` |
| `page-brk` | 该条起于本页、终于下一页；条目归属起始页 |
| `check` | 作业者无法确定（字形模糊、缺字、语义存疑），必须同时写进汇报 |

## 4. 转录规则：保真优先

1. **印本怎么排就怎么录**。`od.`、`ob.`、`u.` 等缩写不展开；`oder` 与 `od.` 的差别照原样保留。不得把古体拼写"修正"为现代写法。
2. 长 s `ſ` 一律写作 `s`（这是字形差异，不是拼写差异）。`ß/ä/ö/ü` 原样保留。
2a. 音量标记（`ā ē ī ō ū`、`ă ĕ ĭ ŏ ŭ` 及分音符）是原书刻意标注的，**一律保留**，既不删除也不"修正"。
3. 断词连字符（行尾 `-`、`=`、`⸗`、`¬`）去掉后直接接续，不留痕迹；真正的复合词连字符保留。
4. 大小写、标点、括号照原样；原书的 `!`、`?`、`:` 不省略。
5. 希腊文用 Unicode 并保留原重音：`παράδοξα`、`ροπή`。
6. 页眉、页脚、页码、书名页眉（`Meißner, lat. Phraseologie.`）、校对标记（`*)` 之外的杂点）不进正文。
6a. 常见缩写表（照印本，不展开）：`od.`（oder）、`ob.`（oder）、`u.`（und）、`Ggs.`（Gegensatz，Fraktur 排作 `Ggſ.`，长 s 归 `s`）、`sprichw.`（sprichwörtlich）、`Anm.`（Anmerkung）、`c. Inf.`/`c. Gen.`（cum Infinitivo/Genitivo）。
7. 脚注正文进 `note` 列，不进 `la`/`de`；`la` 里只保留脚注**标记**本身（如 `cordi*)`）。
8. 不做任何"顺手修复"：宁可留 `check`，也不猜。

## 5. 语言标记

列的基础语言不标（`la` 默认拉丁，`de` 默认德文）。混入的其他语言用成对尖括号标签包住那一段：

```text
in amore et deliciis esse alicui (<de>aktiv</de>: in deliciis habere aliquem)
ardor animi resedit (<de>s. unter Dichtkunst VII, 16</de>)
*) <la>fides</la> hat sechs Hauptbedeutungen
admirabilia = <gr>παράδοξα</gr>
```

标签只有 `<de>`、`<la>`、`<gr>`，必须成对、不嵌套；基础语言内部不再加标签。

## 6. 结构规则

1. **条目起点**：左栏顶格（相对本页左边距不缩进）行开始新条目；缩进行是上一条的续行。
2. **花括号组**（`brace`）：多条拉丁共用一个德文，按 A 式处理——一条一行，`de` 重复填写。
3. **无译文**（`no-de`）：`de` 留空。
4. **交叉引用**：整条只有引用、无译文的，并入 `la` 并标 `xref`；条目内嵌的括注式引用保留在原字段，用 `<de>` 包裹，不标 `xref`。
5. **跨页条目**（`page-brk`）：归起始页；作业者需读下一页开头补全 `de`/`la`，下一页不再重复该条。
6. **条目内的括注**（如 `(nicht creavit!)*)`、`(stärker flagrare, incensum esse)`）属于条目，保留在 `la`/`de` 内。
7. 节标题不是条目，不进 `pages/*.csv`；它只用于确定 `class`。
8. **跨栏括号**：原书把 `(` 排在拉丁栏、`)` 排在德文栏（如第 14 页 `(media quae vocatur aetas` / `das Mittelalter)`），只是版式提示、无实义。页文件照原样记，**合并时去掉这两个括号**；判定条件是 `la` 以 `(` 开头且 `de` 以 `)` 结尾。

## 7. toc.csv

```csv
"class","de","zh","page"
```

- `class` 与 `de.csv` 的 `class` 一一对应，覆盖全部章节：I–XVII 及 `Anhang`（原书共 17 章，不是 14 章）。
- 章级 `class` 用阿拉伯数字（`1`…`17`）；`Anhang` 无章号，`class` 直接写 `Anhang`。
- a/b/c 子层（如 14.13 下的 a/b/c）写 `14.13a`，`de` 保留印本的 `a. Bewerbung. Wahl. Amt` 前缀。
- `de` 按原书 `Übersicht des Inhalts` 录，**标点照印本**：章级并非一律带句点（目前只有 1、4、8 章词尾紧贴句点），节级一律不带；不要按"统一加句点"改写。
- `zh` 留空，由维护者翻译。
- `page` 是该节起始书页（TOC 上印的数字）。

## 8. 编码

- UTF-8，无 BOM；换行 LF。
- RFC 4180：所有字段用双引号包裹；字段内的 `"` 写成 `""`。
- 不使用制表符。

## 9. 合并与校验

合并时检查：每行列数 = 6；`id` 连续；`class` 在 `toc.csv` 中存在；`la` 非空；`info` 值在词表内；`note` 中 `*)` 类标记与 `la` 中的标记对应。

`class` 的合法值集合以 `toc.csv` 为准，作业者应核对：本页用到的每个 `class` 都必须能在 `toc.csv` 里找到（`Anhang`、`14.13a` 这类写法同理）。
