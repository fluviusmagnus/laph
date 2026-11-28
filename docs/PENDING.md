# 待办与已裁定事项

## 已裁定：15 条 `check` 与 5 处重扫叶异文

2026-11-28 由外部模型（codex/gpt-6.2-sol）逐条回原图裁定，逐项依据见 [`PENDING-RESOLUTIONS.md`](PENDING-RESOLUTIONS.md)。结果：

- 15 条 `check` 全部清除：3 条改正文/脚注、12 条维持原转录、0 条未决；
  - `p020` `Vgl.` → `Ggs.`（grave 与 salubre 相对）；
  - `p055` 脚注首词 `exercoere` → `exeroere`（印本误植，照录）；
  - `p137` 脚注 `zc.` → `ꝛc.`（U+A75B 圆体 r + c，即 etc.）。
- 重扫叶异文：`reicere`（非 reiicere）、`10 000 As`（非 Aß）、`arcessere`、`konzentrieren`、省略号三点/两点按印本。
- `p198`/`p208` 的 `vāgīna` 同步为 `vāgīna`（`i` 上有横杠，两叶一致）。

合并后：192 页、4700 条，`problems` 仅剩 7 条既有重复叶提示。

## 仍待维护者确认

1. `p137` 脚注里的 `ꝛc.`（U+A75B）是否保留原字形；若要便于检索，可改作 `etc.`。
2. `p198`/`p208` 的 `vāgīna`：`i` 上横杠两叶都有，但拉丁语通常作 `vāgīna`，需确认是否印本误标。
3. `p055` 脚注 `exeroere` 为印本误植，按保真规则照录，未改成 `exercere`。

## 校对遗留

- **`od.` / `ob.` 专项未做**：Mistral 全表把这处一律读成 `ob.`，tesseract 多读 `od.`；已用同页 `ab`/`ad` 字形对比确认印本作 `od.`（`d` 的顶端是左倾钩），但全表 408 处 `od.`、8 处 `ob.` 尚未逐处核过。若要彻底定案，需要把 416 处逐个裁图判形。
- **p147 #16** `oraculum dare,· edere`：印本短横后带空格，既非断词连字符亦非复合词连字符，暂按 `dare, - edere` 原样保留，待定。
- `p192 #1` 印本确为 `iudices reicere`（单 i），此前认为 p192 作 `reiicere` 的记录有误。

## Register：不做

正文止于 **PDF 228（书页 188）**，`Anhang` 为 PDF 229–232。`Register I.`（PDF 233 起）与 `Register II.`（PDF 242 起）**决定不收录**，`de.csv` 到此定稿。

## 已复核的争议

- `p055` 脚注首词 `exeroere`：1200 dpi 下第五个字母是闭合的 `o`，与同一脚注后文 `exercere` 的开口 `c` 对照清楚，确为印本原字（非转录误读）。
- `p137` 脚注的 `ꝛc.` 已按维护者要求改作 `etc.`。
