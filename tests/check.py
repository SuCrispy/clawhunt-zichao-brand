#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification suite for the ZICHAO 2027 brand-guidelines task package.

Run from anywhere:
    python tests/check.py

It launches the local Edge/Chromium through Playwright, captures the four
reference implementations at 1240x1754, compares them with the locked reference
designs, exports and inspects the 4-page A4 PDF, and writes evidence/.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw
from pypdf import PdfReader
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "input" / "reference"
SCREENSHOTS = ROOT / "evidence" / "screenshots"
EVIDENCE = ROOT / "evidence"
PDF_PATH = ROOT / "reference" / "out" / "brand-book.pdf"
BOARDS = [
    ("cover", "01", "brand-01.png"),
    ("logo", "02", "brand-02.png"),
    ("color-type", "03", "brand-03.png"),
    ("application", "04", "brand-04.png"),
]
BROWSER_CHANNELS = ["msedge", "chrome"]
RESULTS = []
TEXT_BY_BOARD = {}


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"name": name, "ok": bool(ok), "detail": str(detail)})
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if detail else ""))


def load_content() -> dict:
    return json.loads((ROOT / "input" / "content.json").read_text(encoding="utf-8"))


def load_js_content() -> dict:
    text = (ROOT / "reference" / "src" / "content.js").read_text(encoding="utf-8")
    m = re.search(r"window\.ZICHAO_CONTENT\s*=\s*(\{.*\});\s*$", text, re.S)
    if not m:
        raise ValueError("content.js does not contain window.ZICHAO_CONTENT")
    return json.loads(m.group(1))


def norm(text: str) -> str:
    return re.sub(r"\s+", "", str(text))


def rgb_of(hex_value: str) -> str:
    hex_value = hex_value.lstrip("#")
    return "rgb(" + ", ".join(str(int(hex_value[i:i + 2], 16)) for i in (0, 2, 4)) + ")"


def fmt_num(value) -> str:
    """Format a number the way JavaScript template literals do (1.0 -> 1)."""
    f = float(value)
    return str(int(f)) if f.is_integer() else str(f)


def launch_browser(p):
    last = None
    for channel in BROWSER_CHANNELS:
        try:
            return p.chromium.launch(channel=channel, headless=True)
        except Exception as exc:  # try the next installed browser
            last = exc
    raise RuntimeError(f"no usable browser channel {BROWSER_CHANNELS}: {last}")


def gray_for_ssim(path: Path, size=(256, 320)) -> np.ndarray:
    im = Image.open(path).convert("L").resize(size, Image.Resampling.LANCZOS)
    return np.asarray(im, dtype=np.float64)


def ssim(a: np.ndarray, b: np.ndarray, win: int = 7) -> float:
    """Mean SSIM with a uniform window, computed on 256x320 grayscale images."""
    from numpy.lib.stride_tricks import sliding_window_view

    p = win // 2
    ap = np.pad(a, p, mode="reflect")
    bp = np.pad(b, p, mode="reflect")
    wa = sliding_window_view(ap, (win, win)).mean(axis=(-1, -2))
    wb = sliding_window_view(bp, (win, win)).mean(axis=(-1, -2))
    wa2 = sliding_window_view(ap * ap, (win, win)).mean(axis=(-1, -2))
    wb2 = sliding_window_view(bp * bp, (win, win)).mean(axis=(-1, -2))
    wab = sliding_window_view(ap * bp, (win, win)).mean(axis=(-1, -2))
    va = wa2 - wa * wa
    vb = wb2 - wb * wb
    cov = wab - wa * wb
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    s = ((2 * wa * wb + c1) * (2 * cov + c2)) / ((wa * wa + wb * wb + c1) * (va + vb + c2))
    return float(s.mean())


def grid_mae(ref_path: Path, impl_path: Path, size=(16, 20)) -> float:
    a = np.asarray(Image.open(ref_path).convert("RGB").resize(size, Image.Resampling.BOX), dtype=float)
    b = np.asarray(Image.open(impl_path).convert("RGB").resize(size, Image.Resampling.BOX), dtype=float)
    return float(np.abs(a - b).mean())


