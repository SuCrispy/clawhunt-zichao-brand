# 字潮 ZICHAO 2027 · 品牌规范复刻题包（专家）

> **ClawHunt B1 Visual Coding 数据采集 · 参考设计复刻 · 品牌规范复刻（专家）**
> 一单一道题：原始需求（R1→R2） + 输入素材（4 张锁定参考版面 + 4 张海报 + 数据 + 设计规范） + 参考成品（零依赖 HTML/CSS/JS + 4 页 A4 PDF） + 可判定 rubric + 自动检查与证据 + 来源授权。

- 输入参考版面：`input/reference/brand-01.png`—`brand-04.png`（1240×1754）
- 参考实现：`reference/index.html`
- 已导出 PDF：`reference/out/brand-book.pdf`（4 页 A4）
- 题目指纹：`python identify.py`
- 自检：`python tests/check.py`

## 这个题包是什么

「字潮 ZICHAO 2027 城市字体艺术周」是虚构活动。四张 MOSS-Image 海报已经完成，设计部要把它们收拢成一套 **4 个版面的 A4 品牌手册**（品牌本质 / 标志系统 / 色彩与字体 / 应用与语气）。题目要求解题者用 HTML / CSS / 原生 JS（与 CSS/SVG 绘制的品牌触点）**复刻**锁定参考版面，并交付可离线浏览、可打印 4 页 A4 PDF 的参考实现。

本包交付四部分：原始需求（R1 品牌卡 → R2 4 版面专家手册）、输入素材（4 张参考版面 + 4 张海报 + content.json + design-brief.md）、参考成品（`reference/`）、验收 rubric（`rubric.md`）；另附来源授权、自动检查与证据。

## 目录

```
zichao-brand/
├── TASK.md                    原始需求（R1 → R2，含专家口径/环境/交付/验收/授权）
├── rubric.md                  验收 rubric（V/F/Q/S，逐项是/否 + 测试名）
├── README.md                  本文件
├── SOURCES.md                 参考版面/海报/字体/代码的来源与授权
├── LICENSE                    MIT（代码）+ CC BY 4.0 + AI 训练/评测/改写授权
├── identify.py                题目指纹/去重
├── input/
│   ├── reference/             brand-01.png—brand-04.png（1240×1754，锁定）
│   ├── assets/posters/        poster-main/night/workshop/forum.png + prompts.json
│   ├── content.json           品牌事实/五色/字体/标志规则/禁用示例/应用/语气/版权页唯一来源
│   ├── design-brief.md        画布、网格、颜色、字号、标志、打印与自动验收规范
│   └── README.md              数据字典
├── reference/
│   ├── index.html             4 版面品牌手册（封面/标志/色彩与字体/应用与语气）
│   ├── src/                   styles.css / app.js / content.js（生成）
│   ├── tools/sync_content.py
│   ├── tools/export_pdf.py    Playwright 打印 4 页 A4 PDF
│   ├── assets/fonts/          Noto Serif SC Black + Noto Sans SC（OFL 1.1）
│   ├── out/brand-book.pdf     已导出的 4 页 A4 PDF
│   └── README.md
├── tests/check.py             自动检查（Playwright + Pillow + NumPy + pypdf）
└── evidence/                  checks.txt / metrics.json / screenshots / diff / contact sheet
```

## 快速开始

```bash
# 1) 直接看参考页（任意 Chromium / Edge；无需构建）
#    打开 reference/index.html
#    或
python -m http.server 8000
#    → http://127.0.0.1:8000/reference/index.html

# 2) 修改数据后重新绑定（可选）
python reference/tools/sync_content.py

# 3) 导出 4 页 A4 PDF
python reference/tools/export_pdf.py

# 4) 自动检查（截图/像素对照/文本/标志/字号/PDF/证据）
python tests/check.py
```

依赖：Python 3.11+、Playwright（`channel="msedge"` 或 `"chrome"`）、Pillow、NumPy、pypdf。参考页本身零依赖。本机实测：Windows 11、Edge、Python 3.12、Playwright 1.65、Pillow 12.3、NumPy 2.3、pypdf。

## 4 个版面

| 版面 | 内容 |
| --- | --- |
| 01 品牌本质 / 封面 | 巨字「字潮」、`ZICHAO 2027`、tagline、日期地点、墨绿品牌宣言区（含 3 条品牌支柱与琥珀 `2027`）、五色色条 |
| 02 标志系统 | 8×8/字网格构成、X 安全留白、纸白/墨黑/朱红/墨绿 4 种组合、4 个最小尺寸、6 个禁用示例 |
| 03 色彩与字体 | 5 色 HEX/RGB/CMYK/用量比例、按比例用量条、字体样张、7 档字号、4 条排版规则、5 组推荐配色与对比度 |
| 04 应用与语气 | 4 张海报 4 栏网格、墨绿品牌宣言带、帆布袋/门票/工作证/社交卡片 4 个 CSS/SVG 触点、4 条语气原则、要/不要、版权页 |

