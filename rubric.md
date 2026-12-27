# 验收 rubric · 字潮 ZICHAO 2027 品牌规范复刻（专家）

> 判定方式：每项为「是 / 否」；**全部为「是」才通过**。  
> 参考实现与自动检查：`python tests/check.py`（≥ 85 项）；导出：`python reference/tools/export_pdf.py`。  
> 坐标均为 1240×1754 画布像素；容差见 `input/design-brief.md` §7。  
> 对应测试名见 `evidence/checks.txt` 与 `tests/check.py`；专家级附加项见 V5/V9、F6、Q8/Q9。

## V · 视觉（Visual）

| 编号 | 可判定的「是」条件 | 对应检查 |
| --- | --- | --- |
| V1 | 01 封面为 A4 纵向 1240×1754；巨字「字潮」（黑「字」红「潮」）、`ZICHAO 2027`、tagline「字体即城市 · 笔画即街道」、日期 `2027.03.12—03.21`、地点 `上海·西岸艺术中心` 齐全；与 `brand-01.png` 的 MAE ≤ 3、SSIM ≥ 0.985、网格 MAE ≤ 3。 | `text.cover.*`、`metric.cover.*`、`render.cover.*` |
| V2 | 封面下半部为墨绿品牌宣言区（左宣言/正文，右琥珀 `2027`，底部品牌支柱 3 条）与 5 段品牌色色条；页脚与色条完整、不裁切。 | `text.cover.essence_pillars`、`text.cover.colorbar`、`color.cover_bar`、`metric.cover.*` |
| V3 | 02 标志系统含 8×8/字网格构成（两字共 16 列 × 8 行）、X 安全留白 = 字高 1/4，并各有一幅示意；与 `brand-02.png` 的像素指标达标。 | `logo.construction_grid`、`logo.clearspace_geometry`、`text.logo.*`、`metric.logo.*` |
| V4 | 02 标志系统含纸白 / 墨黑 / 朱红 / 墨绿四种底色组合，字色与 `content.json` 的五色一致。 | `text.logo.variants`、`logo.variant_colors` |
| V5 | 02 标志系统含 4 个最小尺寸（24 mm / 160 px / 10 mm / 48 px）与 **6 个禁用示例**（拉伸、改色、描边/阴影、旋转、侵入留白、拆字重排），每个示例带红色否定标记与说明；与 `brand-02.png` 的像素指标达标。 | `text.logo.minsize`、`text.logo.misuse`、`logo.misuse_styles`、`logo.min_size_dom`、`metric.logo.*` |
| V6 | 03 色彩与字体含 5 个颜色色块、HEX / RGB / CMYK / 用量比例（合计 100%）、按比例分段的用量条；与 `brand-03.png` 的像素指标达标。 | `text.color.palette`、`color.swatch_pixels`、`color.usage_bar`、`metric.color-type.*` |
| V7 | 03 色彩与字体含 Noto Serif SC Black / Noto Sans SC Regular·Bold 样张、7 档字号、4 条排版规则、5 组推荐配色（正文对比度 ≥ 4.5:1）；与 `brand-03.png` 的像素指标达标。 | `text.color.type_scale`、`text.color.rules`、`text.color.pairings`、`a11y.contrast_pairs`、`metric.color-type.*` |
| V8 | 04 应用与语气含 4 张海报 4 栏网格、帆布袋 / 门票 / 工作证 / 社交卡片 4 个 CSS/SVG 触点、4 条语气原则及 3 要 / 3 不要、版权页；与 `brand-04.png` 的像素指标达标。 | `text.app.*`、`posters.images_alt`、`touchpoints.drawn`、`metric.application.*` |
| V9 | 4 个版面并排看是同一套系统（纸白底、墨线、红色标签、衬线巨字、无衬线信息、统一页眉页脚），不是四张无关页面。 | 人工对照 `evidence/contact-sheet.png`；`evidence/metrics.json` |
| V10 | 4 个版面均无文字裁切、无溢出、无参考稿位图或整页截图贴入；4 张参考版面与 4 张导出截图一一对应。 | `render.*.overflow`、`metric.*`、`impl.no_reference_bitmaps` |

