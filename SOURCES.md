# 来源、授权与合规 · 字潮 ZICHAO 2027 品牌规范专家题包

## 1. 锁定参考版面的来源

本包 4 张参考版面（`input/reference/brand-01.png`—`brand-04.png`，1240×1754）由本包参考实现 `reference/index.html` 在 Playwright / Edge（Chromium）下以 `?export=1&board=1..4` 截图生成，生成时间为 2026-12-27（Asia/Shanghai），作为**锁定设计参考稿**交付。它们不是外部素材，也不是 MOSS-Image 生成的图片；默认实现不贴这些位图，而是用 HTML / CSS / 原生 JS 重新绘制，测试用同一浏览器/字体对比截图。

| 项目 | 值 |
| --- | --- |
| 参考画布 | 1240 × 1754 px（A4 纵向，150 dpi 参考） |
| 截图环境 | Windows 11、Playwright 1.65、Edge（`channel=msedge`）、DPR 1 |
| 参考版面 | brand-01 品牌本质 / brand-02 标志系统 / brand-03 色彩与字体 / brand-04 应用与语气 |
| PDF | A4 210×297 mm、4 页、无出血；由 `reference/tools/export_pdf.py` 打印 |
| 锁定方式 | 版式、文案、色彩、标志规则与 `input/design-brief.md` 一致；默认实现必须复现，不能编辑参考稿 |

## 2. 四张海报的来源

`input/assets/posters/poster-main.png`、`poster-night.png`、`poster-workshop.png`、`poster-forum.png` 由本机 **MOSS-Image** 生成，生成时间为 2026-12-27（Asia/Shanghai），全部为虚构设计稿，不包含真实人物、真实品牌、真实活动或生产数据。四张海报是品牌手册「04 应用与语气」的合法内容素材，而不是参考版面的替代品。

| 项目 | 值 |
| --- | --- |
| 生成环境 | ComfyUI 0.42.5（Windows，RTX 4070 Ti SUPER 16 GB） |
| 扩散模型 | `moss_image_sft_int8_convrot.safetensors` |
| 文本编码器 | `qwen3.5_9b_heretic_bf16.safetensors` |
| VAE | `flux2-vae_small.safetensors` |
| 画布 | 1024 × 1280（4:5） |
| 采样 | 25 步，cfg 2.5，`er_sde` / simple，denoise 1.0 |
| 四张 seed | main 20261227；night 20261228；workshop 20261229；forum 20261230 |
| 完整 prompt | `input/assets/posters/prompts.json` |

海报底部的少量小字带有 AI 生成瑕疵；它们只作设计素材，不进入品牌手册文案。品牌手册文字一律以 `input/content.json` 与 `input/design-brief.md` 为准。

## 3. 字体

| 字体 | 文件 | 来源 | 许可证 |
| --- | --- | --- | --- |
| Noto Serif SC Black | `reference/assets/fonts/NotoSerifSC-Black.otf` | [googlefonts/noto-cjk](https://github.com/googlefonts/noto-cjk)（Serif/OTF/SimplifiedChinese） | SIL Open Font License 1.1；见 `OFL-NotoSerifSC.txt` |
| Noto Sans SC Regular / Bold | `reference/assets/fonts/NotoSansSC-Regular.otf`、`NotoSansSC-Bold.otf` | Google Noto（本机 Windows 字体目录中的 Noto Sans SC） | SIL Open Font License 1.1；见 `OFL-NotoSansSC.txt` |

字体文件随仓库提供，供离线渲染与打印；OFL 允许嵌入、再分发与商业使用，须保留许可证与版权声明。除这两个字体外，未使用其他字体文件；CSS 的回退链为系统字体（`SimSun` / `Helvetica Neue` / `Arial` 等）。

## 4. 代码与工具

- `reference/index.html`、`reference/src/styles.css`、`reference/src/app.js`、`reference/src/content.js`（生成）、`reference/tools/sync_content.py`、`reference/tools/export_pdf.py`、`tests/check.py`、`identify.py`：本题原创代码，作者为本次任务执行方（2026-12-27）。
- 参考页 **零第三方运行时依赖**：不引入框架、CDN、远程字体或远程图片；只用 HTML / CSS / 原生 JS 与内联 SVG。
- 离线工具依赖（不随仓库捆绑运行时，需自行安装）：Playwright（Apache-2.0）、Pillow（HPND）、NumPy（BSD-3-Clause）、pypdf（BSD-3-Clause）。这些工具仅用于截图、指标计算与 PDF 检查；各自保留其许可证。
- 参考实现未从其他仓库复制代码；`tests/check.py` 中的 SSIM 与网格误差计算为本题自行实现。

## 5. 授权范围（覆盖训练、评测与改写）

- **代码**（`reference/`、`tests/`、`identify.py`、`tools/`）：以 **MIT License** 授权；详见 `LICENSE`。
- **题面、参考版面、说明文档、数据、海报与证据**（`TASK.md`、`input/`、`rubric.md`、`README.md`、`SOURCES.md`、`evidence/`）：以 **CC BY 4.0** 授权，并**额外明确授权**用于 AI 模型的 **training（训练）、evaluation（评测）与 modification / modify（改写加工）**，包括训练数据的制备、模型评测、再标注、再创作与衍生作品；授权为非独占、全球范围、免版税。
- 允许接收方对参考版面、文案、版式、代码进行改写、翻译、重排、再分发；唯一要求是保留来源说明与许可证文本（CC BY 4.0 署名）。用于模型训练/评测时，建议以本仓库 URL 与 `SOURCES.md` 作为署名来源。
- 字体按其自身 OFL 1.1 授权；不因本仓库的 MIT/CC BY 声明而改变。
- 若接收方将本包用于商业产品，需自行确认其所在司法辖区对 AI 训练数据与合成内容的要求；本包包含的合成海报与虚构品牌不涉及真实个人信息或第三方版权素材。

## 6. 不包含的内容

- 不包含真实人物、真实品牌、真实活动、真实生产数据、联系方式、有效凭证、个人隐私或 API key/token。
- 不包含未获授权的第三方图片、字体、音乐、商标或代码。
- 不包含真实印刷厂 CMYK 分色/ICC 配置；品牌手册 PDF 为 sRGB 屏幕/打样用途，CMYK 数值为近似参考；不声称已完成真实印厂分色。
- 不包含对任何真实活动、品牌或地点的暗示或背书；「字潮 ZICHAO 2027」「西岸艺术中心」等名称与日期均为虚构设定。

## 7. 合成与替代文字说明

四张海报由 AI 生成；画面中的小字、纹理、图形细节可能带有生成模型的特征。品牌手册的文案、色值、标志规则与参考版面由本题代码生成并锁定；若海报与文案/规范冲突，以 `input/content.json`、`input/design-brief.md`、`rubric.md` 为准。

## 8. 引用

- ClawHunt（平台）：https://clawhunt.store
- Noto CJK 字体仓库：https://github.com/googlefonts/noto-cjk
- MOSS-Image（本地部署）：本机 ComfyUI 环境；模型文件与参数见 `input/assets/posters/prompts.json`。

如对授权范围有疑问，请以 `LICENSE` 与本题包的 `SOURCES.md` 为准。
