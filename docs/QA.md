# 校对轮次记录

## 方法与规模

1. **第二读者**：用 Mistral OCR（`mistral-ocr-latest`）跑完全书正文与附录共 **192 页**，原始 Markdown 存在 `work/mistral/pNNN.md`（不入库）。
2. **差分**：`tools/mistral_diff.py` 把每页文本去连字符、统一长 s（Mistral 一律输出 `f`）后，逐行比对我们的 `la`/`de`，把"我们这边有、Mistral 在该页找不到的 ≥6 字母词"标出来。共比对 **9195 个字段**，标出 **334 行**。
3. **人工裁决**：8 个 subagent 分段（每段约 21–27 页）逐条回原图裁定，Mistral 只作提示，改动必须有 600–2400 dpi 的字形依据。

## 结果

- 标记 334 行中，**52 行确认是我们读错并改正**（约 16%），其余判为 Mistral 误读或差分假阳性。
- 另有若干处是 agent 通读时发现的、未被标记的错误（集中在 `note` 列——差分不比对脚注）。

## 错误类型（按出现频次）

| 类型 | 例 | 说明 |
|---|---|---|
| 缩写形近 | `Ggſ.` 读成 `Vgl.`、`S. 60` 读成 `G. 60` | 全书最集中，共改 9 处 `Vgl.`→`Ggs.` |
| ck 连字像 d | `gelockerten`→`geloderten`、`Äcker`→`Äder` | 同一字体特征，造成两类错 |
| 长 s 与 f 之间的误判 | `efferre`/`offerre`、`nachklassisch`/`nachlässig` | 少见但影响语义 |
| 音量标记长短 | `symphōnĭa`、`terĕtes`、`subsidĕre`、`compĭtis` | 圆钩＝短音符、直横＝长音符 |
| 正字法细节 | `Geschichtschreibung`→`Geschichtsschreibung`、`-iren`→`-ieren` | 印本实为双 ſ、带 e |
| 脚注引用的节号 | `XVI, 6`→`XVI, 5` | 用 `toc.csv` 与正文互证 |

## 遗留

1. **`od.` / `ob.` 已定案为 `od.`**：三条证据——① 8 处 `ob.` 全部出现在「X ?. Y」的 oder 位置，而 `ob.` 在德语里不缩写 oder；② 全表 408 处 `od.` 对 8 处，若印本真用 `ob.` 不会如此悬殊；③ 1600 dpi 并排比对（`work/odb_compare.png`）：p060 已确认的 `od.` 与 p194 的争议字形，第二个字母顶部都向左弯钩，与同页 `ab` 的平顶直笔不同。已全表统一为 `od.`，现存 0 处 `ob.`。
2. **p177 #27/#28**：印本用跨栏花括号把 `Anarchie` 分给 `Gesetzlosigkeit` / `Rechtlosigkeit` 两行，现按 A 式摊入两行 `de`，是否另设 `info` 值待定。
3. **p068 #10** `splendor(em)`：原图 r/i 难分，暂按体例取 `splendor(em)`。
4. **p095 #4** `non. repugno`：`non` 后有贴基线小点，可能是污点，照录未标 `check`。
5. **p147 #16** `oraculum dare,· edere`：短横后带空格，暂时原样保留。
6. **p210 #5** `rekognoscieren`：`k` 的字形判读两家模型不一致，保留了 agent 的改法，可复核。
7. **标签体例**：少数页的德文夹注未包 `<de>`、脚注拉丁词未包 `<la>`；合并脚本只自动补 `Ggs.`/`sprichw.`/`Vgl.` 三个词。
