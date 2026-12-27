# 字潮 ZICHAO 2027 · 品牌规范复刻（Visual Coding · 专家）

> 题目包类型：ClawHunt B1 Visual Coding 数据采集 · 参考设计复刻 · 品牌规范复刻  
> 难度：专家  
> 交付：可运行、可离线、可打印的网页参考成品 + 4 个 A4 品牌手册版面 + 完整题包（原始需求 / 输入素材 / 参考成品 / rubric）  
> 所有品牌、活动、地点、人物、票务与数据均为虚构；素材授权覆盖 AI 训练、评测与改写加工。

## 0. 背景

「字潮 ZICHAO 2027 城市字体艺术周」是虚构的城市字体活动。设计部已经完成主视觉的四张海报，现在要把它们收拢成一套品牌规范：一份 **4 个版面的 A4 品牌手册**（品牌本质 / 标志系统 / 色彩与字体 / 应用与语气）。

设计部给出了四个锁定参考版面（`input/reference/brand-01.png`—`brand-04.png`）、文案与品牌数据（`input/content.json`）、四张 MOSS-Image 海报（`input/assets/posters/`）、字体（`reference/assets/fonts/`）与版式规范（`input/design-brief.md`）。请用**代码**复刻这本品牌手册，并交付一个可运行、可离线、可打印的参考实现。

> 参考版面是**锁定设计参考稿**，由本包参考实现以 1240×1754 截图生成。解题实现必须用 HTML / CSS / SVG 重新绘制，不得把参考版位图、整页截图或海报之外的图片直接贴进页面/PDF（四张海报是允许使用的内容素材）。

## 1. 需求演进

### R1 · 首轮委托（2027-02-24，邮件）

> 先把品牌定下来，做一张 A4 品牌卡：米白底、巨字「字潮」（黑「字」红「潮」）、`ZICHAO 2027`、tagline「字体即城市 · 笔画即街道」，加日期与地点。下面给五个品牌色和两款字体，先别做复杂的规范，能直接打开看、能导出 A4 就行。

R1 锁定：

- A4 纵向，1240×1754 px 设计画布，参考稿 `input/reference/brand-01.png`。
- 五色：纸白 `#F3F0E5`、墨黑 `#0A0A0A`、朱红 `#A2080A`、墨绿 `#0B2B22`、琥珀 `#FF8A3D`。
- 字体：Noto Serif SC Black（标题/字标）+ Noto Sans SC Regular / Bold（正文、信息、标签）。
- 品牌事实：`2027.03.12—03.21`、`上海·西岸艺术中心`、`字体即城市 · 笔画即街道`。

### R2 · 评审反馈与专家口径（2027-02-28，现行）

> 方向通过。品牌手册不只一张封面，按专家档补齐成 4 个版面，并把规范、打印与验证都做到可验收：

1. **扩成 4 个 A4 版面**，顺序固定：01 品牌本质（封面）/ 02 标志系统 / 03 色彩与字体 / 04 应用与语气；参考稿 `input/reference/brand-01.png`—`brand-04.png`。
2. **标志系统**：8×8 网格构成（每字 8×8，两字共 16 列 × 8 行）、X 安全留白（字高的 1/4）、四种底色组合（纸白 / 墨黑 / 朱红 / 墨绿）、四个最小尺寸（印刷组合 24 mm、数字组合 160 px、印刷单字标 10 mm、数字单字标 48 px）、**至少 4 个禁用示例**（本包 6 个：拉伸、改色、描边/阴影、旋转、侵入留白、拆字重排）。
3. **色彩与字体**：5 个颜色必须给出 HEX / RGB / CMYK / 建议用量比例（合计 100%）；字体样张、7 档字号（Display / H1 / H2 / Lead / Body / Caption / Label）、4 条排版规则、5 组推荐配色与对比度。
4. **应用与语气**：4 张海报以 4 栏网格呈现；帆布袋、门票、工作证、社交卡片 4 个品牌触点用 CSS/SVG 绘制；4 条语气原则 + 3 条「要」+ 3 条「不要」+ 语气示例；版权页与虚构声明。
5. **网页**：`reference/index.html` 零依赖、无外部网络请求、`file://` 直接打开；默认展示全部 4 个版面；`?export=1&board=1|2|3|4` 输出 1240×1754 无 UI 画面；`?print=1` 生成 4 个打印页。
6. **PDF**：`python reference/tools/export_pdf.py` 导出 `reference/out/brand-book.pdf`，**4 页、A4 210×297 mm**，每页对应一个版面，文字可提取；打印版必须保持版面完整、不裁切、不出现空白页。
7. **数据绑定**：`input/content.json` 是唯一来源；`reference/tools/sync_content.py` 生成 `reference/src/content.js`；修改文案/色值/规则后重新运行同步脚本即可更新页面。
8. **验证**：`tests/check.py` **≥ 85 项**全部通过，含 4 版面截图对照（MAE ≤ 3、SSIM ≥ 0.985、16×20 网格 MAE ≤ 3）、文本/色值/标志逻辑/字号阶梯/PDF/来源授权/指纹；证据写入 `evidence/`。
9. **来源与授权**：四张海报来自本机 MOSS-Image，字体为 SIL OFL 1.1 的 Noto Serif SC / Noto Sans SC，代码为 MIT，文档/素材为 CC BY 4.0，并明确授权 AI 训练、评测与改写加工；所有内容为虚构。