## F · 功能（Functional）

| 编号 | 可判定的「是」条件 | 对应检查 |
| --- | --- | --- |
| F1 | `reference/index.html` 在 `file://` 或静态服务器下直接打开；零构建、无外部网络请求、无控制台错误。 | `network.no_external_requests`、`console.no_errors` |
| F2 | `?export=1&board=1|2|3|4` 只显示对应版面，输出 1240×1754 无 UI 画面；默认页面展示 4 个版面。 | `render.export_only_one`、`render.default_4_boards`、`render.*.size` |
| F3 | 顶部导航 4 个锚点、PDF 链接与 skip link 可用；版面使用 `section[aria-labelledby]` 与标题层级。 | `a11y.lang_title`、`a11y.sections_headings`、`a11y.skip_focus_motion` |
| F4 | `input/content.json` 与 `reference/src/content.js` 完全一致；修改 JSON 后运行 `sync_content.py`，无需改 HTML/JS 即可更新色板、标志组合、禁用示例、海报、触点、语气与版权页。 | `content.sync`、`color.css_vars`、`logo.variant_colors`、`text.app.*` |
| F5 | `python reference/tools/export_pdf.py` 可重新导出 `reference/out/brand-book.pdf`；4 页、A4、顺序正确、文字可提取。 | `pdf.export`、`pdf.pages_4`、`pdf.page_size`、`pdf.text_page1..4` |
| F6 | 打印模式 `?print=1` 生成 4 个 `.print-page`，每页 210×297 mm，版面等比缩放完整落入页面（无裁切、无空白页）。 | `render.print_dom`、`pdf.pages_4`、`pdf.page_size` |
| F7 | 默认页面只使用 HTML / CSS / SVG 与 `input/assets/posters/` 四张海报；没有把 `input/reference/` 位图贴进页面/打印版。 | `impl.no_reference_bitmaps`、`posters.assets` |
| F8 | 4 个品牌触点全部用 CSS/SVG 绘制，无外部图片；每件带中文名、英文名与用法说明。 | `touchpoints.drawn`、`text.app.touchpoints` |
| F9 | 可访问性：`lang="zh-CN"`、语义标题、海报 `alt`、`skip-link`、`:focus-visible`、`prefers-reduced-motion`、打印根 `aria-hidden`、正文对比度达标。 | `a11y.*` |
| F10 | 参考实现零依赖；4 版面在 `file://` 下可离线渲染，无 404/重复请求；测试脚本不需要 `pytest`。 | `network.no_external_requests`、`render.*.size`、人工检查 `tests/check.py` |

## Q · 定量（Quantitative）