def make_contact_sheet(paths: list[Path], out: Path, labels: list[str]) -> None:
    thumbs = [Image.open(p).convert("RGB").resize((420, 594), Image.Resampling.LANCZOS) for p in paths]
    gap = 24
    w = 420 * 2 + gap + 64
    h = 594 * 2 + gap + 64 + 30
    sheet = Image.new("RGB", (w, h), "#111318")
    draw = ImageDraw.Draw(sheet)
    for i, (im, label) in enumerate(zip(thumbs, labels)):
        x = 32 + (i % 2) * (420 + gap)
        y = 32 + (i // 2) * (594 + gap)
        sheet.paste(im, (x, y))
        draw.text((x + 4, y + 594 + 8), label, fill="#e9e6de")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


def make_diff(ref_path: Path, impl_path: Path, out: Path) -> None:
    ref = Image.open(ref_path).convert("RGB")
    imp = Image.open(impl_path).convert("RGB")
    diff = ImageChops.difference(ref, imp)
    w, h = 400, 566
    panels = [im.resize((w, h), Image.Resampling.LANCZOS) for im in (ref, imp, diff)]
    sheet = Image.new("RGB", (w * 3 + 64, h + 48), "#111318")
    for i, im in enumerate(panels):
        sheet.paste(im, (16 + i * (w + 16), 16))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


def pdf_font_families(reader: PdfReader) -> set[str]:
    families = set()
    for page in reader.pages:
        try:
            res = page.get("/Resources")
            if res is None:
                continue
            fonts = res.get("/Font")
            if not fonts:
                continue
            for ref in fonts.values():
                font = ref.get_object()
                fd = font.get("/FontDescriptor")
                if fd:
                    fam = fd.get_object().get("/FontFamily")
                    if fam:
                        families.add(str(fam))
        except Exception:
            continue
    return families


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    data = load_content()
    palette = {p["id"]: p for p in data["palette"]}
    palette_rgb = {pid: rgb_of(p["hex"]) for pid, p in palette.items()}
    metrics = {}

    # ---- 1. static checks -------------------------------------------------
    required = [
        "TASK.md", "rubric.md", "README.md", "SOURCES.md", "LICENSE", "identify.py",
        "input/content.json", "input/design-brief.md", "input/README.md",
        "input/reference/brand-01.png", "input/reference/brand-02.png",
        "input/reference/brand-03.png", "input/reference/brand-04.png",
        "input/assets/posters/poster-main.png", "input/assets/posters/poster-night.png",
        "input/assets/posters/poster-workshop.png", "input/assets/posters/poster-forum.png",
        "input/assets/posters/prompts.json",
        "reference/index.html", "reference/src/styles.css", "reference/src/app.js",
        "reference/src/content.js", "reference/tools/sync_content.py",
        "reference/tools/export_pdf.py", "reference/README.md",
        "reference/assets/fonts/NotoSerifSC-Black.otf",
        "reference/assets/fonts/NotoSansSC-Regular.otf",
        "reference/assets/fonts/NotoSansSC-Bold.otf",
        "reference/assets/fonts/OFL-NotoSerifSC.txt", "reference/assets/fonts/OFL-NotoSansSC.txt",
        "tests/check.py", "reference/out/brand-book.pdf",
    ]
    missing = [p for p in required if not (ROOT / p).exists()]
    check("files.required", not missing, f"missing={missing}")

    asset_ok = (
        all((REFERENCE / name).exists() for _, _, name in BOARDS)
        and all((ROOT / "input" / "assets" / "posters" / name).exists()
                for name in ["poster-main.png", "poster-night.png", "poster-workshop.png", "poster-forum.png", "prompts.json"])
        and all((ROOT / "reference" / "assets" / "fonts" / name).exists()
                for name in ["NotoSerifSC-Black.otf", "NotoSansSC-Regular.otf", "NotoSansSC-Bold.otf",
                             "OFL-NotoSerifSC.txt", "OFL-NotoSansSC.txt"])
    )
    check("files.assets", asset_ok, "reference boards, posters, fonts and OFL files")

    try:
        js_content = load_js_content()
        check("content.sync", js_content == data, "reference/src/content.js matches input/content.json")
    except Exception as exc:
        check("content.sync", False, str(exc))

    task = data.get("task", {})
    check(
        "content.task",
        task.get("schema") is None
        and data.get("schema") == "zichao-brand-2027/v1"
        and task.get("scene") == "品牌规范复刻"
        and task.get("difficulty") == "专家"
        and task.get("boards") == 4
        and task.get("canvas", {}).get("width") == 1240
        and task.get("canvas", {}).get("height") == 1754
        and task.get("pdf", {}).get("pages") == 4
        and task.get("pdf", {}).get("pageSize") == "A4",
        "schema/scene/difficulty/canvas/pdf",
    )

    hex_ok = all(re.fullmatch(r"#[0-9A-Fa-f]{6}", p.get("hex", "")) for p in data.get("palette", []))
    check(
        "content.palette",
        len(data.get("palette", [])) == 5
        and {p.get("id") for p in data.get("palette", [])} == {"paper", "ink", "red", "green", "amber"}
        and sum(int(p.get("ratio", 0)) for p in data.get("palette", [])) == 100
        and hex_ok,
        "5 palette tokens, ratios sum 100, hex format",
    )

    logo = data.get("logo", {})
    type_data = data.get("type", {})
    check(
        "content.type_logo",
        len(type_data.get("families", [])) == 2
        and len(type_data.get("scale", [])) == 7
        and len(type_data.get("rules", [])) == 4
        and logo.get("clearSpace", {}).get("ratio") == 0.25
        and logo.get("construction", {}).get("columns") == 16
        and logo.get("construction", {}).get("rows") == 8
        and len(logo.get("variants", [])) == 4
        and len(logo.get("minSize", [])) == 4
        and len(logo.get("misuse", [])) == 6,
        "2 families / 7 scale / 4 rules / logo 0.25 / 16x8 / 4 variants / 4 min / 6 misuse",
    )

    voice = data.get("voice", {})
    check(
        "content.application_voice",
        len(data.get("posters", [])) == 4
        and len(data.get("applications", [])) == 4
        and len(data.get("pairings", [])) == 5
        and len(voice.get("principles", [])) == 4
        and len(voice.get("dos", [])) == 3
        and len(voice.get("donts", [])) == 3
        and len(data.get("colophon", {}).get("lines", [])) == 4,
        "4 posters / 4 applications / 5 pairings / 4 voice principles / 3+3 do-dont / colophon",
    )

    ref_sizes = {}
    ref_ok = True
    for _, _, name in BOARDS:
        p = REFERENCE / name
        if not p.exists():
            ref_ok = False
            continue
        size = Image.open(p).size
        ref_sizes[name] = size
        ref_ok = ref_ok and size == (1240, 1754)
    check("refs.images", ref_ok, str(ref_sizes))

    poster_sizes = {}
    try:
        prompts = json.loads((ROOT / "input" / "assets" / "posters" / "prompts.json").read_text(encoding="utf-8"))
        poster_ok = True
        for name in ["poster-main.png", "poster-night.png", "poster-workshop.png", "poster-forum.png"]:
            p = ROOT / "input" / "assets" / "posters" / name
            size = Image.open(p).size
            poster_sizes[name] = size
            poster_ok = poster_ok and size == (1024, 1280)
        poster_ok = poster_ok and prompts.get("model", {}).get("name") == "MOSS-Image" and len(prompts.get("posters", [])) == 4
        check("posters.assets", poster_ok, str(poster_sizes))
    except Exception as exc:
        check("posters.assets", False, str(exc))
        prompts = {}

    font_files = sorted(p.name for p in (ROOT / "reference" / "assets" / "fonts").glob("*"))
    check(
        "fonts.assets",
        all(name in font_files for name in ["NotoSerifSC-Black.otf", "NotoSansSC-Regular.otf", "NotoSansSC-Bold.otf",
                                           "OFL-NotoSerifSC.txt", "OFL-NotoSansSC.txt"]),
        str(font_files),
    )

    html_text = (ROOT / "reference" / "index.html").read_text(encoding="utf-8")
    css_text = (ROOT / "reference" / "src" / "styles.css").read_text(encoding="utf-8")
    app_text = (ROOT / "reference" / "src" / "app.js").read_text(encoding="utf-8")
    impl_text = html_text + "\n" + css_text + "\n" + app_text
    check(
        "impl.no_reference_bitmaps",
        not re.search(r"brand-0[1-4]\.png", impl_text)
        and not re.search(r"input/reference/[^\"'\s]+\.png", impl_text)
        and not re.search(r"reference/brand-0[1-4]", impl_text),
        "no locked reference bitmap referenced by HTML/CSS/JS",
    )
    check(
        "impl.no_external_urls",
        not re.search(r'(?:src|href)=["\']https?://', html_text)
        and "url(http" not in css_text
        and "fetch(" not in app_text
        and "import(" not in app_text,
        "no CDN / remote font / remote image / fetch",
    )

    task_md = (ROOT / "TASK.md").read_text(encoding="utf-8")
    rubric_md = (ROOT / "rubric.md").read_text(encoding="utf-8")
    sources_md = (ROOT / "SOURCES.md").read_text(encoding="utf-8")
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    check(
        "docs.r1_r2_expert",
        all(token in task_md for token in ["R1", "R2", "专家", "品牌规范复刻", "禁用示例", "4 个 A4 版面"]),
        "TASK has R1 -> R2, expert, 4 boards, misuse",
    )
    check(
        "docs.rubric",
        all(token in rubric_md for token in ["## V", "## F", "## Q", "## S", "是 / 否", "`metric.cover.*`", "`pdf.pages_4`"]),
        "rubric has V/F/Q/S, yes/no and test names",
    )
    sources_ok = (
        all(token in sources_md.lower() for token in ["training", "evaluation", "modify", "moss-image", "cc by 4.0"])
        and all(token in sources_md for token in ["SIL Open Font License", "Noto Serif SC", "Noto Sans SC"])
    )
    license_ok = all(token in license_text for token in ["MIT License", "CC BY 4.0", "SIL Open Font License",
                                                         "AI Training / Evaluation / Modification"])
    check("docs.sources_license", sources_ok and license_ok,
          "sources/license: AI training-eval-modify, MIT, CC BY 4.0, OFL")

    scan_files = [
        "TASK.md", "rubric.md", "README.md", "SOURCES.md", "LICENSE", "identify.py",
        "input/content.json", "input/design-brief.md", "input/README.md",
        "reference/index.html", "reference/src/styles.css", "reference/src/app.js",
        "reference/src/content.js", "reference/README.md",
    ]
    secret_patterns = [r"ghp_[A-Za-z0-9]{10,}", r"github_pat_[A-Za-z0-9_]{10,}", r"sk-[A-Za-z0-9]{12,}",
                       r"Authorization:\s*Bearer", r"\.clawhunt", r"agent\.env"]
    hits = []
    for rel in scan_files:
        p = ROOT / rel
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for pat in secret_patterns:
            if re.search(pat, text):
                hits.append(f"{rel}:{pat}")
    check("docs.no_credentials", not hits, f"hits={hits}")

    try:
        proc = subprocess.run([sys.executable, str(ROOT / "identify.py"), "--json"],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        ident = json.loads(proc.stdout)
        check(
            "identify.fingerprint",
            proc.returncode == 0
            and len(ident.get("fingerprint", "")) == 64
            and all(k in ident for k in ["semantic_sha256", "references_sha256", "posters_sha256", "design_brief_sha256"])
            and ident.get("scene") == "品牌规范复刻"
            and ident.get("difficulty") == "专家",
            ident.get("fingerprint", "")[:16] + "…",
        )
        proc2 = subprocess.run([sys.executable, str(ROOT / "identify.py"), "--json"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        ident2 = json.loads(proc2.stdout)
        check("identify.deterministic", proc2.returncode == 0 and ident2.get("fingerprint") == ident.get("fingerprint"), "two runs identical")
    except Exception as exc:
        check("identify.fingerprint", False, str(exc))
        check("identify.deterministic", False, str(exc))

    ofl_ok = True
    for name in ["OFL-NotoSerifSC.txt", "OFL-NotoSansSC.txt"]:
        p = ROOT / "reference" / "assets" / "fonts" / name
        ofl_ok = ofl_ok and p.exists() and ("SIL OPEN FONT LICENSE" in p.read_text(encoding="utf-8", errors="replace").upper()
                                            or "open font license" in p.read_text(encoding="utf-8", errors="replace").lower())
    check("sources.ofl_files", ofl_ok and "SIL Open Font License 1.1" in sources_md, "OFL texts and SOURCES font licence")

    prompt_ok = (
        prompts.get("model", {}).get("name") == "MOSS-Image"
        and len(prompts.get("posters", [])) == 4
        and all(p.get("prompt") and isinstance(p.get("seed"), int) for p in prompts.get("posters", []))
    )
    check("sources.moss_prompt", prompt_ok, "prompts.json: model MOSS-Image / 4 prompts / 4 seeds")

    check(
        "print.css_a4_zoom",
        "@page { size: 210mm 297mm; margin: 0; }" in css_text
        and "zoom: 0.63997" in css_text
        and ".print-page" in css_text
        and "page-break-after: always" in css_text,
        "A4 page rule, zoom fit, print-page pagination",
    )

    # ---- 2. browser rendering --------------------------------------------
    external_requests = []
    console_errors = []
    facts = {}
    default_ok = False
    export_only_one = False
    try:
        with sync_playwright() as p:
            browser = launch_browser(p)
            page = browser.new_page(viewport={"width": 1240, "height": 1754}, device_scale_factor=1)
            page.on("request", lambda r: external_requests.append(r.url)
                    if not r.url.startswith(("file:", "data:")) else None)
            page.on("pageerror", lambda e: console_errors.append(str(e)))
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)

            # default page
            page.goto((ROOT / "reference" / "index.html").as_uri(), wait_until="load")
            page.wait_for_function("window.__brandReady === true", timeout=60000)
            page.wait_for_function("document.fonts.status === 'loaded'", timeout=60000)
            page.wait_for_timeout(120)
            default_info = page.evaluate("""() => ({
              boards: document.querySelectorAll('main > section.board').length,
              exportClass: document.body.classList.contains('export'),
              nav: [...document.querySelectorAll('.board-nav a')].map(a => a.getAttribute('href')),
              pdf: document.querySelector('.pdf-link')?.getAttribute('href'),
              skipHref: document.querySelector('.skip-link')?.getAttribute('href'),
              skipTarget: !!document.querySelector('.skip-link') && !!document.getElementById((document.querySelector('.skip-link')?.getAttribute('href') || '#').slice(1)),
              lang: document.documentElement.lang,
              title: document.title,
              h1: document.querySelectorAll('h1').length,
              h2: document.querySelectorAll('h2').length,
              sections: [...document.querySelectorAll('main > section.board')].map(s => {
                const id = s.getAttribute('aria-labelledby');
                return {labelledby: id, exists: !!(id && document.getElementById(id))};
              }),
              printRootAria: document.querySelector('#printRoot')?.getAttribute('aria-hidden'),
              printRootDisplay: getComputedStyle(document.querySelector('#printRoot')).display
            })""")
            default_ok = (
                default_info["boards"] == 4
                and not default_info["exportClass"]
                and default_info["nav"] == ["#board-1", "#board-2", "#board-3", "#board-4"]
                and default_info["pdf"] == "out/brand-book.pdf"
                and default_info["skipHref"] == "#boards"
                and default_info["skipTarget"]
            )
            check("render.default_4_boards", default_ok, str(default_info))
            check("a11y.lang_title", default_info["lang"] == "zh-CN" and "品牌规范" in default_info["title"],
                  f"lang={default_info['lang']} title={default_info['title']}")
            check("a11y.sections_headings",
                  len(default_info["sections"]) == 4
                  and all(s["labelledby"] and s["exists"] for s in default_info["sections"])
                  and default_info["h1"] == 1 and default_info["h2"] >= 3,
                  str(default_info["sections"]))
            check("a11y.print_root_hidden", default_info["printRootAria"] == "true" and default_info["printRootDisplay"] == "none",
                  f"aria={default_info['printRootAria']} display={default_info['printRootDisplay']}")
            check("a11y.nav", len(default_info["nav"]) == 4 and default_info["pdf"] == "out/brand-book.pdf", "4 anchors + PDF link")

            # DOM facts for logic checks (all boards)
            facts = page.evaluate("""() => {
              const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
              const bg = el => getComputedStyle(el).backgroundColor;
              const box = document.querySelector('.clearspace-box');
              const logo = box.querySelector('.clearspace-logo');
              const grid = document.querySelector('.construction-grid');
              const mark = document.querySelector('.construction-mark');
              const cs = getComputedStyle(box);
              const gs = getComputedStyle(grid);
              return {
                cssVars: {paper: css('--paper'), ink: css('--ink'), red: css('--red'), green: css('--green'), amber: css('--amber')},
                coverColors: [...document.querySelectorAll('#coverColors li')].map(li => ({id: li.dataset.color, bg: bg(li), text: li.textContent})),
                swatches: [...document.querySelectorAll('.swatch-card')].map(c => ({id: c.dataset.color, bg: bg(c.querySelector('.swatch-chip')), text: c.innerText})),
                usage: [...document.querySelectorAll('#usageBar .usage-seg')].map(s => ({ratio: Number(s.dataset.ratio), grow: Number(getComputedStyle(s).flexGrow), bg: bg(s), label: s.textContent.trim()})),
                clearspace: {ratio: box.dataset.clearspaceRatio, unit: box.dataset.clearspaceUnit, padTop: parseFloat(cs.paddingTop), padLeft: parseFloat(cs.paddingLeft), logoH: logo.getBoundingClientRect().height},
                construction: {bgSize: gs.backgroundSize, w: grid.getBoundingClientRect().width, h: grid.getBoundingClientRect().height, markFont: getComputedStyle(mark).fontSize},
                variants: [...document.querySelectorAll('.variant-card')].map(c => ({id: c.dataset.variant, bgId: c.dataset.bg, bg: bg(c), zi: getComputedStyle(c.querySelector('.v-zi')).color, chao: getComputedStyle(c.querySelector('.v-chao')).color, name: c.querySelector('.variant-name').textContent})),
                minSizes: [...document.querySelectorAll('.min-item')].map(m => ({id: m.dataset.minSize, value: m.dataset.value, text: m.innerText})),
                misuse: [...document.querySelectorAll('.misuse-item')].map(m => ({
                  id: m.dataset.misuse, cls: m.className, title: m.querySelector('h4').textContent, note: m.querySelector('p').textContent,
                  after: getComputedStyle(m, '::after').content,
                  markTransform: getComputedStyle(m.querySelector('.misuse-mark')).transform,
                  ziColor: getComputedStyle(m.querySelector('.m-zi')).color,
                  chaoColor: getComputedStyle(m.querySelector('.m-chao')).color,
                  chaoMargin: getComputedStyle(m.querySelector('.m-chao')).marginLeft,
                  chaoTransform: getComputedStyle(m.querySelector('.m-chao')).transform,
                  textShadow: getComputedStyle(m.querySelector('.m-zi')).textShadow,
                  stroke: getComputedStyle(m.querySelector('.m-zi')).webkitTextStrokeWidth,
                  fakeLines: m.querySelectorAll('.fake-lines').length
                })),
                typeScale: [...document.querySelectorAll('#typeScale .scale-row')].map(r => ({token: r.dataset.token, text: r.innerText})),
                rules: [...document.querySelectorAll('.rule')].map(r => ({no: r.dataset.rule, title: r.querySelector('h4').textContent, text: r.innerText})),
                pairings: [...document.querySelectorAll('.pairing')].map(p => ({id: p.dataset.pairing, contrast: Number(p.dataset.contrast), bg: bg(p), fg: getComputedStyle(p).color, text: p.innerText})),
                posters: [...document.querySelectorAll('.poster-item')].map(p => ({id: p.dataset.poster, date: p.dataset.date, venue: p.dataset.venue, alt: p.querySelector('img').alt, nw: p.querySelector('img').naturalWidth, nh: p.querySelector('img').naturalHeight, text: p.innerText})),
                touchpoints: [...document.querySelectorAll('.touch-card')].map(t => ({id: t.dataset.touchpoint, hasImg: !!t.querySelector('img'), drawings: t.querySelectorAll('.tote, .ticket, .badge, .social-tile').length, text: t.innerText})),
                fonts: {
                  loaded: document.fonts.status,
                  serif: document.fonts.check('900 20px "Noto Serif SC"'),
                  sans400: document.fonts.check('400 20px "Noto Sans SC"'),
                  sans700: document.fonts.check('700 20px "Noto Sans SC"'),
                  wordmark: getComputedStyle(document.querySelector('.cover-wordmark')).fontFamily,
                  h2: getComputedStyle(document.querySelector('.section-head h2')).fontFamily,
                  lead: getComputedStyle(document.querySelector('.section-lead')).fontFamily,
                  latin: getComputedStyle(document.querySelector('.cover-latin')).fontFamily
                },
                imgSources: [...document.images].map(i => i.getAttribute('src')),
                printPages: document.querySelectorAll('.print-page').length
              };
            }""")

            for board_id, number, ref_name in BOARDS:
                url = (ROOT / "reference" / "index.html").as_uri() + f"?export=1&board={number}"
                page.goto(url, wait_until="load")
                page.wait_for_function("window.__brandReady === true", timeout=60000)
                page.wait_for_function("document.fonts.status === 'loaded'", timeout=60000)
                page.wait_for_timeout(120)
                shot = SCREENSHOTS / f"board-{number}.png"
                page.screenshot(path=str(shot))
                size = Image.open(shot).size
                check(f"render.{board_id}.size", size == (1240, 1754), str(size))

                overflow = page.evaluate("""() => {
                  const b = document.querySelector('.board.is-export');
                  return {sw: b.scrollWidth, sh: b.scrollHeight, dw: document.documentElement.scrollWidth, dh: document.documentElement.scrollHeight, iw: innerWidth, ih: innerHeight, visible: document.querySelectorAll('.board.is-export').length};
                }""")
                check(f"render.{board_id}.overflow",
                      overflow["visible"] == 1
                      and overflow["sw"] <= 1240 and overflow["sh"] <= 1754
                      and overflow["dw"] <= overflow["iw"] and overflow["dh"] <= overflow["ih"],
                      str(overflow))
                if board_id == "cover":
                    export_only_one = overflow["visible"] == 1

                ref_path = REFERENCE / ref_name
                shot_arr = np.asarray(Image.open(shot).convert("RGB"), dtype=float)
                ref_arr = np.asarray(Image.open(ref_path).convert("RGB"), dtype=float)
                mae = float(np.abs(ref_arr - shot_arr).mean())
                s = ssim(gray_for_ssim(ref_path), gray_for_ssim(shot))
                g = grid_mae(ref_path, shot)
                metrics[board_id] = {"board": number, "ref": ref_name, "mae": round(mae, 4), "ssim_256x320": round(s, 5),
                                     "grid_mae_16x20": round(g, 4), "size": list(size)}
                check(f"metric.{board_id}.mae", mae <= 3, f"{mae:.4f} <= 3")
                check(f"metric.{board_id}.ssim", s >= 0.985, f"{s:.5f} >= 0.985")
                check(f"metric.{board_id}.grid_mae", g <= 3, f"{g:.4f} <= 3")

                TEXT_BY_BOARD[board_id] = page.locator(".board.is-export").inner_text()

            check("render.export_only_one", export_only_one, "one .board.is-export in export mode")

            # print mode
            page.goto((ROOT / "reference" / "index.html").as_uri() + "?print=1", wait_until="load")
            page.wait_for_function("window.__printReady === true", timeout=60000)
            page.wait_for_function("document.fonts.status === 'loaded'", timeout=60000)
            print_info = page.evaluate("""() => ({
              pages: document.querySelectorAll('.print-page').length,
              boards: document.querySelectorAll('.print-page .board').length,
              printMode: document.body.classList.contains('print-mode'),
              aria: document.querySelector('#printRoot')?.getAttribute('aria-hidden'),
              ids: document.querySelectorAll('#printRoot [id]').length,
              boardsHidden: [...document.querySelectorAll('.print-page .board')].every(b => b.querySelector('.board-header'))
            })""")
            check("render.print_dom", print_info["pages"] == 4 and print_info["boards"] == 4 and print_info["printMode"]
                  and print_info["boardsHidden"], str(print_info))
            check("render.print_root_aria", print_info["aria"] == "true" and print_info["ids"] == 0, str(print_info))

            check("network.no_external_requests", len(external_requests) == 0, str(external_requests[:3]))
            check("console.no_errors", len(console_errors) == 0, str(console_errors[:3]))
            browser.close()
    except Exception as exc:
        check("browser.suite", False, repr(exc))

    # ---- 3. text checks ---------------------------------------------------
    def board_text(board_id: str) -> str:
        return norm(TEXT_BY_BOARD.get(board_id, ""))

    t1 = board_text("cover")
    check("text.cover.wordmark_meta",
          all(norm(x) in t1 for x in ["字潮", "ZICHAO 2027", "字体即城市 · 笔画即街道", "2027.03.12—03.21", "上海·西岸艺术中心", "BRAND BOOK / 品牌规范"]),
          "wordmark / latin / tagline / dates / venue / header")
    check("text.cover.essence_pillars",
          all(norm(x) in t1 for x in ["BRAND ESSENCE / 品牌本质", "把「字」放回街道尺度。", "字为本", "街道感", "印刷味", "TYPE FIRST", "STREET SCALE", "PRINTED MATTER"]),
          "essence + 3 brand pillars")
    check("text.cover.colorbar",
          all(norm(x) in t1 for x in ["PAPER", "INK", "VERMILION", "DEEP GREEN", "AMBER"]),
          "5 color names in cover bar")

    t2 = board_text("logo")
    check("text.logo.headings",
          all(norm(x) in t2 for x in ["标志系统", "GRID CONSTRUCTION", "CLEAR SPACE", "网格构成", "安全留白", "8×8", "X = 字高 ÷ 4"]),
          "headings + grid + clearspace")
    check("text.logo.variants",
          all(norm(x) in t2 for x in ["纸白底 · 标准组合", "墨黑底 · 反白组合", "朱红底 · 单色反白", "墨绿底 · 主题组合", "ON PAPER", "ON INK", "ON RED", "ON GREEN"]),
          "4 approved variants")
    check("text.logo.minsize",
          all(norm(x) in t2 for x in ["MINIMUM SIZE", "最小尺寸", "24 mm", "160 px", "10 mm", "48 px", "印刷 · 组合", "数字 · 组合", "印刷 · 单字标", "数字 · 单字标"]),
          "4 minimum sizes")
    misuse_titles = [m["title"] for m in data["logo"]["misuse"]]
    check("text.logo.misuse",
          len(misuse_titles) >= 4 and all(norm(x) in t2 for x in misuse_titles + ["MISUSE / 禁用示例", "拉伸变形", "随意改色", "描边或阴影", "旋转倾斜", "侵入留白", "拆字重排"]),
          "6 misuse examples with titles")

    t3 = board_text("color-type")
    check("text.color.headings",
          all(norm(x) in t3 for x in ["色彩与字体", "纸白", "墨黑", "朱红", "墨绿", "琥珀", "USAGE RATIO", "建议用量"]),
          "headings + 5 color names")
    palette_tokens = []
    for p in data["palette"]:
        palette_tokens += [p["hex"], p["rgb"], p["cmyk"], f"{p['ratio']}%", p["usage"]]
    check("text.color.palette",
          all(norm(x) in t3 for x in palette_tokens),
          "all HEX / RGB / CMYK / ratio / usage strings")
    type_tokens = []
    for s in data["type"]["scale"]:
        type_tokens += [s["token"], f"{s['size']} px / {fmt_num(s['line'])} / {s['tracking']}", s["family"]]
    t3_upper = t3.upper()
    check("text.color.type_scale",
          all(norm(x).upper() in t3_upper for x in ["Noto Serif SC Black", "Noto Sans SC Regular / Bold", "160 px / 0.82 / 0", "Label"] + type_tokens),
          "2 families + 7 scale rows")
    check("text.color.rules",
          all(norm(r["title"]) in t3 for r in data["type"]["rules"]) and all(norm(r["note"].split("；")[0]) in t3 for r in data["type"]["rules"]),
          "4 typography rules")
    check("text.color.pairings",
          all(norm(p["label"]) in t3 for p in data["pairings"])
          and norm("以下组合的正文对比度均 ≥ 4.5:1") in t3,
          "5 approved pairings")

    t4 = board_text("application")
    check("text.app.posters",
          all(norm(p["label"]) in t4 for p in data["posters"]) and all(norm(p["caption"]) in t4 for p in data["posters"]),
          "4 posters + captions")
    check("text.app.touchpoints",
          all(norm(a["label"]) in t4 for a in data["applications"]) and all(norm(a["note"]) in t4 for a in data["applications"]) and all(norm(a["en"]) in t4 for a in data["applications"]),
          "4 touchpoints + notes")
    check("text.app.voice",
          all(norm(v["title"]) in t4 for v in data["voice"]["principles"])
          and all(norm(x) in t4 for x in data["voice"]["dos"] + data["voice"]["donts"])
          and norm("要 / DO") in t4 and norm("不要 / DON'T") in t4,
          "4 voice principles + do/don't")
    check("text.app.colophon",
          all(norm(x) in t4 for x in ["版权与制作", "COLOPHON", "SIL OFL 1.1", "MOSS-Image", "本手册品牌、活动、地点、人物与数据均为虚构。"]),
          "colophon + fictional statement")
    all_board_texts = [board_text(b) for b, _, _ in BOARDS]
    check("text.footers",
          all(norm("字潮 ZICHAO 2027") in t and norm("虚构品牌 · 仅作设计参考") in t for t in all_board_texts),
          "4 boards have brand footer + fictional note")

    # ---- 4. DOM logic checks --------------------------------------------
    if facts:
        check("color.css_vars", all(facts["cssVars"].get(k, "").upper() == palette[k]["hex"].upper() for k in ["paper", "ink", "red", "green", "amber"]),
              str(facts["cssVars"]))
        check("color.cover_bar",
              len(facts["coverColors"]) == 5
              and all(facts["coverColors"][i]["bg"] == palette_rgb[p["id"]] for i, p in enumerate(data["palette"])),
              str([c["bg"] for c in facts["coverColors"]]))
        swatch_ok = len(facts["swatches"]) == 5 and all(facts["swatches"][i]["bg"] == palette_rgb[p["id"]] for i, p in enumerate(data["palette"]))
        check("color.swatch_pixels", swatch_ok, str([s["bg"] for s in facts["swatches"]]))
        usage_ok = (
            len(facts["usage"]) == 5
            and sum(u["ratio"] for u in facts["usage"]) == 100
            and all(u["grow"] == u["ratio"] for u in facts["usage"])
            and all(u["bg"] == palette_rgb[p["id"]] for u, p in zip(facts["usage"], data["palette"]))
            and all(u["label"] == f"{u['ratio']}%" for u in facts["usage"])
        )
        check("color.usage_bar", usage_ok, str(facts["usage"]))
        cs = facts["clearspace"]
        ratio_ok = cs["ratio"] == "0.25" and cs["unit"] == "X" and cs["logoH"] > 0 and abs(cs["padTop"] / cs["logoH"] - 0.25) < 0.011 and abs(cs["padLeft"] / cs["logoH"] - 0.25) < 0.011
        check("logo.clearspace_geometry", ratio_ok, str(cs))
        construction = facts["construction"]
        cons_ok = (
            construction["bgSize"].replace(" ", "") == "30px30px"
            and abs(construction["w"] - 480) < 1 and abs(construction["h"] - 240) < 1
            and construction["markFont"] == "240px"
        )
        check("logo.construction_grid", cons_ok, str(construction))
        variants = facts["variants"]
        variant_ok = (
            len(variants) == 4
            and all(v["bg"] == palette_rgb[v2["bg"]] and v["zi"] == palette_rgb[v2["zi"]] and v["chao"] == palette_rgb[v2["chao"]]
                    for v, v2 in zip(variants, data["logo"]["variants"]))
        )
        check("logo.variant_colors", variant_ok, str([(v["id"], v["bg"]) for v in variants]))
        check("logo.min_size_dom",
              len(facts["minSizes"]) == 4
              and all(m["value"] == m2["value"] for m, m2 in zip(facts["minSizes"], data["logo"]["minSize"])),
              str(facts["minSizes"]))
        misuse = facts["misuse"]
        by_id = {m["id"]: m for m in misuse}

        def matrix_parts(transform: str) -> list[float]:
            m = re.match(r"matrix\(([^)]+)\)", transform)
            if not m:
                return []
            return [float(x) for x in m.group(1).split(",")]

        def has_matrix_scale(transform: str) -> bool:
            parts = matrix_parts(transform)
            return len(parts) == 6 and parts[0] > 1.3

        def has_matrix_rotation(transform: str) -> bool:
            parts = matrix_parts(transform)
            return len(parts) == 6 and abs(parts[1]) > 0.01

        misuse_ok = (
            len(misuse) == 6
            and all(m["after"] not in ("none", "normal", "") for m in misuse)
            and all(norm(m["title"]) in board_text("logo") for m in misuse)
            and has_matrix_scale(by_id["stretch"]["markTransform"])
            and by_id["recolor"]["ziColor"] == palette_rgb["green"]
            and by_id["recolor"]["chaoColor"] == palette_rgb["amber"]
            and (by_id["outline"]["stroke"] not in ("0px", "0px 0px 0px", "") or by_id["outline"]["textShadow"] != "none")
            and has_matrix_rotation(by_id["rotate"]["markTransform"])
            and by_id["crowd"]["fakeLines"] >= 1
            and (by_id["split"]["chaoMargin"] not in ("0px", "") or by_id["split"]["chaoTransform"] != "none")
        )
        check("logo.misuse_styles", misuse_ok, str([(m["id"], m["markTransform"], m["after"]) for m in misuse]))
        fonts = facts["fonts"]
        check("type.fonts_loaded",
              fonts["loaded"] == "loaded" and fonts["serif"] and fonts["sans400"] and fonts["sans700"],
              str(fonts))
        check("type.computed_families",
              "Noto Serif SC" in fonts["wordmark"] and "Noto Serif SC" in fonts["h2"]
              and "Noto Sans SC" in fonts["lead"] and "Noto Sans SC" in fonts["latin"],
              f"wordmark={fonts['wordmark']} lead={fonts['lead']}")
        scale_ok = len(facts["typeScale"]) == 7
        scale_bad = []
        for row, spec in zip(facts["typeScale"], data["type"]["scale"]):
            txt = norm(row["text"])
            row_ok = (
                row["token"] == spec["id"]
                and norm(spec["token"]) in txt
                and f"{spec['size']}px/{fmt_num(spec['line'])}/{spec['tracking']}" in txt
                and norm(spec["family"]) in txt
                and norm(spec["usage"]) in txt
            )
            scale_ok = scale_ok and row_ok
            if not row_ok:
                scale_bad.append({"token": row["token"], "text": txt})
        check("type.scale_dom", scale_ok, str(scale_bad) if scale_bad else str([r["token"] for r in facts["typeScale"]]))
        rules_ok = len(facts["rules"]) == 4 and all(norm(r["title"]) == norm(s["title"]) for r, s in zip(facts["rules"], data["type"]["rules"]))
        check("type.rules_dom", rules_ok, str([r["title"] for r in facts["rules"]]))
        posters = facts["posters"]
        posters_ok = (
            len(posters) == 4
            and all(p["nw"] == 1024 and p["nh"] == 1280 for p in posters)
            and all(norm(p2["label"]) in p["alt"] for p, p2 in zip(posters, data["posters"]))
            and all(p["date"] == p2["date"] and p["venue"] == p2["venue"] for p, p2 in zip(posters, data["posters"]))
        )
        check("posters.images_alt", posters_ok, str([(p["id"], p["nw"], p["nh"], p["alt"]) for p in posters]))
        touchpoints = facts["touchpoints"]
        check("touchpoints.drawn",
              len(touchpoints) == 4 and all((not t["hasImg"]) and t["drawings"] == 1 for t in touchpoints)
              and all(norm(a["label"]) in norm(t["text"]) for t, a in zip(touchpoints, data["applications"])),
              str([(t["id"], t["drawings"], t["hasImg"]) for t in touchpoints]))
        check("a11y.contrast_pairs", len(facts["pairings"]) == 5 and all(p["contrast"] >= 4.5 for p in facts["pairings"]),
              str([(p["id"], p["contrast"]) for p in facts["pairings"]]))
        check("a11y.skip_focus_motion",
              ":focus-visible" in css_text and "prefers-reduced-motion" in css_text
              and default_ok is True and "skip-link" in html_text,
              "focus-visible / reduced-motion / skip-link")
    else:
        for name in ["color.css_vars", "color.cover_bar", "color.swatch_pixels", "color.usage_bar",
                     "logo.clearspace_geometry", "logo.construction_grid", "logo.variant_colors",
                     "logo.min_size_dom", "logo.misuse_styles", "type.fonts_loaded", "type.computed_families",
                     "type.scale_dom", "type.rules_dom", "posters.images_alt", "touchpoints.drawn",
                     "a11y.contrast_pairs", "a11y.skip_focus_motion"]:
            check(name, False, "browser facts unavailable")

    # ---- 5. PDF ------------------------------------------------------------
    try:
        proc = subprocess.run([sys.executable, str(ROOT / "reference" / "tools" / "export_pdf.py")],
                              check=True, cwd=str(ROOT), capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=240)
        check("pdf.export", PDF_PATH.exists() and PDF_PATH.stat().st_size > 10000,
              f"{PDF_PATH.stat().st_size if PDF_PATH.exists() else 0} bytes")
        reader = PdfReader(str(PDF_PATH))
        check("pdf.pages_4", len(reader.pages) == 4, str(len(reader.pages)))
        mm = [(round(float(p.mediabox.width) / 72 * 25.4, 2), round(float(p.mediabox.height) / 72 * 25.4, 2)) for p in reader.pages]
        check("pdf.page_size", all(209 <= w <= 211 and 296 <= h <= 298 for w, h in mm), str(mm))
        texts = [norm(p.extract_text() or "") for p in reader.pages]
        check("pdf.text_page1", all(x in texts[0] for x in ["字潮", "ZICHAO2027", "2027.03.12", "品牌规范"]), "cover text")
        check("pdf.text_page2", all(x in texts[1] for x in ["标志系统", "CLEARSPACE", "24mm", "160px"]), "logo text")
        check("pdf.text_page3", all(x in texts[2] for x in ["#F3F0E5", "#A2080A", "#FF8A3D", "Display", "SILOFL1.1"]), "color/type text")
        check("pdf.text_page4", all(x in texts[3] for x in ["版权与制作", "BADGE", "TOTE", "SILOFL1.1"]), "application text")
        families = pdf_font_families(reader)
        check("pdf.fonts_embedded", "Noto Sans SC" in families and "Noto Serif CJK SC" in families, str(sorted(families)))
    except Exception as exc:
        check("pdf.export", False, repr(exc))
        for name in ["pdf.pages_4", "pdf.page_size", "pdf.text_page1", "pdf.text_page2", "pdf.text_page3", "pdf.text_page4", "pdf.fonts_embedded"]:
            check(name, False, "PDF inspection unavailable")

    # ---- 6. evidence -------------------------------------------------------
    try:
        make_contact_sheet([SCREENSHOTS / f"board-{n}.png" for _, n, _ in BOARDS],
                           EVIDENCE / "contact-sheet.png", [f"{n} {b}" for b, n, _ in BOARDS])
        for board_id, number, ref_name in BOARDS:
            make_diff(REFERENCE / ref_name, SCREENSHOTS / f"board-{number}.png", EVIDENCE / f"diff-{number}.png")
        (EVIDENCE / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
        (EVIDENCE / "checks.txt").write_text(
            "\n".join(f"{'PASS' if r['ok'] else 'FAIL'}\t{r['name']}\t{r['detail']}" for r in RESULTS)
            + f"\n\nTOTAL\t{len(RESULTS)}\tPASSED\t{sum(1 for r in RESULTS if r['ok'])}\n",
            encoding="utf-8",
        )
    except Exception as exc:
        print("evidence write failed:", exc)

    failed = [r for r in RESULTS if not r["ok"]]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("FAILED:")
        for r in failed:
            print(" -", r["name"], r["detail"])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