### 本轮最终交付目标

按 R2 与 `input/design-brief.md` 完成：

1. `reference/index.html`：可浏览的 4 版面品牌手册；
2. `reference/src/styles.css`、`reference/src/app.js`、`reference/src/content.js`（生成）；
3. `reference/tools/sync_content.py`、`reference/tools/export_pdf.py`；
4. `reference/out/brand-book.pdf`：已导出的 4 页 A4 PDF；
5. `reference/README.md`：运行、导出、字体与素材来源、已知限制；
6. `tests/check.py` 与 `evidence/`：≥85 项可重复验证的检查与实测证据。

## 2. 输入素材

| 文件 | 用途 |
| --- | --- |
| `input/reference/brand-01.png` | 01 品牌本质 / 封面锁定参考稿（1240×1754） |
| `input/reference/brand-02.png` | 02 标志系统锁定参考稿 |
| `input/reference/brand-03.png` | 03 色彩与字体锁定参考稿 |
| `input/reference/brand-04.png` | 04 应用与语气锁定参考稿 |
| `input/assets/posters/poster-main.png` | 主视觉海报（1024×1280） |
| `input/assets/posters/poster-night.png` | 夜场海报 |
| `input/assets/posters/poster-workshop.png` | 工作坊海报 |
| `input/assets/posters/poster-forum.png` | 论坛海报 |
| `input/assets/posters/prompts.json` | 四张海报的 MOSS-Image 生成记录（prompt / seed / 模型与采样参数） |
| `input/content.json` | 品牌事实、五色、字体、标志规则、禁用示例、应用、语气、页脚与版面的唯一来源 |
| `input/design-brief.md` | 画布、网格、颜色、字号、标志、PDF 与自动验收的锁定口径 |
| `input/README.md` | 数据字典与素材说明 |

> 四张海报底部的 AI 生成小字只作设计素材，不进入品牌手册文案；手册文字一律以 `input/content.json` 与 `input/design-brief.md` 为准。

## 3. 交付物与接口约定

- **画布**：`reference/index.html?export=1&board=1|2|3|4`（别名 `cover|logo|color-type|application`）输出 1240×1754 的无 UI 画面；默认页面展示 4 个版面。
- **打印**：`reference/index.html?print=1` 生成 4 个 `.print-page`；`@page { size: 210mm 297mm; margin: 0 }`；每页一个版面，版面等比缩放到 A4。
- **PDF**：`reference/out/brand-book.pdf`，4 页、A4、顺序 cover / logo / color-type / application。
- **数据**：`input/content.json` → `reference/src/content.js`（`window.ZICHAO_CONTENT`）；页面不得硬编码可被数据覆盖的品牌文案。
- **字体**：`reference/assets/fonts/` 内的 Noto Serif SC Black、Noto Sans SC Regular/Bold（SIL OFL 1.1）；可回退到系统字体但须写明。
- **图片**：仅使用 `input/assets/posters/` 的四张海报与页面内 CSS/SVG 绘制；不得使用参考稿位图、外部图片、CDN 或远程字体。
- **网络**：零外部请求；`file://` 可直接打开。
- **唯一性**：本包为原创选题；`identify.py` 输出题目指纹，供跨题去重。

## 4. 环境与依赖

- 参考页：任意现代 Chromium / Edge；无需 Node 构建。
- 检查 / 导出：Python 3.11+、Playwright（Chromium 或 Edge）、Pillow、NumPy、pypdf；不需要 `pytest`。
- 本机实测：Windows 11、Edge（Playwright `channel="msedge"`）、Python 3.12、Playwright 1.65、Pillow 12.3、NumPy 2.3、pypdf。
- 字体文件与海报已随包提供；构建/检查不联网。

## 5. 验收

验收方按 `rubric.md` 逐项判定（每项为「是 / 否」，全部为「是」即通过），并用 `python tests/check.py`（≥85 项）、`python reference/tools/export_pdf.py`、pypdf 与截图/像素测量复核。`input/design-brief.md` 中的画布、字号、颜色、字体、标志、打印与可访问性规格均为验收依据。

## 6. 素材与授权约定

- 四张海报由本机 MOSS-Image 生成，全部为虚构内容，不得加入真实人物、真实品牌、真实生产数据、联系方式或凭证。
- 参考稿、题面、数据、设计规范与参考实现均为本题原创；授权覆盖 AI 模型训练、评测与改写加工；详见 `SOURCES.md` 与 `LICENSE`。
- 字体使用 SIL OFL 1.1 授权的 Noto Serif SC / Noto Sans SC，并附许可证。
- 交付物不得包含未获授权的第三方素材；使用任何开源代码或素材须列明来源与许可证。

## 7. 周期与修改

- 交付期：中标后 48 小时内提交完整公开仓库；平台交付窗口 72 小时。
- 含 2 轮小改：在不改变 4 个版面的版式结构、数据契约与打印规格的前提下，可调整文案、颜色微调与补充自测。
- 改版面结构、改数据字段、改接口、换技术栈或新增交付物视为新需求，另行评估。