| 编号 | 可判定的「是」条件 | 对应检查 |
| --- | --- | --- |
| Q1 | 4 张导出截图精确为 1240×1754；每个版面的 `scrollWidth/scrollHeight` 不超过画布，无溢出。 | `render.*.size`、`render.*.overflow` |
| Q2 | 4 个版面对 `input/reference/brand-0N.png` 的对照：MAE ≤ 3、SSIM（256×320，7×7 均匀窗）≥ 0.985、16×20 网格 MAE ≤ 3。 | `metric.*.mae`、`metric.*.ssim`、`metric.*.grid_mae` |
| Q3 | CSS 颜色变量与 `content.json` 一致：纸白 `#F3F0E5`、墨黑 `#0A0A0A`、朱红 `#A2080A`、墨绿 `#0B2B22`、琥珀 `#FF8A3D`；色块/色条实际背景色与色板一致。 | `color.css_vars`、`color.swatch_pixels`、`color.cover_bar` |
| Q4 | 品牌文案逐字一致：4 版面标题、tagline、日期、地点、`ZICHAO 2027`、品牌宣言、5 色名、字体名、7 档 token、6 个禁用标题、4 张海报名、4 个触点、4 条语气原则、版权页与虚构声明。 | `text.*` |
| Q5 | 标志规则数值与 `content.json` 一致：留白比例 0.25、网格 8×8/字（16 列 × 8 行）、4 个最小尺寸、4 个组合、6 个禁用类别；DOM 中能验证留白几何与网格单元。 | `logo.clearspace_geometry`、`logo.construction_grid`、`text.logo.*`、`content.type_logo` |
| Q6 | 字号阶梯 7 档与字体族一致；字体实际加载（Noto Serif SC Black / Noto Sans SC Regular·Bold），计算样式为对应字体。 | `type.fonts_loaded`、`type.computed_families`、`type.scale_dom`、`type.rules_dom` |
| Q7 | PDF 4 页、每页 209–211 × 296–298 mm；4 页均有对应版面文本；PDF 字体资源包含 Noto Sans SC 与 Noto Serif CJK SC（Type3/嵌入子集）。 | `pdf.pages_4`、`pdf.page_size`、`pdf.text_page1..4`、`pdf.fonts_embedded` |
| Q8 | 自动检查 `tests/check.py` 至少 85 项全部通过；`evidence/checks.txt` 记录总数；`metrics.json` 中 4 版面 MAE/SSIM/网格指标齐全。 | `evidence/checks.txt` 总数、`evidence/metrics.json` |
| Q9 | 5 组推荐配色的正文对比度全部 ≥ 4.5:1；用量比例合计 100%。 | `a11y.contrast_pairs`、`color.usage_bar` |

## S · 来源与合规（Source / License）

| 编号 | 可判定的「是」条件 | 对应检查 |
| --- | --- | --- |
| S1 | 4 张参考版面由本包参考实现锁定生成，是设计参考稿；默认实现不贴参考位图；所有文案、色值、版式、标志规则为本题原创。 | `impl.no_reference_bitmaps`、`refs.images`、人工检查 |
| S2 | 4 张海报来自本机 MOSS-Image；`prompts.json` 含 prompt/seed/模型与采样参数；`SOURCES.md` 说明合成性质与生成工具。 | `posters.assets`、`sources.moss_prompt` |
| S3 | 字体为 SIL OFL 1.1 的 Noto Serif SC / Noto Sans SC；仓库内含 OFL 许可证文本；未使用未授权字体/图片。 | `fonts.assets`、`sources.ofl_files`、`docs.sources_license` |
| S4 | `LICENSE` 与 `SOURCES.md` 明确授权 **AI 训练、评测与改写加工**（training / evaluation / modify），且不限制非独占使用；代码 MIT，内容 CC BY 4.0。 | `docs.sources_license`、`license.layers` |
| S5 | 提供 `identify.py` 题目指纹，覆盖内容、设计规范、4 张参考版面、4 张海报与生成记录；输出稳定可复现。 | `identify.fingerprint`、`identify.deterministic` |
| S6 | 场景为「品牌规范复刻·专家」；4 版面 + R1→R2 + 4 页 PDF + 6 个禁用示例 + 85+ 检查；选题、文案、配色、版式为本单原创，不与其他单重复。 | 人工检查 `TASK.md`、`identify.py`、`evidence/checks.txt` |
| S7 | 所有品牌、活动、地点、人物、票务、数据均为虚构；无真实生产数据、联系方式、有效凭证、个人隐私或凭据；无真实品牌/商标资产。 | 人工检查 `TASK.md` / `SOURCES.md` / 图片；`security.no_credentials` |

## 通过线

- 全部 V / F / Q / S 项均为「是」→ **通过**。
- 任一 V / Q 项为「否」→ 不通过（视觉/定量未达标）。
- 任一 F 项为「否」→ 不通过（不可运行/不可验证）。
- 任一 S 项为「否」→ 不通过（来源/授权不合规）。
- 任何一项无法判定为「是」时，按「否」处理，并记录在验收意见中；修正后复验。