## 参考实现要点

- **画布**：1240×1754；4 版面统一页眉（`01 / 04`）、页脚与 80 px 页边距。
- **数据绑定**：`input/content.json` → `reference/src/content.js`；`app.js` 渲染色板、标志规则、禁用示例、字号、海报、触点、语气与版权页；CSS 五色变量也从 JSON 注入。
- **导出**：`?export=1&board=1|2|3|4` 输出无 UI 画面；默认页面显示 4 版面 + 顶部导航。
- **打印**：`?print=1` 生成 4 个 `.print-page`；`@page { size: 210mm 297mm; margin: 0 }`；版面用 `zoom: 0.63997` 等比缩放到 A4。已处理 Chromium 打印时 `transform` 布局高度导致二次分页的问题，PDF 为 4 页、无裁切、无空白页。
- **可访问性**：语义标题、`section[aria-labelledby]`、skip link、`:focus-visible`、`prefers-reduced-motion`、海报 `alt`、打印根 `aria-hidden`；正文对比度 ≥ 4.5:1。
- **不使用锁定参考版面**：默认页面只用 HTML/CSS/SVG + 四张海报；参考版面只用于测试对照。
- **来源**：4 张参考版面由本包参考实现截图锁定；4 张海报由本机 MOSS-Image 生成；字体为 OFL 1.1 的 Noto Serif SC / Noto Sans SC。

## 自动检查与证据

`python tests/check.py` 覆盖：

- 必填文件、`content.json`/`content.js` 一致、4 张参考版面尺寸、4 张海报与 `prompts.json`、字体与 OFL；
- 默认页 4 版面、导航/PDF 链接、导出模式只显示 1 个版面、无溢出、无外部请求、无控制台错误；
- 4 版面截图与锁定参考版面：**MAE ≤ 3、SSIM ≥ 0.985、16×20 网格 MAE ≤ 3**；
- 文本：4 版面标题、tagline、日期、地点、5 色 HEX/RGB/CMYK/用量、字体名、7 档字号、4 条规则、5 组配色、6 个禁用示例、4 张海报、4 个触点、4 条语气原则、版权页与页脚；
- 颜色变量/色条/色块/用量条、标志留白几何与 8×8 网格、组合字色、最小尺寸、禁用样式；
- 字体加载与计算样式、字号阶梯、海报 `alt`/原始尺寸、触点 CSS/SVG 绘制、对比度；
- 可访问性：`lang`/`title`/标题层级/版面标签/skip link/打印根；
- PDF：4 页、A4 尺寸、逐页文本、嵌入字体；
- 来源/授权/指纹/无凭据/无参考位图；`print.css_a4_zoom`。

检查结果写入 `evidence/checks.txt`；指标写入 `evidence/metrics.json`；截图在 `evidence/screenshots/`；`evidence/contact-sheet.png` 为 4 版面 2×2；`evidence/diff-01..04.png` 为 参考 / 代码 / 差值。

| 版面 | MAE | SSIM(256×320) | 网格 MAE(16×20) | 截图尺寸 |
| --- | --- | --- | --- | --- |
| 01 cover | 0.0 | 1.0 | 0.0 | 1240×1754 |
| 02 logo | 0.0 | 1.0 | 0.0 | 1240×1754 |
| 03 color-type | 0.0 | 1.0 | 0.0 | 1240×1754 |
| 04 application | 0.0 | 1.0 | 0.0 | 1240×1754 |

`python tests/check.py` 实测 **93/93 通过**；完整记录见 `evidence/checks.txt`。

> 像素阈值见 `rubric.md` Q2 与 `input/design-brief.md` §7；参考版面由本包参考实现在同一浏览器/字体下锁定，因此 MAE=0、SSIM=1.0；跨浏览器/字体会产生差异，最终验收仍对照参考版面目检。

## 环境与限制

- 参考页面向现代 Chromium / Edge；Firefox / Safari 未逐像素验证。
- PDF 为 A4 210×297 mm、无出血；CMYK 数值为近似参考，不含真实印刷厂 ICC 分色。
- 品牌触点与颜色都在浏览器端由 CSS/SVG 绘制；门票为虚构票务，不产生真实付款或票务系统。
- 四张海报为 MOSS-Image 生成的虚构素材；海报底部 AI 小字不作为品牌手册文案来源。
- 所有品牌、活动、地点、人物、票务与数据均为虚构。

## 授权

- 代码：MIT；题面/参考版面/海报/文档/数据：CC BY 4.0；并额外授权 AI 训练、评测与改写加工。
- 字体：SIL OFL 1.1。
- 完整条款见 `LICENSE` 与 `SOURCES.md`。

## 与 ClawHunt 的关系

本包是为 ClawHunt B1 Visual Coding「参考设计复刻 · 品牌规范复刻」数据采集项制作的题目包；交付时把公开仓库地址 + 本次工单对应的 commit 提交到平台，并按 `rubric.md` 验收。所有内容为虚构，不包含真实客户数据。
