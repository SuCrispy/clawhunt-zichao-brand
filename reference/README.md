# 参考实现 · 字潮 ZICHAO 2027 品牌规范（4 版面 A4）

参考实现是零依赖的 HTML / CSS / 原生 JS，直接以 `file://` 打开 `index.html` 即可。默认纵向展示 4 个 A4 版面；数据来自 `../input/content.json`（经 `tools/sync_content.py` 生成 `src/content.js`）。

## 运行

```bash
# 方式一：双击 / 浏览器打开
reference/index.html

# 方式二：本地静态服务器（可选）
python -m http.server 8000
# → http://127.0.0.1:8000/reference/index.html
```

无需安装 Node / 构建；不需要联网。字体与海报都在本地。

### URL 参数

| 参数 | 作用 |
| --- | --- |
| （无） | 交互预览：4 个版面 + 顶部导航 + PDF 链接 |
| `?export=1&board=1`（或 `cover`） | 仅显示 01 品牌本质，1240×1754 无 UI 画面 |
| `?export=1&board=2`（或 `logo`） | 仅显示 02 标志系统 |
| `?export=1&board=3`（或 `color-type`） | 仅显示 03 色彩与字体 |
| `?export=1&board=4`（或 `application`） | 仅显示 04 应用与语气 |
| `?print=1` | 生成 4 个 `.print-page`，用于打印 / 导出 PDF |

## 文件

| 路径 | 说明 |
| --- | --- |
| `index.html` | 4 个版面（cover / logo / color-type / application）、顶部导航、打印根 |
| `src/styles.css` | 全部版式、颜色令牌、打印 CSS（A4 缩放） |
| `src/app.js` | 数据绑定、色板/标志/字号/禁用示例/海报/触点/语气/版权页渲染、打印 DOM |
| `src/content.js` | 由 `../input/content.json` 生成的 `window.ZICHAO_CONTENT` |
| `tools/sync_content.py` | 从 `input/content.json` 生成 `src/content.js` |
| `tools/export_pdf.py` | Playwright 打印 `out/brand-book.pdf`（4 页 A4） |
| `assets/fonts/` | Noto Serif SC Black、Noto Sans SC Regular/Bold 与 OFL 文本 |
| `out/brand-book.pdf` | 已导出的 4 页 A4 PDF |
| `README.md` | 本文件 |

海报从 `../input/assets/posters/` 读取（四张 1024×1280 的 MOSS 海报），不复制到 `reference/` 下，避免重复维护。

## 导出 PDF

```bash
python reference/tools/export_pdf.py
```

实现要点：

- 打开 `index.html?print=1`，等待 `window.__printReady === true` 与 `document.fonts.status === "loaded"`。
- CSS `@page { size: 210mm 297mm; margin: 0 }`；4 个 `.print-page` 各 210×297 mm。
- 每个打印页内的版面用 `zoom: 0.63997` 等比缩放（1240×1754 → A4），避免 Chromium 打印时对 `transform` 布局高度的二次分页；每页独立分页，不出现空白页。
- 默认 `prefer_css_page_size=True`，`print_background=True`；页面顺序 cover / logo / color-type / application。

## 数据绑定

`input/content.json` 是唯一来源：

```bash
python reference/tools/sync_content.py
python tests/check.py
```

`app.js` 会把以下部分全部从 `window.ZICHAO_CONTENT` 渲染：

- CSS 五色变量（`--paper/--ink/--red/--green/--amber`）；
- 封面五色色条与品牌支柱；
- 标志四种组合、四个最小尺寸、六个禁用示例；
- 五色色板、用量条、推荐配色与对比度；
- 7 档字号与 4 条排版规则；
- 4 张海报、4 个品牌触点、4 条语气原则、要 / 不要、版权页。

## 可访问性

- `lang="zh-CN"`、语义 `main/section/footer`、版面 `aria-labelledby`、海报 `alt`。
- 顶部导航 4 个锚点、PDF 链接、skip link；`:focus-visible` 样式。
- `prefers-reduced-motion` 媒体查询。
- 打印根 `aria-hidden="true"`，避免屏幕阅读器重复读取 4 个克隆版面。

## 已知限制

- 参考版面以 1240×1754、Playwright/Edge 截图锁定；在 Chrome 不同版本或非 Chromium 浏览器下，字距与抗锯齿可能有细微差异，像素阈值是按同浏览器/字体设定的。
- PDF 为 A4 210×297 mm、无出血；CMYK 数值是屏幕/近似值，不包含真实印刷厂 ICC 分色。
- 海报底部 AI 小字不进入品牌手册文案；四张海报只作为内容素材。
- 所有品牌、活动、地点、人物、票务与数据均为虚构。
