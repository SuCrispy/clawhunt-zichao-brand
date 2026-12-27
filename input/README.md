# 输入素材说明 · 字潮 ZICHAO 2027 品牌规范（专家）

本目录是题面的输入侧：参考版面、品牌数据、设计规范与海报素材。所有内容均为虚构。

## 文件

| 路径 | 说明 |
| --- | --- |
| `reference/brand-01.png` | 01 品牌本质 / 封面锁定参考稿，1240×1754 |
| `reference/brand-02.png` | 02 标志系统锁定参考稿，1240×1754 |
| `reference/brand-03.png` | 03 色彩与字体锁定参考稿，1240×1754 |
| `reference/brand-04.png` | 04 应用与语气锁定参考稿，1240×1754 |
| `assets/posters/poster-main.png` | 主视觉海报，1024×1280，MOSS-Image 生成 |
| `assets/posters/poster-night.png` | 夜场海报 |
| `assets/posters/poster-workshop.png` | 工作坊海报 |
| `assets/posters/poster-forum.png` | 论坛海报 |
| `assets/posters/prompts.json` | 四张海报的 prompt / seed / 模型与采样参数 |
| `content.json` | 品牌事实、五色、字体、标志规则、禁用示例、应用、语气、页脚、版权页的唯一来源 |
| `design-brief.md` | 版面、网格、颜色、字号、标志、打印与自动验收规范 |
| `README.md` | 本文件 |

## content.json 数据字典

| 字段 | 内容 |
| --- | --- |
| `schema` | `zichao-brand-2027/v1` |
| `task` | 标题、场景 `品牌规范复刻`、难度 `专家`、版面数 4、画布 1240×1754、PDF 4 页 A4 |
| `event` | 品牌名、英文、年份、副标题、tagline、城市、场地、日期、届次、描述 |
| `brand` | 品牌本质、说明、三条品牌支柱（字为本 / 街道感 / 印刷味）、版本 |
| `boards` | 4 个版面的编号、id、中英文名与摘要 |
| `palette` | 5 色：id、中英文名、HEX、RGB、CMYK、建议用量、用途、备注 |
| `pairings` | 5 组推荐配色（背景色、前景色、名称、用途），对比度由前端计算 |
| `type.families` | 2 组字体：Noto Serif SC Black、Noto Sans SC Regular/Bold，文件与 OFL 许可 |
| `type.scale` | 7 档字号：token、px、行高、字距、字体族、用途 |
| `type.rules` | 4 条排版规则 |
| `logo.clearSpace` | 单位 X、比例 0.25、定义与说明 |
| `logo.construction` | 8×8/字、16 列 × 8 行、X = 字高÷8、说明 |
| `logo.minSize` | 4 个最小尺寸（24 mm / 160 px / 10 mm / 48 px） |
| `logo.variants` | 4 种底色组合（纸白 / 墨黑 / 朱红 / 墨绿） |
| `logo.misuse` | 6 个禁用类别（stretch / recolor / outline / rotate / crowd / split） |
| `posters` | 4 张海报的 id、中英文名、文件、日期、地点、说明 |
| `program` | 4 场日程（主视觉 / 夜场 / 工作坊 / 论坛） |
| `tickets` | 4 种票务（三日通票 / 夜场票 / 工作坊单日 / 论坛票） |
| `applications` | 4 个品牌触点（帆布袋 / 门票 / 工作证 / 社交卡片） |
| `voice` | 4 条语气原则、3 条「要」、3 条「不要」、3 条示例 |
| `footer` | 页脚左/中/右与虚构说明 |
| `colophon` | 版权页标题、4 行制作信息、虚构声明 |
| `copyNotes` | 复刻范围与素材说明 |

## 约定

- `reference/tools/sync_content.py` 将 `content.json` 生成 `reference/src/content.js`；检查脚本要求两者完全一致。
- 参考版面由 `reference/index.html` 的 `?export=1&board=N` 截图锁定；解题实现不得修改参考版面，也不得把参考版面贴进页面。
- 四张海报只作为内容素材（「04 应用与语气」），不进入参考版面的拼贴；所有文案以本目录数据与设计规范为准。
- 字体在 `../reference/assets/fonts/`，许可为 SIL OFL 1.1；海报生成记录见 `assets/posters/prompts.json`。
